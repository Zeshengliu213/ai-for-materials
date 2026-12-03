"""Tier 1: Positive Feature Coverage (41 tests across F1-F7)."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List, Set

from bs4 import BeautifulSoup

E2E_DIR = Path(__file__).resolve().parent
if str(E2E_DIR) not in sys.path:
    sys.path.insert(0, str(E2E_DIR))

import _helpers as h  # noqa: E402


def _assert_no_errors(test_case: unittest.TestCase, errors: List[str], header: str) -> None:
    if errors:
        preview = "\n  - ".join(errors[:25])
        extra = f"\n  ... (+{len(errors) - 25} more)" if len(errors) > 25 else ""
        test_case.fail(f"{header} ({len(errors)} issue(s)):\n  - {preview}{extra}")


# ===========================================================================
# F1: Expand 03-05 Notebooks (R1) — 6 tests
# ===========================================================================


class TestTier1F1Expand03To05(unittest.TestCase):
    TARGET_MODULES = ("03", "04", "05")

    def test_03_05_inventory_complete(self) -> None:
        """T1-F1-01: All 8 lecture notebooks 03a-05c exist and parse as valid nbformat v4."""
        errors: List[str] = []
        paths = h.lecture_paths_for_modules(self.TARGET_MODULES)
        self.assertEqual(len(paths), 8)
        for p in paths:
            _, err = h.load_notebook(p)
            if err:
                errors.append(err)
        _assert_no_errors(self, errors, "03-05 inventory check failed")

    def test_03_05_granularity_thresholds(self) -> None:
        """T1-F1-02: Each 03a-05c notebook has >=18 cells (>=8 code, >=8 md, <=120 lines/cell)."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            errors.extend(
                h.validate_notebook_structure(
                    p, min_total=18, min_code=8, min_md=8, max_code_lines=120
                )
            )
        _assert_no_errors(self, errors, "03-05 granularity check failed")

    def test_03_05_pedagogical_rhythm_markers(self) -> None:
        """T1-F1-03: Each 03a-05c notebook follows the 4-step pedagogical rhythm markers."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_pedagogical_markers(
                    data, name=p.name, min_explain=3, min_guess=1, min_run=1, min_edit=1
                )
            )
        _assert_no_errors(self, errors, "03-05 pedagogical markers check failed")

    def test_03_05_shape_checks_and_colab_setup(self) -> None:
        """T1-F1-04: Each 03a-05c notebook includes # colab-setup and explicit .shape checks."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_colab_and_shape(
                    data, name=p.name, require_colab=True, require_shape=True
                )
            )
        _assert_no_errors(self, errors, "03-05 colab-setup / .shape check failed")

    def test_03_05_nonempty_outputs_and_figures(self) -> None:
        """T1-F1-05: 03a-05c have 0 errors, >=70% non-empty outputs, >=1 image output each."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_notebook_outputs(
                    data, name=p.name, min_nonempty_ratio=0.70, min_images=1
                )
            )
        _assert_no_errors(self, errors, "03-05 output/figure check failed")

    def test_03_05_counterexample_or_diagnostics(self) -> None:
        """T1-F1-06: Each 03a-05c notebook includes counterexample/comparison diagnostics."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(h.validate_counterexamples(data, name=p.name))
        _assert_no_errors(self, errors, "03-05 counterexample check failed")


# ===========================================================================
# F2: Style & Output Polish 01-05, 09-10 + 09/10 SVGs (R5.1, R5.2) — 6 tests
# ===========================================================================


