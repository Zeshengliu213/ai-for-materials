"""Tier 2: Boundary & Negative Cases on Isolated Temp Fixtures (35 tests; 5 per F1-F7)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

E2E_DIR = Path(__file__).resolve().parent
if str(E2E_DIR) not in sys.path:
    sys.path.insert(0, str(E2E_DIR))

import _helpers as h  # noqa: E402


def _make_nb(cells: list) -> dict:
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12.0"},
        },
        "cells": cells,
    }


def _md_cell(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text}


def _code_cell(code: str, outputs: list | None = None, exec_count: int | None = 1) -> dict:
    return {
        "cell_type": "code",
        "execution_count": exec_count,
        "metadata": {},
        "outputs": outputs if outputs is not None else [],
        "source": code,
    }


def _text_out(text: str) -> dict:
    return {"output_type": "stream", "name": "stdout", "text": text}


# ===========================================================================
# F1 Negative/Boundary Cases (5 tests)
# ===========================================================================


class TestTier2F1Boundary(unittest.TestCase):
    def test_reject_monolithic_low_cell_notebook(self) -> None:
        """T2-F1-01: Reject low-granularity 7-cell notebook lacking markers."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "03a_bad.ipynb"
            nb = _make_nb([_md_cell("Intro")] * 5 + [_code_cell("x = 1")] * 2)
            p.write_text(json.dumps(nb), encoding="utf-8")
            errs = h.validate_notebook_structure(p, min_total=18, min_code=8, min_md=8)
            self.assertTrue(errs, "Expected granularity validator to reject 7-cell notebook")
            self.assertTrue(any("total cells 7 < 18" in e for e in errs))

    def test_reject_missing_prediction_or_edit_marker(self) -> None:
        """T2-F1-02: Reject 20-cell notebook missing 🤔 or ✏️ marker."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "04a_no_markers.ipynb"
            cells = [_md_cell("📘 讲解\n▶️ 运行看看")] * 10 + [_code_cell("print(1)", [_text_out("1\n")])] * 10
            nb = _make_nb(cells)
            p.write_text(json.dumps(nb), encoding="utf-8")
            errs = h.validate_pedagogical_markers(nb, name=p.name)
            self.assertTrue(any("🤔" in e for e in errs))
            self.assertTrue(any("✏" in e for e in errs))

    def test_reject_notebook_with_error_output(self) -> None:
        """T2-F1-03: Reject notebook cell containing error output (ZeroDivisionError)."""
        nb = _make_nb([
            _code_cell(
                "1 / 0",
                outputs=[{"output_type": "error", "ename": "ZeroDivisionError", "evalue": "division by zero", "traceback": []}],
            )
        ])
        errs = h.validate_notebook_outputs(nb, name="err.ipynb", min_nonempty_ratio=0.0, min_images=0)
        self.assertTrue(any("ZeroDivisionError" in e for e in errs))

    def test_reject_notebook_missing_shape_check(self) -> None:
        """T2-F1-04: Reject expanded notebook lacking matrix .shape checks."""
        nb = _make_nb([_md_cell("📘 🤔 ▶️ ✏️")] * 10 + [_code_cell("# colab-setup\nimport numpy as np\na = np.zeros((2, 3))")] * 10)
        errs = h.validate_colab_and_shape(nb, name="noshape.ipynb", require_colab=True, require_shape=True)
        self.assertTrue(any(".shape" in e for e in errs))

    def test_reject_malformed_ipynb_json(self) -> None:
        """T2-F1-05: Catch invalid JSON in malformed .ipynb without crashing."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "broken.ipynb"
            p.write_text("{bad json", encoding="utf-8")
            data, err = h.load_notebook(p)
            self.assertIsNone(data)
            self.assertIsNotNone(err)
            self.assertIn("JSON", err or "")


# ===========================================================================
# F2 Negative/Boundary Cases (5 tests)
# ===========================================================================


