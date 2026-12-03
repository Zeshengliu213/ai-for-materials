"""Tier 3: Cross-Feature Pairwise Pipeline Integration Tests (8 tests: T3-01..T3-08)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path
from typing import Dict, Set

from bs4 import BeautifulSoup
from defusedxml import ElementTree as DefusedET

E2E_DIR = Path(__file__).resolve().parent
if str(E2E_DIR) not in sys.path:
    sys.path.insert(0, str(E2E_DIR))

import _helpers as h  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_search_index(dist_dir: Path) -> list:
    idx_file = dist_dir / "assets" / "search-index.js"
    if not idx_file.is_file():
        raise AssertionError(f"Missing {idx_file}")
    raw = idx_file.read_text(encoding="utf-8")
    m = re.match(r"^\s*window\.AI4M_SEARCH_INDEX\s*=\s*(\[.*\])\s*;?\s*$", raw, re.DOTALL)
    if not m:
        raise AssertionError("search-index.js does not match expected window.AI4M_SEARCH_INDEX = [...] format")
    return json.loads(m.group(1))


class TestTier3PairwisePipelines(unittest.TestCase):
    def test_notebooks_hanzi_to_woff2_font_subset(self) -> None:
        """T3-01: F1+F3+F4 -> F7: Chinese chars from 01-11 nbs/templates/guides covered by build_fonts & woff2."""
        self.assertTrue(h.BUILD_FONTS_PY.is_file(), f"Missing {h.BUILD_FONTS_PY}")
        spec = importlib.util.spec_from_file_location("ai4m_build_fonts_t3", str(h.BUILD_FONTS_PY))
        assert spec and spec.loader
        bf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bf)  # type: ignore[union-attr]

        gathered: Set[str] = set(bf.gather_charset())
        expected_cn: Set[str] = set()

        for mod in h.LECTURE_NOTEBOOKS:
            for p in h.lecture_paths_for_modules((mod,)):
                data, err = h.load_notebook(p)
                if err or data is None:
                    self.fail(err or f"Failed loading {p}")
                for cell in data["cells"]:
                    if cell.get("cell_type") == "markdown":
                        for ch in h._cell_source(cell):
                            if h.CN_RE.match(ch):
                                expected_cn.add(ch)

        for _, rel in h.GUIDE_PATHS:
            gp = h.COURSE_DIR / rel
            self.assertTrue(gp.is_file(), f"Missing guide for font pipeline: {rel}")
            soup = BeautifulSoup(gp.read_text(encoding="utf-8", errors="replace"), "lxml")
            for tag in soup.find_all(["title", "h1", "h2", "h3"]):
                for ch in tag.get_text():
                    if h.CN_RE.match(ch):
                        expected_cn.add(ch)

        missing_from_gather = sorted(ch for ch in expected_cn if ch not in gathered)
        self.assertEqual(
            missing_from_gather,
            [],
            f"gather_charset() missed {len(missing_from_gather)} Chinese chars: {''.join(missing_from_gather[:30])}",
        )

        _, missing_from_woff2 = h.validate_woff2_coverage(h.FONTS_WOFF2, expected_cn)
        self.assertEqual(
            missing_from_woff2,
            [],
            f"NotoSerifSC-subset.woff2 missing {len(missing_from_woff2)} Hanzi: {''.join(missing_from_woff2[:30])}",
        )

    def test_guides_collected_and_linked_in_website_dist(self) -> None:
        """T3-02: F6 -> F7: All 11 *_guide.html files published in dist/ with matching hashes & nav links."""
        self.assertTrue(h.DIST_DIR.is_dir(), f"Missing {h.DIST_DIR}")
        dist_files_by_name: Dict[str, Path] = {
            p.name: p for p in h.DIST_DIR.rglob("*.html") if p.is_file()
        }
        missing = []
        mismatched = []
        for _, rel in h.GUIDE_PATHS:
            src = h.COURSE_DIR / rel
            if not src.is_file():
                missing.append(rel)
                continue
            published = dist_files_by_name.get(src.name)
            if published is None:
                missing.append(f"dist/**/{src.name}")
            elif _sha256(src) != _sha256(published):
                mismatched.append(src.name)

        self.assertEqual(missing, [], f"Missing guide sources or dist outputs: {missing}")
        self.assertEqual(mismatched, [], f"Stale guide copies in dist/: {mismatched}")

        index_html = (h.DIST_DIR / "index.html").read_text(encoding="utf-8", errors="replace")
        soup = BeautifulSoup(index_html, "lxml")
        nav = soup.select_one("header .nav-links")
        self.assertIsNotNone(nav, "Missing topbar .nav-links in dist/index.html")
        nav_links = [(a.get_text(" ", strip=True), a.get("href", "")) for a in nav.find_all("a")] if nav else []
        self.assertTrue(
            h.has_interactive_guides_nav_link(nav),
            f"Topbar navigation missing interactive guides/sandbox link distinct from guide.html: {nav_links}",
        )

    def test_module11_and_cheatsheets_integrated_into_site(self) -> None:
        """T3-03: F4 -> F7: Module 11, thumbs/11.svg & 11 SVG cheat sheets wired into dist/, search-index, sitemap."""
        self.assertTrue(h.DIST_DIR.is_dir(), f"Missing {h.DIST_DIR}")
        thumb11 = h.WEBSITE_DIR / "templates" / "thumbs" / "11.svg"
        self.assertTrue(thumb11.is_file(), f"Missing {thumb11}")

        mod11_pages = list((h.DIST_DIR / "modules").glob("11-*.html"))
        self.assertTrue(mod11_pages, "Missing dist/modules/11-*.html")
        nb11_pages = list((h.DIST_DIR / "notebooks").glob("11-*/*.html"))
        self.assertGreaterEqual(len(nb11_pages), 4, f"Expected >=4 Module 11 pages in dist/, got {len(nb11_pages)}")

        # Cheat sheets present in dist/
        dist_svgs = {p.name for p in h.DIST_DIR.rglob("ch*_cheatsheet.svg")}
        expected_cs = {f"ch{i:02d}_cheatsheet.svg" for i in range(1, 12)}
        self.assertEqual(expected_cs - dist_svgs, set(), f"Missing cheat sheets in dist/: {sorted(expected_cs - dist_svgs)}")

        # Search index contains Module 11
        entries = _load_search_index(h.DIST_DIR)
        m11_entries = [e for e in entries if e.get("module") == "11"]
        self.assertGreaterEqual(len(m11_entries), 5, "search-index.js missing Module 11 entries")

        # Sitemap XML valid and includes Module 11
        sitemap = h.DIST_DIR / "sitemap.xml"
        self.assertTrue(sitemap.is_file(), "Missing dist/sitemap.xml")
        root = DefusedET.fromstring(sitemap.read_text(encoding="utf-8"))
        locs = [el.text or "" for el in root.iter() if el.tag.endswith("loc")]
        self.assertTrue(any("/modules/11-" in loc for loc in locs), "sitemap.xml missing Module 11 module URL")
        self.assertTrue(any("11a_wet_lab_bo_loop.html" in loc for loc in locs), "sitemap.xml missing 11a URL")

    def test_28_sublesson_slides_collected_into_dist_slides(self) -> None:
        """T3-04: F5 -> F7: All 28 sub-lesson slides collected into dist/slides/<slug>/ and linked in slides.html."""
        self.assertTrue(h.DIST_DIR.is_dir(), f"Missing {h.DIST_DIR}")
        slides_portal = h.DIST_DIR / "slides.html"
        self.assertTrue(slides_portal.is_file(), "Missing dist/slides.html")
        portal_text = slides_portal.read_text(encoding="utf-8", errors="replace")

        missing_dist = []
        missing_links = []
        for slug in h.SLIDE_SLUGS_28:
            dist_deck = h.DIST_DIR / "slides" / slug / "index.html"
            if not dist_deck.is_file():
                missing_dist.append(slug)
            if f"slides/{slug}/index.html" not in portal_text:
                missing_links.append(slug)

        self.assertEqual(missing_dist, [], f"Missing 28 sub-lesson decks in dist/slides/: {missing_dist}")
        self.assertEqual(missing_links, [], f"dist/slides.html missing links to sub-lessons: {missing_links}")

    def test_09_10_svgs_propagated_to_dist_files(self) -> None:
        """T3-05: F2 -> F7: 09/10 img/oe_*.svg copied to dist/files/<slug>/img/ & img tags resolve."""
        self.assertTrue(h.DIST_DIR.is_dir(), f"Missing {h.DIST_DIR}")
        for mod in ("09", "10"):
            mod_dir = h.COURSE_DIR / h.MODULE_DIRS[mod]
            slug = h.slugify(mod_dir.name)
            src_img = mod_dir / "img"
            self.assertTrue(src_img.is_dir(), f"Missing source SVG directory: {src_img}")
            src_svgs = sorted(src_img.glob("oe_*.svg"))
            self.assertGreaterEqual(len(src_svgs), 6, f"Expected >=6 oe_*.svg in {src_img}")

            dist_img = h.DIST_DIR / "files" / slug / "img"
            self.assertTrue(dist_img.is_dir(), f"Missing dist image directory: {dist_img}")
            for svg in src_svgs:
                self.assertTrue((dist_img / svg.name).is_file(), f"Missing {svg.name} in {dist_img}")

            # Verify rendered notebook HTML <img src> resolves cleanly
            nb_dir = h.DIST_DIR / "notebooks" / slug
            self.assertTrue(nb_dir.is_dir(), f"Missing {nb_dir}")
            oe_img_hits = 0
            for nb_html in sorted(nb_dir.glob("*.html")):
                soup = BeautifulSoup(nb_html.read_text(encoding="utf-8", errors="replace"), "lxml")
                for img in soup.find_all("img"):
                    src = (img.get("src") or "").strip()
                    if "oe_" in src and src.endswith(".svg"):
                        oe_img_hits += 1
                        resolved = (nb_html.parent / src).resolve()
                        self.assertTrue(resolved.is_file(), f"{nb_html.name}: broken SVG src {src!r}")
            self.assertGreaterEqual(oe_img_hits, 3, f"Module {mod} rendered notebooks lack oe_*.svg <img> tags")

    def test_ai4m_style_deployed_for_pyodide_in_dist(self) -> None:
        """T3-06: F2+F3 -> F7: ai4m_style.py & ai4m.mplstyle match dist/assets/py/ & app.js mounts py/."""
        for fname in ("ai4m_style.py", "ai4m.mplstyle"):
            src = h.COURSE_DIR / fname
            dst = h.DIST_DIR / "assets" / "py" / fname
            self.assertTrue(src.is_file(), f"Missing {src}")
            self.assertTrue(dst.is_file(), f"Missing {dst}")
            self.assertEqual(_sha256(src), _sha256(dst), f"{dst} does not match {src} byte-for-byte")

        app_js = (h.DIST_DIR / "assets" / "app.js").read_text(encoding="utf-8", errors="replace")
        self.assertIn('"py/"', app_js, "app.js missing Pyodide 'py/' mount base")
        self.assertIn("ai4m_style.py", app_js, "app.js missing ai4m_style.py mount target")

    def test_all_notebooks_indexed_in_search_and_progress_keys(self) -> None:
        """T3-07: F1+F3+F4 -> F7: Every 01-11 notebook appears in search-index.js & all_progress_keys."""
        entries = _load_search_index(h.DIST_DIR)
        indexed_hrefs = {e.get("href") for e in entries}

        index_html = (h.DIST_DIR / "index.html").read_text(encoding="utf-8", errors="replace")
        soup = BeautifulSoup(index_html, "lxml")
        progress_keys: Set[str] = set()
        for el in soup.select("[data-progress-keys]"):
            for k in str(el.get("data-progress-keys") or "").split(","):
                if k.strip():
                    progress_keys.add(k.strip())

        for mod, dir_name in h.MODULE_DIRS.items():
            mod_dir = h.COURSE_DIR / dir_name
            self.assertTrue(mod_dir.is_dir(), f"Missing module dir {mod_dir}")
            nbs = sorted(mod_dir.glob("*.ipynb"))
            self.assertGreater(len(nbs), 0, f"Module {mod} directory has 0 notebooks: {mod_dir}")
            slug = h.slugify(dir_name)
            for nb in nbs:
                href = f"notebooks/{slug}/{nb.stem}.html"
                self.assertIn(href, indexed_hrefs, f"Missing from search-index.js: {href}")
                self.assertIn(href, progress_keys, f"Missing from index.html data-progress-keys: {href}")

    def test_quiz_keys_and_notebook_keys_coexist_in_progress_contract(self) -> None:
        """T3-08: F4+F7: Every lecture page pairs notebooks/<slug>/<stem>.html with quiz/<slug>/<stem>.html (<=200 chars)."""
        nb_root = h.DIST_DIR / "notebooks"
        self.assertTrue(nb_root.is_dir(), f"Missing {nb_root}")
        lecture_pages = sorted(p for p in nb_root.glob("*/*.html") if "exercise" not in p.stem.lower())
        self.assertGreaterEqual(len(lecture_pages), 30)

        for page in lecture_pages:
            slug = page.parent.name
            nb_key = f"notebooks/{slug}/{page.stem}.html"
            quiz_key = f"quiz/{slug}/{page.stem}.html"
            self.assertLessEqual(len(nb_key), 200)
            self.assertLessEqual(len(quiz_key), 200)
            raw = page.read_text(encoding="utf-8", errors="replace")
            self.assertIn(nb_key, raw, f"{page.name} missing notebook progress key {nb_key!r}")
            info = h.extract_quiz_info(raw)
            self.assertIn(
                quiz_key,
                info["quiz_keys"],
                f"{page.name} missing matching quiz progress key {quiz_key!r}",
            )


if __name__ == "__main__":
    unittest.main()