class TestTier1F2PolishAnd0910SVGs(unittest.TestCase):
    def test_01_05_ai4m_style_adopted(self) -> None:
        """T1-F2-01: Lecture notebooks 01a-01d and 02a-05c adopt ai4m_style."""
        errors: List[str] = []
        paths = h.lecture_paths_for_modules(("01", "02", "03", "04", "05"))
        for p in paths:
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(h.validate_ai4m_style(data, name=p.name, require_if_plotting=False))
        _assert_no_errors(self, errors, "01-05 ai4m_style adoption failed")

    def test_01b_zero_outputs_fixed(self) -> None:
        """T1-F2-02: 01b_python_crash_course.ipynb has >=25 non-empty code outputs & 0 errors."""
        p = h.notebook_path("01", "01b_python_crash_course")
        data, err = h.load_notebook(p)
        self.assertIsNone(err, err)
        assert data is not None
        code_cells = [c for c in data["cells"] if c.get("cell_type") == "code"]
        nonempty = sum(1 for c in code_cells if c.get("outputs"))
        for idx, cell in enumerate(code_cells):
            tags = cell.get("metadata", {}).get("tags", []) or []
            if "raises-exception" in tags:
                continue
            for out in cell.get("outputs", []):
                if out.get("output_type") == "error":
                    self.fail(f"01b cell #{idx} has error output: {out.get('ename')}")
        self.assertGreaterEqual(
            nonempty,
            25,
            f"01b non-empty code outputs {nonempty}/{len(code_cells)} < 25",
        )

    def test_01_05_all_executed_cleanly(self) -> None:
        """T1-F2-03: All 01a-05c lecture notebooks are executed cleanly with execution_count."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(("01", "02", "03", "04", "05")):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_notebook_outputs(
                    data,
                    name=p.name,
                    min_nonempty_ratio=0.50,
                    min_images=0,
                    require_exec_count=True,
                )
            )
        _assert_no_errors(self, errors, "01-05 execution check failed")

    def test_09_10_svg_inventory_and_xml(self) -> None:
        """T1-F2-04: 09/img/oe_*.svg and 10/img/oe_*.svg each have >=6 valid XML SVGs."""
        errors: List[str] = []
        for mod in ("09", "10"):
            img_dir = h.COURSE_DIR / h.MODULE_DIRS[mod] / "img"
            if not img_dir.is_dir():
                errors.append(f"Missing SVG directory: {img_dir}")
                continue
            svgs = sorted(img_dir.glob("oe_*.svg"))
            if len(svgs) < 6:
                errors.append(f"{img_dir}: found {len(svgs)} oe_*.svg files (< 6)")
            for svg in svgs:
                errors.extend(h.validate_svg_file(svg))
        _assert_no_errors(self, errors, "09/10 SVG inventory & XML validation failed")

    def test_09_10_svg_style_contract(self) -> None:
        """T1-F2-05: 09/10 SVGs enforce viewBox=920, #faf9f5 bg, course palette, zero bold."""
        errors: List[str] = []
        for mod in ("09", "10"):
            img_dir = h.COURSE_DIR / h.MODULE_DIRS[mod] / "img"
            if not img_dir.is_dir():
                errors.append(f"Missing SVG directory: {img_dir}")
                continue
            svgs = sorted(img_dir.glob("oe_*.svg"))
            if not svgs:
                errors.append(f"No oe_*.svg files in {img_dir}")
                continue
            for svg in svgs:
                errors.extend(
                    h.validate_svg_file(
                        svg,
                        expected_width=920,
                        require_bg="#faf9f5",
                        require_palette=True,
                        forbid_bold=True,
                    )
                )
        _assert_no_errors(self, errors, "09/10 SVG style contract failed")

    def test_09_10_svg_embedded_and_clean(self) -> None:
        """T1-F2-06: 09a-09c and 10a-10c reference existing img/oe_*.svg files & have 0 errors."""
        errors: List[str] = []
        for mod in ("09", "10"):
            mod_dir = h.COURSE_DIR / h.MODULE_DIRS[mod]
            oe_refs_in_mod: List[str] = []
            for p in h.lecture_paths_for_modules((mod,)):
                data, err = h.load_notebook(p)
                if err:
                    errors.append(err)
                    continue
                assert data is not None
                refs = h.extract_notebook_svg_refs(data)
                for ref in refs:
                    if ref.startswith(("http://", "https://", "data:")):
                        continue
                    target = (mod_dir / ref).resolve()
                    if not target.exists():
                        errors.append(f"{p.name}: broken image reference {ref!r}")
                    if "oe_" in ref and ref.endswith(".svg"):
                        oe_refs_in_mod.append(ref)
                for idx, cell in enumerate(data["cells"]):
                    if cell.get("cell_type") != "code":
                        continue
                    tags = cell.get("metadata", {}).get("tags", []) or []
                    if "raises-exception" in tags:
                        continue
                    for out in cell.get("outputs", []):
                        if out.get("output_type") == "error":
                            errors.append(f"{p.name} cell #{idx} error: {out.get('ename')}")
            if len(oe_refs_in_mod) < 3:
                errors.append(
                    f"Module {mod}: expected >=3 embedded img/oe_*.svg refs across lectures, got {len(oe_refs_in_mod)}"
                )
        _assert_no_errors(self, errors, "09/10 SVG embedding check failed")