class TestTier2F2Boundary(unittest.TestCase):
    def test_reject_svg_wrong_viewbox_width(self) -> None:
        """T2-F2-01: Reject oe_*.svg whose viewBox width is 640 instead of 920."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "oe_bad.svg"
            p.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 300" style="background:#faf9f5">'
                '<rect width="640" height="300" fill="#faf9f5"/><text x="10" y="20" fill="#1F4E79">Hi</text></svg>',
                encoding="utf-8",
            )
            errs = h.validate_svg_file(p, expected_width=920, require_bg="#faf9f5", require_palette=True)
            self.assertTrue(any("640" in e and "920" in e for e in errs))

    def test_reject_svg_with_bold_font_weight(self) -> None:
        """T2-F2-02: Reject oe_*.svg containing bold or 700 font-weight."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "oe_bold.svg"
            p.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 300">'
                '<rect width="920" height="300" fill="#faf9f5"/>'
                '<text x="10" y="20" font-weight="bold" fill="#1F4E79">Bold</text></svg>',
                encoding="utf-8",
            )
            errs = h.validate_svg_file(p, expected_width=920, forbid_bold=True)
            self.assertTrue(any("bold" in e.lower() for e in errs))

    def test_reject_corrupt_or_xxe_svg_xml(self) -> None:
        """T2-F2-03: Reject unclosed XML and unsafe DOCTYPE entities via defusedxml."""
        with tempfile.TemporaryDirectory() as tmp:
            p1 = Path(tmp) / "oe_unclosed.svg"
            p1.write_text('<svg xmlns="http://www.w3.org/2000/svg"><rect></svg>', encoding="utf-8")
            self.assertTrue(h.validate_svg_file(p1))

            p2 = Path(tmp) / "oe_xxe.svg"
            p2.write_text(
                '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>'
                '<svg xmlns="http://www.w3.org/2000/svg"><text>&xxe;</text></svg>',
                encoding="utf-8",
            )
            self.assertTrue(h.validate_svg_file(p2))

    def test_reject_zero_output_lecture_notebook(self) -> None:
        """T2-F2-04: Reject lecture notebook with 0% non-empty outputs (01b regression guard)."""
        nb = _make_nb([_code_cell(f"x_{i} = {i}", outputs=[]) for i in range(10)])
        errs = h.validate_notebook_outputs(nb, name="01b_copy.ipynb", min_nonempty_ratio=0.70, min_images=0)
        self.assertTrue(any("0/10" in e for e in errs))

    def test_reject_missing_ai4m_style_in_plotting_nb(self) -> None:
        """T2-F2-05: Reject plotting notebook that imports matplotlib without ai4m_style."""
        nb = _make_nb([_code_cell("import matplotlib.pyplot as plt\nplt.plot([1,2],[3,4])")])
        errs = h.validate_ai4m_style(nb, name="no_style.ipynb", require_if_plotting=True)
        self.assertTrue(any("ai4m_style" in e for e in errs))


# ===========================================================================
# F3 Negative/Boundary Cases (5 tests)
# ===========================================================================


