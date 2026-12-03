"""Tier 4: Real-World End-to-End Scenarios (6 scenarios: T4-01..T4-06)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List

E2E_DIR = Path(__file__).resolve().parent
if str(E2E_DIR) not in sys.path:
    sys.path.insert(0, str(E2E_DIR))

import _helpers as h  # noqa: E402


class TestTier4Scenarios(unittest.TestCase):
    def test_e2e_clean_website_build_and_ci_smoke(self) -> None:
        """T4-01: website/build.py --clean & course/tools/ci_smoke_test.py execute cleanly and repeatably."""
        proc_clean = subprocess.run(
            [sys.executable, str(h.BUILD_SITE_PY), "--clean"],
            cwd=str(h.COURSE_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )
        self.assertEqual(
            proc_clean.returncode,
            0,
            f"website/build.py --clean failed:\n{proc_clean.stderr}\n{proc_clean.stdout}",
        )
        self.assertTrue((h.DIST_DIR / "index.html").is_file(), "dist/index.html not generated")
        self.assertTrue((h.DIST_DIR / "syllabus.html").is_file(), "dist/syllabus.html not generated")
        self.assertTrue(
            (h.DIST_DIR / "assets" / "search-index.js").is_file(),
            "dist/assets/search-index.js not generated",
        )

        self.assertTrue(
            h.CI_SMOKE_PY.is_file(),
            f"Missing CI smoke test script: {h.CI_SMOKE_PY}",
        )

        cmd = [sys.executable, str(h.CI_SMOKE_PY)]
        if h.is_fast_mode():
            help_proc = subprocess.run(
                [sys.executable, str(h.CI_SMOKE_PY), "--help"],
                cwd=str(h.COURSE_DIR),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            if "--fast" in (help_proc.stdout + help_proc.stderr):
                cmd.append("--fast")

        proc_ci = subprocess.run(
            cmd,
            cwd=str(h.COURSE_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300,
        )
        self.assertEqual(
            proc_ci.returncode,
            0,
            f"ci_smoke_test.py exited {proc_ci.returncode}:\n{proc_ci.stderr[-1500:]}\n{proc_ci.stdout[-1500:]}",
        )

        # Repeatability check on incremental rebuild
        proc_repeat = subprocess.run(
            [sys.executable, str(h.BUILD_SITE_PY)],
            cwd=str(h.COURSE_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )
        self.assertEqual(
            proc_repeat.returncode,
            0,
            f"Repeat website/build.py failed:\n{proc_repeat.stderr}",
        )

    def test_e2e_portal_browser_navigation_search_theme(self) -> None:
        """T4-02: Playwright portal navigation, Module 11 page, #site-search, and #theme-toggle."""
        self.assertTrue(h.DIST_DIR.is_dir(), f"Missing {h.DIST_DIR}")
        m11_mods = sorted((h.DIST_DIR / "modules").glob("11-*.html")) if (h.DIST_DIR / "modules").is_dir() else []

        page_errors: List[str] = []
        http_failures: List[str] = []

        with h.LocalCourseServer(h.DIST_DIR) as srv, h.open_playwright_browser() as browser:
            page = browser.new_page()
            page.on("pageerror", lambda exc: page_errors.append(str(exc)))
            page.on(
                "response",
                lambda res: http_failures.append(f"{res.status} {res.url}")
                if res.status >= 400 and "/api/" not in res.url
                else None,
            )

            for rel in ("index.html", "syllabus.html", "slides.html", "exercises.html"):
                page.goto(f"{srv.base_url}/{rel}", wait_until="load")
                self.assertTrue(page.title().strip(), f"Empty title on {rel}")

            # Search query interaction
            page.goto(f"{srv.base_url}/index.html", wait_until="load")
            search_input = page.locator("#site-search")
            self.assertGreater(search_input.count(), 0, "Missing #site-search")
            search_input.fill("GNN")
            page.wait_for_selector("#site-search-results .search-hit", timeout=5000)
            hits = page.locator("#site-search-results .search-hit").count()
            self.assertGreater(hits, 0, "Search for 'GNN' returned 0 hits")

            # Theme toggle flips data-theme
            before_theme = page.evaluate("document.documentElement.getAttribute('data-theme')")
            page.locator("#theme-toggle").click()
            after_theme = page.evaluate("document.documentElement.getAttribute('data-theme')")
            self.assertNotEqual(before_theme, after_theme, "#theme-toggle did not change data-theme")

            # Navigate to Module 11 if built
            self.assertTrue(m11_mods, "Missing dist/modules/11-*.html in website build")
            page.goto(f"{srv.base_url}/modules/{m11_mods[0].name}", wait_until="load")
            page.close()

        self.assertEqual(page_errors, [], f"Browser JS errors: {page_errors}")
        self.assertEqual(http_failures, [], f"HTTP >=400 failures: {http_failures}")

    def test_e2e_interactive_guides_browser_dom_and_zero_cdn(self) -> None:
        """T4-03: All 11 interactive HTML guides pass zero-CDN isolation & separate slider/button DOM+canvas updates."""
        missing: List[str] = []
        errors: List[str] = []

        def _snapshot(page_obj) -> dict:
            return page_obj.evaluate(
                """() => {
                    const canvases = Array.from(document.querySelectorAll('canvas')).map(c => {
                        try { return c.toDataURL(); } catch (e) { return 'err:' + e; }
                    });
                    return { html: document.body.innerHTML, canvases };
                }"""
            )

        with h.LocalCourseServer(h.COURSE_DIR) as srv, h.open_playwright_browser() as browser:
            for _, rel in h.GUIDE_PATHS:
                path = h.COURSE_DIR / rel
                if not path.is_file():
                    missing.append(rel)
                    continue

                page = browser.new_page()
                page_errors: List[str] = []
                console_errors: List[str] = []
                ext_reqs: List[str] = []
                page.on("pageerror", lambda exc: page_errors.append(str(exc)))
                page.on(
                    "console",
                    lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
                )

                def _route_guard(route, req_list=ext_reqs):
                    url = route.request.url
                    if url.startswith("http://127.0.0.1:") or url.startswith("http://localhost:"):
                        route.continue_()
                    else:
                        req_list.append(url)
                        route.abort()

                page.route("http*", _route_guard)
                encoded_rel = "/".join(rel.split("/"))
                page.goto(f"{srv.base_url}/{encoded_rel}", wait_until="load")

                # Snapshot DOM + canvas pixels, then verify range slider and button independently
                s0 = _snapshot(page)
                interacted = False

                ranges = page.locator('input[type="range"]')
                if ranges.count() > 0:
                    ranges.first.evaluate(
                        """el => {
                            const next = (el.value === el.max) ? (el.min || '0') : (el.max || '1');
                            el.value = next;
                            el.dispatchEvent(new Event('input', {bubbles: true}));
                            el.dispatchEvent(new Event('change', {bubbles: true}));
                        }"""
                    )
                    interacted = True
                    s1 = _snapshot(page)
                    if s1 == s0:
                        errors.append(f"{path.name}: DOM/canvas did not update after range slider interaction")
                else:
                    s1 = s0

                buttons = page.locator("button")
                if buttons.count() > 0:
                    target_btn = buttons.nth(1) if buttons.count() > 1 else buttons.first
                    target_btn.click()
                    interacted = True
                    s2 = _snapshot(page)
                    if s2 == s1:
                        errors.append(f"{path.name}: DOM/canvas did not update after button interaction")

                page.close()

                if ext_reqs:
                    errors.append(f"{path.name}: blocked external requests {ext_reqs}")
                if page_errors:
                    errors.append(f"{path.name}: JS pageerror {page_errors}")
                if console_errors:
                    errors.append(f"{path.name}: console.error {console_errors}")
                if not interacted:
                    errors.append(f"{path.name}: found no range slider or button controls to interact with")

        if missing:
            errors.append(f"Missing guide HTML files: {missing}")
        self.assertEqual(errors, [], "Interactive guides browser E2E failed:\n  " + "\n  ".join(errors))

    def test_e2e_slides_n_key_chinese_drawer_and_navigation(self) -> None:
        """T4-04: Slides load logos, toggle Chinese #notesDrawer on N key, step ArrowRight, open grid on G."""
        target_slugs = (
            "01a_ai_for_materials_intro",
            "02a_regression_and_regularization",
            "04a_bayesian_inference_and_gpr",
            "08b_attention_and_transformers",
            "10a_graph_neural_networks",
        )
        slides_root = h.DIST_DIR / "slides"
        self.assertTrue(slides_root.is_dir(), f"Missing {slides_root}")

        missing: List[str] = []
        errors: List[str] = []

        with h.LocalCourseServer(slides_root) as srv, h.open_playwright_browser() as browser:
            for slug in target_slugs:
                deck_html = slides_root / slug / "index.html"
                if not deck_html.is_file():
                    missing.append(slug)
                    continue

                page = browser.new_page()
                page_errors: List[str] = []
                page.on("pageerror", lambda exc: page_errors.append(str(exc)))
                page.goto(f"{srv.base_url}/{slug}/index.html", wait_until="load")

                # Logo images loaded cleanly
                logo_status = page.evaluate(
                    """() => Array.from(document.querySelectorAll('img')).map(img => ({
                        src: img.getAttribute('src'),
                        ok: img.complete && img.naturalWidth > 0
                    }))"""
                )
                broken_logos = [item for item in logo_status if not item["ok"]]
                if broken_logos:
                    errors.append(f"{slug}: broken slide images {broken_logos}")

                # N-key opens Chinese #notesDrawer
                self.assertEqual(page.locator("#notesDrawer.is-open").count(), 0)
                page.keyboard.press("n")
                if page.locator("#notesDrawer.is-open").count() != 1:
                    errors.append(f"{slug}: pressing 'n' did not open #notesDrawer.is-open")
                notes_text = page.locator("#notesBody").inner_text().strip()
                if not h.contains_chinese(notes_text):
                    errors.append(f"{slug}: #notesBody lacks Chinese notes ({notes_text[:40]!r})")

                # ArrowRight advances counter/step
                before_counter = page.locator("#counter").inner_text().strip()
                for _ in range(6):
                    page.keyboard.press("ArrowRight")
                    now_counter = page.locator("#counter").inner_text().strip()
                    if now_counter != before_counter:
                        break
                after_counter = page.locator("#counter").inner_text().strip()
                if after_counter == before_counter:
                    errors.append(f"{slug}: ArrowRight did not advance #counter from {before_counter!r}")

                # g opens #gridModal
                page.keyboard.press("g")
                if page.locator("#gridModal.is-open").count() != 1:
                    errors.append(f"{slug}: pressing 'g' did not open #gridModal.is-open")

                if page_errors:
                    errors.append(f"{slug}: JS errors {page_errors}")
                page.close()

        if missing:
            errors.append(f"Missing slide decks in dist/slides/: {missing}")
        self.assertEqual(errors, [], "Slides browser E2E failed:\n  " + "\n  ".join(errors))

    def test_e2e_quiz_interaction_localstorage_and_api_sync(self) -> None:
        """T4-05: Answer R6 quiz -> explanation renders -> ai4m-quiz-state & ai4m-progress persist + PUT /api/progress."""
        self.assertTrue(h.DIST_DIR.is_dir(), f"Missing {h.DIST_DIR}")
        nb_rel = "notebooks/01-basics/01a_ai_for_materials_intro.html"
        nb_file = h.DIST_DIR / nb_rel
        self.assertTrue(nb_file.is_file(), f"Missing {nb_file}")

        expected_quiz_key = "quiz/01-basics/01a_ai_for_materials_intro.html"
        raw_html = nb_file.read_text(encoding="utf-8", errors="replace")
        contract_errs = h.validate_quiz_contract(
            raw_html, expected_quiz_key=expected_quiz_key, label="01a"
        )
        self.assertEqual(contract_errs, [], f"01a missing R6 quiz contract:\n{contract_errs}")

        mock_user = {"id": 42, "username": "e2e_student"}
        with h.LocalCourseServer(h.DIST_DIR, mock_user=mock_user) as srv, h.open_playwright_browser() as browser:
            page = browser.new_page()
            page_errors: List[str] = []
            page.on("pageerror", lambda exc: page_errors.append(str(exc)))
            page.goto(f"{srv.base_url}/{nb_rel}", wait_until="load")

            questions = page.locator(
                "[data-quiz-question], .quiz-question, .quiz-card, .quiz-item, fieldset[data-q], [data-question-index]"
            )
            q_count = questions.count()
            self.assertTrue(3 <= q_count <= 5, f"Expected 3-5 quiz questions, got {q_count}")

            for i in range(q_count):
                q = questions.nth(i)
                specific_opts = q.locator(
                    "[data-quiz-option], .quiz-option, .quiz-opt, .quiz-choice, input[type='radio']"
                )
                if specific_opts.count() > 0:
                    opts = specific_opts
                else:
                    opts = q.locator(
                        "button:not([class*='reset']):not([data-quiz-reset]):not([type='reset'])"
                    )
                self.assertGreater(opts.count(), 0, f"Quiz question #{i} has no clickable option")
                opts.first.click()

                exps = q.locator(
                    "[data-quiz-explanation], .quiz-explanation, .quiz-feedback, .quiz-rationale"
                )
                self.assertGreater(
                    exps.count(),
                    0,
                    f"Quiz question #{i} lacks an explanation/feedback element",
                )
                visible_exps = []
                for _ in range(5):
                    visible_exps = [
                        exps.nth(j).inner_text().strip()
                        for j in range(exps.count())
                        if exps.nth(j).is_visible() and exps.nth(j).inner_text().strip()
                    ]
                    if visible_exps:
                        break
                    page.wait_for_timeout(100)
                self.assertTrue(
                    visible_exps,
                    f"Quiz question #{i} explanation/feedback did not become visible with non-empty text after clicking option",
                )

            # Allow async fetch PUT /api/progress to settle
            page.wait_for_timeout(400)

            ls_progress_raw = page.evaluate("localStorage.getItem('ai4m-progress')")
            ls_quiz_raw = page.evaluate("localStorage.getItem('ai4m-quiz-state')")
            self.assertIsNotNone(ls_quiz_raw, "localStorage['ai4m-quiz-state'] was not written")
            self.assertIsNotNone(ls_progress_raw, "localStorage['ai4m-progress'] was not written")

            ls_progress = json.loads(ls_progress_raw or "{}")
            self.assertEqual(
                ls_progress.get(expected_quiz_key),
                1,
                f"Expected {expected_quiz_key!r}: 1 in ai4m-progress, got {ls_progress}",
            )

            # Reload and verify persistence
            page.reload(wait_until="load")
            reloaded_quiz = page.evaluate("localStorage.getItem('ai4m-quiz-state')")
            reloaded_prog = json.loads(page.evaluate("localStorage.getItem('ai4m-progress')") or "{}")
            self.assertIsNotNone(reloaded_quiz, "ai4m-quiz-state lost after reload")
            self.assertEqual(reloaded_prog.get(expected_quiz_key), 1, "quiz progress lost after reload")
            page.close()

            self.assertEqual(page_errors, [], f"JS errors during quiz interaction: {page_errors}")
            put_keys = [
                p.get("item_key") for p in srv.captured_puts if isinstance(p, dict) and "item_key" in p
            ]
            self.assertIn(
                expected_quiz_key,
                put_keys,
                f"PUT /api/progress did not receive {expected_quiz_key!r}; captured: {srv.captured_puts}",
            )
            self.assertLessEqual(len(expected_quiz_key), 200)

    def test_e2e_fresh_headless_notebook_execution(self) -> None:
        """T4-06: Execute isolated copies of representative notebooks via ExecutePreprocessor."""
        if h.is_fast_mode():
            targets = [
                h.notebook_path("01", "01b_python_crash_course"),
                h.notebook_path("03", "03a_dimensionality_reduction"),
                h.notebook_path("11", "11a_wet_lab_bo_loop"),
            ]
        else:
            targets = [
                h.notebook_path("01", "01b_python_crash_course"),
                h.notebook_path("03", "03a_dimensionality_reduction"),
                h.notebook_path("06", "06a_crystal_structures_defects_and_databases"),
                h.notebook_path("11", "11a_wet_lab_bo_loop"),
                h.notebook_path("11", "11b_mlip_finetune_and_md"),
                h.notebook_path("11", "11c_inverse_molecule_discovery"),
                h.notebook_path("11", "11d_reviewer_pitfalls_and_checklist"),
            ]

        missing: List[str] = []
        errors: List[str] = []
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for nb_path in targets:
                if not nb_path.is_file():
                    missing.append(nb_path.name)
                    continue
                executed, exec_errs = h.execute_notebook_isolated(nb_path, tmp_path, timeout=180)
                if exec_errs:
                    errors.extend(exec_errs)
                elif executed is not None:
                    nonempty = sum(
                        1
                        for c in executed.cells
                        if c.get("cell_type") == "code" and c.get("outputs")
                    )
                    if nonempty == 0:
                        errors.append(f"{nb_path.name}: executed cleanly but produced 0 cell outputs")

        if missing:
            errors.append(f"Missing target notebooks for execution: {missing}")
        self.assertEqual(errors, [], "Headless notebook execution failed:\n  " + "\n  ".join(errors))


if __name__ == "__main__":
    unittest.main()