# ===========================================================================
# F3: Expand 06-08 Notebooks (R1, R5.2) — 6 tests
# ===========================================================================


class TestTier1F3Expand06To08(unittest.TestCase):
    TARGET_MODULES = ("06", "07", "08")

    def test_06_08_inventory_complete(self) -> None:
        """T1-F3-01: All 9 lecture notebooks 06a-08c exist and parse as valid nbformat v4."""
        errors: List[str] = []
        paths = h.lecture_paths_for_modules(self.TARGET_MODULES)
        self.assertEqual(len(paths), 9)
        for p in paths:
            _, err = h.load_notebook(p)
            if err:
                errors.append(err)
        _assert_no_errors(self, errors, "06-08 inventory check failed")

    def test_06_08_granularity_thresholds(self) -> None:
        """T1-F3-02: Each 06a-08c notebook has >=18 cells (>=8 code, >=8 md, <=120 lines/cell)."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            errors.extend(
                h.validate_notebook_structure(
                    p, min_total=18, min_code=8, min_md=8, max_code_lines=120
                )
            )
        _assert_no_errors(self, errors, "06-08 granularity check failed")

    def test_06_08_pedagogical_rhythm_markers(self) -> None:
        """T1-F3-03: Each 06a-08c notebook contains 📘(>=3), 🤔(>=1), ▶️(>=1), ✏️(>=1)."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_pedagogical_markers(
                    data, name=p.name, min_explain=3, min_guess=1, min_run=1, min_edit=1
                )
            )
        _assert_no_errors(self, errors, "06-08 pedagogical markers check failed")

    def test_06_08_colab_ai4m_and_shape(self) -> None:
        """T1-F3-04: Each 06a-08c notebook has # colab-setup, ai4m_style, and .shape check."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_colab_and_shape(
                    data, name=p.name, require_colab=True, require_shape=True
                )
            )
            errors.extend(h.validate_ai4m_style(data, name=p.name, require_if_plotting=False))
        _assert_no_errors(self, errors, "06-08 colab/ai4m/shape check failed")

    def test_06_08_outputs_and_visuals(self) -> None:
        """T1-F3-05: 06a-08c have 0 errors, >=70% non-empty outputs, >=1 image output each."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_notebook_outputs(
                    data, name=p.name, min_nonempty_ratio=0.70, min_images=1
                )
            )
        _assert_no_errors(self, errors, "06-08 output/visual check failed")

    def test_06_08_no_placeholder_code(self) -> None:
        """T1-F3-06: 06a-08c lecture code cells contain zero TODO/NotImplementedError stubs."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(self.TARGET_MODULES):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(h.validate_no_placeholders(data, name=p.name))
        _assert_no_errors(self, errors, "06-08 placeholder check failed")


# ===========================================================================
# F4: Module 11 (11a-11d) & Cheat Sheet SVGs (01-11) (R4) — 5 tests
# ===========================================================================


class TestTier1F4Module11AndCheatSheets(unittest.TestCase):
    def test_module11_structure_complete(self) -> None:
        """T1-F4-01: Module 11 dir has README.md and all 4 notebooks 11a-11d."""
        m11_dir = h.COURSE_DIR / h.MODULE_DIRS["11"]
        self.assertTrue(m11_dir.is_dir(), f"Missing Module 11 directory: {m11_dir}")
        readme = m11_dir / "README.md"
        self.assertTrue(readme.is_file() and readme.stat().st_size > 100, "Missing/empty 11/README.md")
        for p in h.lecture_paths_for_modules(("11",)):
            self.assertTrue(p.is_file(), f"Missing Module 11 notebook: {p}")

    def test_module11_notebooks_style_and_outputs(self) -> None:
        """T1-F4-02: 11a-11d are valid nbformat v4 with # colab-setup, ai4m_style, and 0 error outputs."""
        errors: List[str] = []
        for p in h.lecture_paths_for_modules(("11",)):
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            errors.extend(
                h.validate_colab_and_shape(data, name=p.name, require_colab=True, require_shape=False)
            )
            errors.extend(h.validate_ai4m_style(data, name=p.name, require_if_plotting=True))
            errors.extend(
                h.validate_notebook_outputs(
                    data, name=p.name, min_nonempty_ratio=0.60, min_images=0
                )
            )
            if p.name.startswith("11d_"):
                full_text = "\n".join(h._cell_source(c) for c in data["cells"])
                if "📘" not in full_text or ("checklist" not in full_text.lower() and "自查" not in full_text):
                    errors.append(f"{p.name}: expected 📘 and checklist/自查 content")
            else:
                errors.extend(
                    h.validate_pedagogical_markers(
                        data, name=p.name, min_explain=2, min_guess=1, min_run=1, min_edit=1
                    )
                )
        _assert_no_errors(self, errors, "Module 11 style/output check failed")

    def test_module11_domain_content_and_fallback(self) -> None:
        """T1-F4-03: 11a-11d cover BO/Pareto/SHAP, MLIP+ASE+fallback, SELFIES/SA/Chemprop, 10 pitfalls."""
        checks = {
            "11a_wet_lab_bo_loop": (("shap",), ("pareto", "帕累托"), ("group", "分组")),
            "11b_mlip_finetune_and_md": (("ase",), ("mace", "chgnet"), ("except", "fallback", "替代")),
            "11c_inverse_molecule_discovery": (("selfies",), ("chemprop",), ("sa", "sascorer", "可合成")),
            "11d_reviewer_pitfalls_and_checklist": (("10", "十大"), ("自查", "checklist"), ("泄漏", "leakage")),
        }
        errors: List[str] = []
        for stem, groups in checks.items():
            p = h.notebook_path("11", stem)
            data, err = h.load_notebook(p)
            if err:
                errors.append(err)
                continue
            assert data is not None
            text = "\n".join(h._cell_source(c) for c in data["cells"]).lower()
            for alts in groups:
                if not any(kw in text for kw in alts):
                    errors.append(f"{p.name}: missing required domain topic {alts}")
        _assert_no_errors(self, errors, "Module 11 domain content check failed")

    def test_cheatsheets_11_svgs_exist_and_valid(self) -> None:
        """T1-F4-04: All 11 SVG cheat sheets ch01..ch11 exist and parse cleanly with >=10 <text> nodes."""
        errors: List[str] = []
        self.assertTrue(
            h.CHEATSHEETS_DIR.is_dir(), f"Missing cheatsheets directory: {h.CHEATSHEETS_DIR}"
        )
        for num in range(1, 12):
            svg_path = h.CHEATSHEETS_DIR / f"ch{num:02d}_cheatsheet.svg"
            errors.extend(h.validate_svg_file(svg_path, min_text_nodes=10))
        _assert_no_errors(self, errors, "Cheat sheets XML/text validation failed")

    def test_cheatsheets_svg_only_and_palette(self) -> None:
        """T1-F4-05: Cheat sheets directory uses SVG-only (no PNG/PDF) and course palette."""
        self.assertTrue(
            h.CHEATSHEETS_DIR.is_dir(), f"Missing cheatsheets directory: {h.CHEATSHEETS_DIR}"
        )
        bad_files = [
            p.name
            for p in h.CHEATSHEETS_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".pdf")
        ]
        self.assertEqual(bad_files, [], f"Non-SVG cheatsheet substitutes found: {bad_files}")
        errors: List[str] = []
        for num in range(1, 12):
            svg_path = h.CHEATSHEETS_DIR / f"ch{num:02d}_cheatsheet.svg"
            errors.extend(h.validate_svg_file(svg_path, require_palette=True))
        _assert_no_errors(self, errors, "Cheat sheets palette check failed")