class TestTier2F3Boundary(unittest.TestCase):
    def test_reject_06_08_missing_colab_setup(self) -> None:
        """T2-F3-01: Reject 06a copy lacking # colab-setup cell."""
        nb = _make_nb([_code_cell("import numpy as np\narr = np.zeros((2,2))\nprint(arr.shape)")])
        errs = h.validate_colab_and_shape(nb, name="06a_copy.ipynb", require_colab=True, require_shape=True)
        self.assertTrue(any("# colab-setup" in e for e in errs))

    def test_reject_06_08_oversized_monolithic_code_cell(self) -> None:
        """T2-F3-02: Flag single code cell exceeding 120-line threshold (220 lines)."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "06a_mono.ipynb"
            big_code = "\n".join(f"x_{i} = {i}" for i in range(220))
            cells = [_md_cell("md")] * 10 + [_code_cell(big_code)] + [_code_cell("y = 1")] * 9
            p.write_text(json.dumps(_make_nb(cells)), encoding="utf-8")
            errs = h.validate_notebook_structure(p, min_total=18, min_code=8, min_md=8, max_code_lines=120)
            self.assertTrue(any("220 lines > max 120" in e for e in errs))

    def test_reject_06_08_empty_image_outputs(self) -> None:
        """T2-F3-03: Reject lecture notebook with text outputs only and 0 figure outputs."""
        nb = _make_nb([_code_cell("print('ok')", [_text_out("ok\n")]) for _ in range(5)])
        errs = h.validate_notebook_outputs(nb, name="07b_noimg.ipynb", min_nonempty_ratio=0.70, min_images=1)
        self.assertTrue(any("image output count 0 < 1" in e for e in errs))

    def test_reject_06_08_placeholder_todo_code(self) -> None:
        """T2-F3-04: Reject lecture code cell containing NotImplementedError or non-exercise # TODO."""
        nb_notimpl = _make_nb([_code_cell('def step():\n    raise NotImplementedError("TODO")')])
        errs_notimpl = h.validate_no_placeholders(nb_notimpl, name="08a_stub.ipynb")
        self.assertTrue(any("NotImplementedError" in e for e in errs_notimpl))

        nb_todo = _make_nb([_code_cell("x = 1\n# TODO: finish lecture demo implementation\nprint(x)")])
        errs_todo = h.validate_no_placeholders(nb_todo, name="08a_todo.ipynb")
        self.assertTrue(any("TODO" in e for e in errs_todo))

        # Inline student exercise cell with # TODO is exempted, but raise NotImplementedError is still rejected
        nb_exercise_ok = _make_nb([_code_cell("# 🏋️ 练习 06a-1：在此编写代码\n# TODO: 计算晶体密度")])
        self.assertEqual(h.validate_no_placeholders(nb_exercise_ok, name="06a_ex.ipynb"), [])

        nb_exercise_bad = _make_nb([_code_cell("# 🏋️ 练习 06a-1\nraise NotImplementedError()")])
        self.assertTrue(
            any("NotImplementedError" in e for e in h.validate_no_placeholders(nb_exercise_bad, name="06a_bad.ipynb"))
        )

    def test_reject_06_08_missing_ai4m_mplstyle(self) -> None:
        """T2-F3-05: Reject 07a copy when ai4m_style is not adopted."""
        nb = _make_nb([_code_cell("import torch\nprint(torch.__version__)")])
        errs = h.validate_ai4m_style(nb, name="07a_copy.ipynb", require_if_plotting=False)
        self.assertTrue(any("ai4m_style" in e for e in errs))


# ===========================================================================
# F4 Negative/Boundary Cases (5 tests)
# ===========================================================================