# ===========================================================================
# F5: Sub-lesson Slides & Voiceover Scripts 02a-10c (R2) — 5 tests
# ===========================================================================


class TestTier1F5SlidesAndVoiceover(unittest.TestCase):
    def test_slides_28_sublesson_dirs_exist(self) -> None:
        """T1-F5-01: All 28 sub-lesson slide directories (02a-10c) exist."""
        self.assertEqual(len(h.SLIDE_SLUGS_28), 28)
        missing = [
            slug for slug in h.SLIDE_SLUGS_28 if not (h.SLIDES_DIR / slug).is_dir()
        ]
        self.assertEqual(missing, [], f"Missing slide directories ({len(missing)}): {missing}")

    def test_slides_required_files_per_deck(self) -> None:
        """T1-F5-02: Each of 28 decks (+ 01a logos) has build script, index.html, voiceover, logos."""
        errors: List[str] = []
        for slug in h.SLIDE_SLUGS_28:
            prefix = slug.split("_", 1)[0]
            errors.extend(h.validate_slide_deck_files(h.SLIDES_DIR / slug, prefix, check_logos=True))
        # Also verify 01a logo bug is fixed per M3 scope
        d01a = h.SLIDES_DIR / "01a_ai_for_materials_intro"
        for logo in ("liu_logo.png", "loe_logo.png"):
            if not (d01a / "figs" / logo).is_file():
                errors.append(f"01a_ai_for_materials_intro: missing figs/{logo}")
        _assert_no_errors(self, errors, "Slide deck required files check failed")

    def test_slides_build_scripts_run_cleanly(self) -> None:
        """T1-F5-03: All 28 build_<XXx>_slides.py scripts execute cleanly in isolated temp copies."""
        errors: List[str] = []
        engine_src = h.SLIDES_DIR / "oe_html_engine.py"
        self.assertTrue(engine_src.is_file(), f"Missing {engine_src}")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_slides = Path(tmp) / "slides"
            tmp_slides.mkdir(parents=True, exist_ok=True)
            shutil.copy2(engine_src, tmp_slides / "oe_html_engine.py")
            for slug in h.SLIDE_SLUGS_28:
                prefix = slug.split("_", 1)[0]
                src_dir = h.SLIDES_DIR / slug
                script = src_dir / f"build_{prefix}_slides.py"
                if not script.is_file():
                    errors.append(f"{slug}: missing {script.name}")
                    continue
                dst_dir = tmp_slides / slug
                shutil.copytree(src_dir, dst_dir)
                proc = subprocess.run(
                    [sys.executable, script.name],
                    cwd=str(dst_dir),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60,
                )
                if proc.returncode != 0:
                    err_tail = (proc.stderr or proc.stdout).strip().splitlines()[-3:]
                    errors.append(f"{slug}/{script.name} exited {proc.returncode}: {' | '.join(err_tail)}")
                elif not (dst_dir / "index.html").is_file() or (dst_dir / "index.html").stat().st_size == 0:
                    errors.append(f"{slug}/{script.name} produced empty/missing index.html")
        _assert_no_errors(self, errors, "Slide build scripts execution failed")

    def test_slides_html_n_key_chinese_notes(self) -> None:
        """T1-F5-04: All 28 index.html decks have >=8 slides, Chinese data-notes, #notesDrawer, font-weight 400."""
        errors: List[str] = []
        for slug in h.SLIDE_SLUGS_28:
            html_path = h.SLIDES_DIR / slug / "index.html"
            _, deck_errs = h.validate_slide_html(
                html_path, min_slides=8, require_chinese_notes=True, check_local_images=True
            )
            errors.extend(deck_errs)
        _assert_no_errors(self, errors, "Slide HTML N-key/Chinese notes check failed")

    def test_slides_voiceover_scripts_match_decks(self) -> None:
        """T1-F5-05: All 28 <XXx>_voiceover_script.md files have Chinese narration & matching slide headers."""
        errors: List[str] = []
        for slug in h.SLIDE_SLUGS_28:
            prefix = slug.split("_", 1)[0]
            deck_dir = h.SLIDES_DIR / slug
            html_path = deck_dir / "index.html"
            slide_count = None
            if html_path.is_file():
                soup = BeautifulSoup(html_path.read_text(encoding="utf-8", errors="replace"), "lxml")
                slide_count = len(soup.select("section.slide"))
            md_path = deck_dir / f"{prefix}_voiceover_script.md"
            errors.extend(
                h.validate_voiceover_script(md_path, expected_slide_count=slide_count, min_chars=1500)
            )
        _assert_no_errors(self, errors, "Voiceover script parity check failed")


# ===========================================================================
# F6: Interactive HTML Guides 01-10 (R3) — 6 tests
# ===========================================================================


class TestTier1F6InteractiveGuides(unittest.TestCase):
    def test_guides_inventory_complete(self) -> None:
        """T1-F6-01: All 11 interactive HTML guides exist and are valid UTF-8 HTML5."""
        errors: List[str] = []
        for _, rel in h.GUIDE_PATHS:
            p = h.COURSE_DIR / rel
            if not p.is_file():
                errors.append(f"Missing guide HTML: {rel}")
                continue
            txt = p.read_text(encoding="utf-8", errors="replace")
            if "<!doctype html>" not in txt.lower() or len(txt) < 2000:
                errors.append(f"{p.name}: invalid or trivial HTML5 guide")
        _assert_no_errors(self, errors, "Interactive guide inventory check failed")

    def test_guides_zero_external_cdn_urls(self) -> None:
        """T1-F6-02: All 11 interactive guides contain zero external http(s):// CDN URLs."""
        errors: List[str] = []
        for _, rel in h.GUIDE_PATHS:
            p = h.COURSE_DIR / rel
            if not p.is_file():
                errors.append(f"Missing guide HTML: {rel}")
                continue
            hits = h.find_external_cdn_urls(p.read_text(encoding="utf-8", errors="replace"))
            if hits:
                errors.append(f"{p.name}: external CDN URLs found: {hits[:4]}")
        _assert_no_errors(self, errors, "Guides zero-CDN check failed")

    def test_guides_inline_js_syntax_valid(self) -> None:
        """T1-F6-03: All inline <script> blocks across the 11 guides pass node --check."""
        errors: List[str] = []
        for _, rel in h.GUIDE_PATHS:
            p = h.COURSE_DIR / rel
            if not p.is_file():
                errors.append(f"Missing guide HTML: {rel}")
                continue
            soup = BeautifulSoup(p.read_text(encoding="utf-8", errors="replace"), "lxml")
            scripts = [s.string or s.get_text() for s in soup.find_all("script") if not s.get("src")]
            if not scripts:
                errors.append(f"{p.name}: missing inline <script> logic")
                continue
            errors.extend(h.check_inline_js_syntax(scripts, label=p.name))
        _assert_no_errors(self, errors, "Guides JS syntax check failed")

    def test_guides_interactive_controls_and_svg(self) -> None:
        """T1-F6-04: Each guide has >=1 <svg>/<canvas>, >=2 interactive controls, valid IDs, and resolving #anchors."""
        errors: List[str] = []
        for _, rel in h.GUIDE_PATHS:
            p = h.COURSE_DIR / rel
            errors.extend(
                h.validate_guide_html(
                    p, min_controls=2, require_visual=True, check_js=False, check_ids=True
                )
            )
        _assert_no_errors(self, errors, "Guides DOM interactive controls check failed")

    def test_guides_chapter_topic_coverage(self) -> None:
        """T1-F6-05: Core domain concepts appear in 04, 05, 06, 08, 09, 10 guides."""
        topic_specs = {
            "04": (("gpr", "高斯过程"), ("ei", "ucb")),
            "05": (("共轭", "外推", "morgan", "smiles", "shap"),),
            "06": (("截断", "cutoff", "晶体", "crystal", "xrd"),),
            "08": (("attention", "注意力"), ("transformer", "softmax")),
            "09": (("diffusion", "扩散"), ("vae", "降噪", "elbo", "去噪")),
            "10": (("gnn", "图神经网络"), ("过平滑", "oversmooth", "over-smooth")),
        }
        path_map = dict(h.GUIDE_PATHS)
        errors: List[str] = []
        for key, keyword_groups in topic_specs.items():
            p = h.COURSE_DIR / path_map[key]
            if not p.is_file():
                errors.append(f"Missing guide HTML: {path_map[key]}")
                continue
            txt = p.read_text(encoding="utf-8", errors="replace").lower()
            for alts in keyword_groups:
                if not any(kw in txt for kw in alts):
                    errors.append(f"{p.name}: missing required topic keywords {alts}")
        _assert_no_errors(self, errors, "Guides domain topic coverage failed")

    def test_01_basics_guide_clean_ids(self) -> None:
        """T1-F6-06: 01_basics_guide.html uses valid ASCII element IDs and resolving #anchors."""
        p = h.COURSE_DIR / dict(h.GUIDE_PATHS)["01"]
        errors = h.validate_guide_html(
            p, min_controls=2, require_visual=True, check_js=False, check_ids=True
        )
        _assert_no_errors(self, errors, "01_basics_guide.html ID hygiene check failed")