class TestTier2F4Boundary(unittest.TestCase):
    def test_reject_empty_or_non_svg_cheatsheet(self) -> None:
        """T2-F4-01: Reject empty file or PNG binary masked as .svg cheatsheet."""
        with tempfile.TemporaryDirectory() as tmp:
            p_empty = Path(tmp) / "ch01_cheatsheet.svg"
            p_empty.write_text("", encoding="utf-8")
            self.assertTrue(h.validate_svg_file(p_empty))

            p_png = Path(tmp) / "ch02_cheatsheet.svg"
            p_png.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            self.assertTrue(h.validate_svg_file(p_png))

    def test_reject_pdf_or_png_cheatsheet_substitute(self) -> None:
        """T2-F4-02: Detect missing .svg when .png substitute exists in temp cheatsheets dir."""
        with tempfile.TemporaryDirectory() as tmp:
            cs_dir = Path(tmp) / "cheatsheets"
            cs_dir.mkdir()
            (cs_dir / "ch01_cheatsheet.png").write_bytes(b"\x89PNG")
            errs = h.validate_svg_file(cs_dir / "ch01_cheatsheet.svg")
            self.assertTrue(any("Missing SVG" in e for e in errs))

    def test_reject_m11_uncaught_missing_optional_lib(self) -> None:
        """T2-F4-03: Uncaught missing heavy library import fails ExecutePreprocessor."""
        with tempfile.TemporaryDirectory() as tmp:
            nb_dir = Path(tmp) / "11 - Capstone"
            nb_dir.mkdir()
            nb_path = nb_dir / "11b_bad.ipynb"
            nb_path.write_text(
                json.dumps(_make_nb([_code_cell("import nonexistent_mlip_pkg_xyz123")])),
                encoding="utf-8",
            )
            _, errs = h.execute_notebook_isolated(nb_path, Path(tmp) / "exec", timeout=60)
            self.assertTrue(errs, "Expected ModuleNotFoundError execution failure")
            self.assertTrue(any("nonexistent_mlip_pkg_xyz123" in e or "ModuleNotFoundError" in e for e in errs))

    def test_reject_m11_missing_sublesson_11d(self) -> None:
        """T2-F4-04: Module 11 check detects missing 11d_reviewer_pitfalls_and_checklist.ipynb."""
        with tempfile.TemporaryDirectory() as tmp:
            m11 = Path(tmp) / "11 - Capstone & Publication Workflow"
            m11.mkdir()
            for stem in ("11a_wet_lab_bo_loop", "11b_mlip_finetune_and_md", "11c_inverse_molecule_discovery"):
                (m11 / f"{stem}.ipynb").write_text(json.dumps(_make_nb([_md_cell("ok")])), encoding="utf-8")
            _, err = h.load_notebook(m11 / "11d_reviewer_pitfalls_and_checklist.ipynb")
            self.assertIsNotNone(err)
            self.assertIn("missing", (err or "").lower())

    def test_reject_cheatsheet_svg_zero_text_nodes(self) -> None:
        """T2-F4-05: Reject blank/textless cheatsheet SVG with 0 <text> nodes."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ch03_cheatsheet.svg"
            p.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 600">'
                '<rect width="920" height="600" fill="#1F4E79"/></svg>',
                encoding="utf-8",
            )
            errs = h.validate_svg_file(p, min_text_nodes=10)
            self.assertTrue(any("<text> nodes 0 < 10" in e for e in errs))


# ===========================================================================
# F5 Negative/Boundary Cases (5 tests)
# ===========================================================================


class TestTier2F5Boundary(unittest.TestCase):
    def test_reject_slide_missing_data_notes(self) -> None:
        """T2-F5-01: Reject slide deck HTML containing empty data-notes."""
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "02a_test"
            deck.mkdir()
            html_path = deck / "index.html"
            slides = "".join(
                f'<section class="slide" data-notes="{"" if i == 0 else "中文讲解"}"></section>'
                for i in range(8)
            )
            html_path.write_text(
                f'<style>body{{font-weight:400;}}</style>{slides}<div id="notesDrawer"></div><script>function toggleNotes(){{}}</script>',
                encoding="utf-8",
            )
            _, errs = h.validate_slide_html(html_path, min_slides=8, require_chinese_notes=True, check_local_images=False)
            self.assertTrue(any("empty data-notes" in e for e in errs))

    def test_reject_slide_missing_n_key_drawer(self) -> None:
        """T2-F5-02: Reject slide HTML lacking #notesDrawer or toggleNotes."""
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "02b_test"
            deck.mkdir()
            html_path = deck / "index.html"
            slides = "".join('<section class="slide" data-notes="中文笔记"></section>' for _ in range(8))
            html_path.write_text(f"<style>body{{font-weight:400;}}</style>{slides}", encoding="utf-8")
            _, errs = h.validate_slide_html(html_path, min_slides=8, require_chinese_notes=True, check_local_images=False)
            self.assertTrue(any("#notesDrawer" in e for e in errs))
            self.assertTrue(any("toggleNotes" in e for e in errs))

    def test_reject_slide_missing_logo_assets(self) -> None:
        """T2-F5-03: Detect broken ./figs/liu_logo.png reference in slide HTML."""
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "02c_test"
            deck.mkdir()
            html_path = deck / "index.html"
            slides = "".join('<section class="slide" data-notes="中文笔记"></section>' for _ in range(8))
            html_path.write_text(
                f'<style>body{{font-weight:400;}}</style><img src="./figs/liu_logo.png"/>{slides}'
                '<div id="notesDrawer"></div><script>function toggleNotes(){}</script>',
                encoding="utf-8",
            )
            _, errs = h.validate_slide_html(html_path, min_slides=8, check_local_images=True)
            self.assertTrue(any("liu_logo.png" in e for e in errs))

    def test_reject_empty_voiceover_markdown(self) -> None:
        """T2-F5-04: Reject short or non-Chinese voiceover script."""
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "02a_voiceover_script.md"
            md.write_text("## Slide 1\nEnglish only short stub.", encoding="utf-8")
            errs = h.validate_voiceover_script(md, min_chars=1500)
            self.assertTrue(any("< 1500" in e for e in errs))
            self.assertTrue(any("no Chinese" in e for e in errs))

    def test_reject_slide_count_mismatch_with_script(self) -> None:
        """T2-F5-05: Detect parity mismatch (12 HTML slides vs 2 ## Slide headings)."""
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "03a_voiceover_script.md"
            body = "## Slide 1\n" + ("这是中文逐字口播讲稿内容。" * 80) + "\n## Slide 2\n" + ("第二页讲解内容。" * 60)
            md.write_text(body, encoding="utf-8")
            errs = h.validate_voiceover_script(md, expected_slide_count=12, min_chars=500)
            self.assertTrue(any("count 2 != HTML slide count 12" in e for e in errs))