# ===========================================================================
# F7: Website Integration, R6 Quizzes, Fonts, Docs & CI Smoke — 7 tests
# ===========================================================================


class TestTier1F7WebsiteQuizzesDocsCI(unittest.TestCase):
    def test_website_dist_core_pages_and_module11(self) -> None:
        """T1-F7-01: dist/ has portal pages, Module 11 HTMLs, and templates/thumbs/11.svg."""
        errors: List[str] = []
        for page in ("index.html", "syllabus.html", "guide.html", "slides.html", "exercises.html", "assets/search-index.js"):
            if not (h.DIST_DIR / page).is_file():
                errors.append(f"Missing dist/{page}")

        m11_mods = list((h.DIST_DIR / "modules").glob("11-*.html")) if (h.DIST_DIR / "modules").is_dir() else []
        if not m11_mods:
            errors.append("Missing dist/modules/11-*.html")

        m11_nbs = list((h.DIST_DIR / "notebooks").glob("11-*/*.html")) if (h.DIST_DIR / "notebooks").is_dir() else []
        if len(m11_nbs) < 4:
            errors.append(f"Expected >=4 Module 11 notebook pages in dist/, got {len(m11_nbs)}")

        thumb11 = h.WEBSITE_DIR / "templates" / "thumbs" / "11.svg"
        if not thumb11.is_file():
            errors.append(f"Missing {thumb11.relative_to(h.COURSE_DIR)}")
        _assert_no_errors(self, errors, "Website dist core & Module 11 check failed")

    def test_website_guides_and_cheatsheets_integrated(self) -> None:
        """T1-F7-02: Interactive guides & 11 cheat sheets are published in dist/ and linked in nav/pages."""
        errors: List[str] = []
        if not h.DIST_DIR.is_dir():
            self.fail(f"Missing dist directory: {h.DIST_DIR}")

        all_dist_names = {p.name for p in h.DIST_DIR.rglob("*") if p.is_file()}
        for _, rel in h.GUIDE_PATHS:
            fname = Path(rel).name
            if fname not in all_dist_names:
                errors.append(f"Guide {fname} not published anywhere inside website/dist/")

        for num in range(1, 12):
            cs_name = f"ch{num:02d}_cheatsheet.svg"
            if cs_name not in all_dist_names:
                errors.append(f"Cheat sheet {cs_name} not published inside website/dist/")

        index_html = h.DIST_DIR / "index.html"
        if index_html.is_file():
            soup = BeautifulSoup(index_html.read_text(encoding="utf-8", errors="replace"), "lxml")
            nav = soup.select_one("header .nav-links")
            if not h.has_interactive_guides_nav_link(nav):
                errors.append(
                    "Top navigation bar lacks interactive guides/sandbox link distinct from guide.html"
                )

        # Verify at least one dist page links to a *_guide.html and ch01_cheatsheet.svg
        dist_html_blob = "\n".join(
            p.read_text(encoding="utf-8", errors="replace")
            for p in list(h.DIST_DIR.glob("*.html")) + list((h.DIST_DIR / "modules").glob("*.html"))
            if p.is_file()
        )
        if "_guide.html" not in dist_html_blob:
            errors.append("No dist portal/module page links to any *_guide.html")
        if "ch01_cheatsheet.svg" not in dist_html_blob:
            errors.append("No dist portal/module page links to ch01_cheatsheet.svg")

        errors.extend(h.validate_dist_internal_links(h.DIST_DIR))

        _assert_no_errors(self, errors, "Website guides/cheatsheets integration failed")

    def test_website_r6_quizzes_in_all_sections(self) -> None:
        """T1-F7-03: Every lecture section HTML in dist/notebooks/*/*.html embeds 3-5 R6 quiz cards."""
        nb_root = h.DIST_DIR / "notebooks"
        self.assertTrue(nb_root.is_dir(), f"Missing {nb_root}")
        lecture_pages = sorted(
            p for p in nb_root.glob("*/*.html") if "exercise" not in p.stem.lower()
        )
        self.assertGreaterEqual(len(lecture_pages), 30, f"Expected >=30 lecture pages in dist/notebooks, got {len(lecture_pages)}")

        errors: List[str] = []
        for page in lecture_pages:
            mod_slug = page.parent.name
            expected_key = f"quiz/{mod_slug}/{page.stem}.html"
            raw = page.read_text(encoding="utf-8", errors="replace")
            errors.extend(
                h.validate_quiz_contract(raw, expected_quiz_key=expected_key, label=f"{mod_slug}/{page.name}")
            )
            if len(errors) >= 15:
                break
        _assert_no_errors(self, errors, "R6 interactive quiz embedding failed")

    def test_website_quiz_progress_js_contract(self) -> None:
        """T1-F7-04: dist/assets/ JS contains ai4m-progress, ai4m-quiz-state, and /api/progress hooks."""
        assets_dir = h.DIST_DIR / "assets"
        self.assertTrue(assets_dir.is_dir(), f"Missing {assets_dir}")
        js_blob = "\n".join(
            p.read_text(encoding="utf-8", errors="replace")
            for p in assets_dir.glob("*.js")
            if p.name != "search-index.js"
        )
        for token in ("ai4m-progress", "ai4m-quiz-state", "/api/progress"):
            self.assertIn(token, js_blob, f"Missing required progress/quiz JS hook: {token!r}")

    def test_website_font_subset_covers_new_hanzi(self) -> None:
        """T1-F7-05: NotoSerifSC-subset.woff2 covers gather_charset() plus 01-11 & guide Hanzi."""
        self.assertTrue(h.BUILD_FONTS_PY.is_file(), f"Missing {h.BUILD_FONTS_PY}")
        spec = importlib.util.spec_from_file_location("ai4m_build_fonts", str(h.BUILD_FONTS_PY))
        assert spec and spec.loader
        bf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bf)  # type: ignore[union-attr]

        chars: Set[str] = set(bf.gather_charset())
        # Also include heading/UI Chinese characters from guides and Module 11 notebooks
        for _, rel in h.GUIDE_PATHS:
            gp = h.COURSE_DIR / rel
            if gp.is_file():
                soup = BeautifulSoup(gp.read_text(encoding="utf-8", errors="replace"), "lxml")
                for tag in soup.find_all(["title", "h1", "h2", "h3"]):
                    chars |= set(tag.get_text())

        filtered_chars = {
            c for c in chars if h.CN_RE.match(c) or (0x20 <= ord(c) < 0x7F)
        }
        glyph_count, missing = h.validate_woff2_coverage(h.FONTS_WOFF2, filtered_chars)
        self.assertGreater(glyph_count, 1000, f"Unexpectedly small font cmap: {glyph_count}")
        self.assertEqual(
            missing,
            [],
            f"NotoSerifSC-subset.woff2 missing {len(missing)} chars: {''.join(missing[:40])}",
        )

    def test_docs_readme_and_roadmap_no_dead_links(self) -> None:
        """T1-F7-06: course/README.md and AI_for_Materials_学习路线图.md have zero dead/stale links."""
        errors: List[str] = []
        errors.extend(h.scan_markdown_links(h.COURSE_README))
        errors.extend(h.scan_markdown_links(h.ROADMAP_MD))
        readme_text = h.COURSE_README.read_text(encoding="utf-8", errors="replace")
        if "11a_wet_lab_bo_loop" not in readme_text:
            errors.append("course/README.md: missing Module 11 (11a_wet_lab_bo_loop) entries")
        _assert_no_errors(self, errors, "Docs dead-link / stale-path scan failed")

    def test_ci_smoke_test_and_requirements(self) -> None:
        """T1-F7-07: course/tools/ci_smoke_test.py exists/valid & website/requirements.txt allows markdown-it-py 4.x."""
        errors: List[str] = []
        if not h.CI_SMOKE_PY.is_file():
            errors.append(f"Missing CI smoke test script: {h.CI_SMOKE_PY}")
        else:
            code = h.CI_SMOKE_PY.read_text(encoding="utf-8", errors="replace")
            try:
                compile(code, str(h.CI_SMOKE_PY), "exec")
            except SyntaxError as exc:
                errors.append(f"Syntax error in ci_smoke_test.py: {exc}")

        if not h.REQUIREMENTS_TXT.is_file():
            errors.append(f"Missing {h.REQUIREMENTS_TXT}")
        else:
            req = h.REQUIREMENTS_TXT.read_text(encoding="utf-8", errors="replace")
            if "<4" in req and "markdown-it-py" in req:
                errors.append("website/requirements.txt still pins stale 'markdown-it-py<4' vs installed 4.0.0")
        _assert_no_errors(self, errors, "CI smoke test & requirements check failed")


if __name__ == "__main__":
    unittest.main()