# ===========================================================================
# F6 Negative/Boundary Cases (5 tests)
# ===========================================================================


class TestTier2F6Boundary(unittest.TestCase):
    def test_reject_guide_with_external_cdn_url(self) -> None:
        """T2-F6-01: Reject guide HTML referencing external https://cdn.jsdelivr.net."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "04_bad_guide.html"
            p.write_text(
                '<!DOCTYPE html><html><head><script src="https://cdn.jsdelivr.net/npm/chart.js"></script></head>'
                '<body><svg></svg><input type="range"/><button>Go</button><script>const x = 1;</script></body></html>',
                encoding="utf-8",
            )
            errs = h.validate_guide_html(p, check_js=False)
            self.assertTrue(any("external CDN" in e for e in errs))

    def test_reject_guide_with_js_syntax_error(self) -> None:
        """T2-F6-02: node --check catches inline JS syntax error in guide."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "05_badjs_guide.html"
            p.write_text(
                '<!DOCTYPE html><html><body><svg></svg><input type="range"/><button>Go</button>'
                '<script>function broken( { return 1; </script></body></html>',
                encoding="utf-8",
            )
            errs = h.validate_guide_html(p, check_js=True)
            self.assertTrue(any("syntax error" in e for e in errs))

    def test_reject_guide_with_invalid_html_id_chars(self) -> None:
        """T2-F6-03: Reject HTML id containing spaces or slashes ('sec-SciPy / 分子特征')."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "01_badid_guide.html"
            p.write_text(
                '<!DOCTYPE html><html><body><section id="sec-SciPy / 分子特征"><svg></svg>'
                '<input type="range"/><button>Go</button></section></body></html>',
                encoding="utf-8",
            )
            errs = h.validate_guide_html(p, check_js=False, check_ids=True)
            self.assertTrue(any("invalid HTML id" in e for e in errs))

    def test_reject_guide_missing_interactive_controls(self) -> None:
        """T2-F6-04: Reject static HTML guide lacking interactive controls."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "06_static_guide.html"
            p.write_text("<!DOCTYPE html><html><body><p>Static prose only.</p></body></html>", encoding="utf-8")
            errs = h.validate_guide_html(p, min_controls=2, require_visual=True, check_js=False)
            self.assertTrue(any("<svg> or <canvas>" in e for e in errs))
            self.assertTrue(any("interactive controls 0 < 2" in e for e in errs))

    def test_reject_guide_runtime_js_pageerror(self) -> None:
        """T2-F6-05: Playwright captures uncaught runtime ReferenceError in guide."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad_runtime_guide.html"
            p.write_text(
                "<!DOCTYPE html><html><body><svg></svg><button>Click</button>"
                "<script>window.addEventListener('DOMContentLoaded', function(){ missingFnCall(); });</script>"
                "</body></html>",
                encoding="utf-8",
            )
            page_errors = []
            with h.LocalCourseServer(Path(tmp)) as srv, h.open_playwright_browser() as browser:
                page = browser.new_page()
                page.on("pageerror", lambda err: page_errors.append(str(err)))
                page.goto(f"{srv.base_url}/{p.name}", wait_until="load")
                page.close()
            self.assertTrue(page_errors, "Expected Playwright to capture runtime ReferenceError")
            self.assertTrue(any("missingFnCall" in e or "ReferenceError" in e for e in page_errors))


# ===========================================================================
# F7 Negative/Boundary Cases (5 tests)
# ===========================================================================


class TestTier2F7Boundary(unittest.TestCase):
    def test_reject_broken_relative_link_in_markdown(self) -> None:
        """T2-F7-01: Dead-link scanner catches nonexistent relative link in README.md."""
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "README.md"
            md.write_text("See [bad](./02 - Supervised Learning/02e_old.ipynb).\n", encoding="utf-8")
            errs = h.scan_markdown_links(md, repo_root=Path(tmp), course_dir=Path(tmp), stale_patterns=())
            self.assertTrue(any("broken relative link" in e for e in errs))

    def test_reject_broken_colab_github_path_in_readme(self) -> None:
        """T2-F7-02: Colab URL scanner catches nonexistent GitHub repo path."""
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "README.md"
            md.write_text(
                "[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
                "(https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/"
                "02%20-%20Supervised%20Learning/02b_classification_knn_and_svm.ipynb)\n",
                encoding="utf-8",
            )
            errs = h.scan_markdown_links(md, repo_root=Path(tmp), course_dir=Path(tmp), stale_patterns=())
            self.assertTrue(any("broken Colab GitHub path" in e for e in errs))

    def test_reject_quiz_progress_key_exceeding_200_chars(self) -> None:
        """T2-F7-03: Enforce exact 200-char boundary on quiz progress keys."""
        key_200 = "quiz/" + "a" * 190 + ".html"  # 5 + 190 + 5 = 200
        key_201 = "quiz/" + "a" * 191 + ".html"  # 201
        self.assertEqual(len(key_200), 200)
        self.assertEqual(len(key_201), 201)
        self.assertEqual(h.validate_quiz_key_limit(key_200), [])
        self.assertTrue(h.validate_quiz_key_limit(key_201))

    def test_reject_quiz_with_too_few_questions(self) -> None:
        """T2-F7-04: Reject section HTML containing only 1 quiz card (< 3 min)."""
        html_1q = (
            '<html><body><div data-quiz-key="quiz/01-basics/01a.html">'
            '<div class="quiz-question"><button class="quiz-option">A</button><button class="quiz-option">B</button></div>'
            '<div class="quiz-explanation">解析：正确。</div></div></body></html>'
        )
        errs = h.validate_quiz_contract(html_1q, expected_quiz_key="quiz/01-basics/01a.html")
        self.assertTrue(any("outside required [3, 5] range" in e for e in errs))

    def test_reject_dist_with_broken_internal_href(self) -> None:
        """T2-F7-05: dist/ internal link crawler catches 404 href="guides/missing_guide.html"."""
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp) / "dist"
            dist.mkdir()
            (dist / "index.html").write_text(
                '<!DOCTYPE html><html><body><a href="guides/missing_guide.html">Guide</a></body></html>',
                encoding="utf-8",
            )
            errs = h.validate_dist_internal_links(dist)
            self.assertTrue(any("missing_guide.html" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
