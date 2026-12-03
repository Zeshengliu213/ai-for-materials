"""Shared opaque-box validators, inventories, HTTP server, and Playwright utilities.

Pre-M1-M5 safety rule:
    Nothing in this module touches or resolves potentially missing M1-M5 files
    at import time. Every filesystem lookup occurs inside functions called by
    individual test methods so unittest discovery never crashes.
"""

from __future__ import annotations

import contextlib
import http.server
import io
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import tokenize
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from bs4 import BeautifulSoup
from defusedxml import DefusedXmlException
from defusedxml import ElementTree as DefusedET
from fontTools.ttLib import TTFont

# ---------------------------------------------------------------------------
# Repository paths (resolved purely via __file__)
# ---------------------------------------------------------------------------

E2E_DIR = Path(__file__).resolve().parent
COURSE_DIR = E2E_DIR.parents[1]
REPO_ROOT = COURSE_DIR.parent
WEBSITE_DIR = COURSE_DIR / "website"
DIST_DIR = WEBSITE_DIR / "dist"
SLIDES_DIR = COURSE_DIR / "slides"
CHEATSHEETS_DIR = COURSE_DIR / "cheatsheets"
TOOLS_DIR = COURSE_DIR / "tools"
FONTS_WOFF2 = WEBSITE_DIR / "assets" / "fonts" / "NotoSerifSC-subset.woff2"
BUILD_FONTS_PY = WEBSITE_DIR / "tools" / "build_fonts.py"
BUILD_SITE_PY = WEBSITE_DIR / "build.py"
CI_SMOKE_PY = TOOLS_DIR / "ci_smoke_test.py"
REQUIREMENTS_TXT = WEBSITE_DIR / "requirements.txt"
COURSE_README = COURSE_DIR / "README.md"
ROADMAP_MD = REPO_ROOT / "AI_for_Materials_学习路线图.md"

# ---------------------------------------------------------------------------
# Authoritative inventories (from PROJECT.md § Interface Contracts)
# ---------------------------------------------------------------------------

MODULE_DIRS: Dict[str, str] = {
    "01": "01 - Basics",
    "02": "02 - Supervised Learning",
    "03": "03 - Unsupervised Learning",
    "04": "04 - Bayesian Optimization",
    "05": "05 - Feature Engineering and Molecular Informatics",
    "06": "06 - Materials Informatics",
    "07": "07 - Neural Networks and CNNs",
    "08": "08 - Sequence Models and Transformers",
    "09": "09 - Generative Models",
    "10": "10 - Graph Neural Networks and MLIPs",
    "11": "11 - Capstone & Publication Workflow",
}

LECTURE_NOTEBOOKS: Dict[str, List[str]] = {
    "01": [
        "01a_ai_for_materials_intro",
        "01b_python_crash_course",
        "01c_numpy_and_pandas",
        "01d_plotting_and_scipy",
    ],
    "02": [
        "02a_regression_and_regularization",
        "02b_linear_classification",
        "02c_knn_and_svm",
        "02d_trees_and_ensembles",
        "02e_pipelines_validation_and_ad",
    ],
    "03": [
        "03a_dimensionality_reduction",
        "03b_clustering_and_semisupervised",
        "03c_pd_dimer_discovery",
    ],
    "04": [
        "04a_bayesian_inference_and_gpr",
        "04b_bayesian_optimization_and_sdl",
    ],
    "05": [
        "05a_molecular_representations_and_rdkit",
        "05b_feature_engineering_and_shap",
        "05c_3d_conformers_geometry_and_databases",
    ],
    "06": [
        "06a_crystal_structures_defects_and_databases",
        "06b_xrd_thermodynamics_and_electronic",
        "06c_materials_screening_and_process_ml",
    ],
    "07": [
        "07a_mlp_foundations_and_multitask",
        "07b_deep_training_dynamics_and_uncertainty",
        "07c_cnn_resnet_and_microstructure_segmentation",
    ],
    "08": [
        "08a_tokenization_embeddings_and_seq_probe",
        "08b_attention_and_transformers",
        "08c_scientific_llms_rag_and_agents",
    ],
    "09": [
        "09a_autoencoders_and_molecular_vae",
        "09b_inverse_design_and_reward_hacking",
        "09c_diffusion_flow_and_crystal_generation",
    ],
    "10": [
        "10a_graph_neural_networks",
        "10b_chemprop",
        "10c_crystal_gnn_and_mlips",
    ],
    "11": [
        "11a_wet_lab_bo_loop",
        "11b_mlip_finetune_and_md",
        "11c_inverse_molecule_discovery",
        "11d_reviewer_pitfalls_and_checklist",
    ],
}

SLIDE_SLUGS_28: List[str] = [
    slug
    for mod in ("02", "03", "04", "05", "06", "07", "08", "09", "10")
    for slug in LECTURE_NOTEBOOKS[mod]
]

GUIDE_PATHS: List[Tuple[str, str]] = [
    ("01", "01 - Basics/01_basics_guide.html"),
    ("02a", "02 - Supervised Learning/02a_regression_guide.html"),
    ("02b", "02 - Supervised Learning/02b_supervised_lab_guide.html"),
    ("03", "03 - Unsupervised Learning/03_unsupervised_guide.html"),
    ("04", "04 - Bayesian Optimization/04_bo_guide.html"),
    ("05", "05 - Feature Engineering and Molecular Informatics/05_molecular_guide.html"),
    ("06", "06 - Materials Informatics/06_materials_guide.html"),
    ("07", "07 - Neural Networks and CNNs/07_nn_guide.html"),
    ("08", "08 - Sequence Models and Transformers/08_transformer_guide.html"),
    ("09", "09 - Generative Models/09_generative_guide.html"),
    ("10", "10 - Graph Neural Networks and MLIPs/10_gnn_mlip_guide.html"),
]

STALE_DOC_PATTERNS: List[str] = [
    "02b_classification_knn_and_svm",
    "02e_exercises.ipynb",
    "01d_rdkit_basics.ipynb",
    "05b_conformers_and_pubchem.ipynb",
    "05a_feature_selection_and_shap.ipynb",
    "08d_llms_and_agents_for_materials.ipynb",
]

CN_RE = re.compile(r"[\u4e00-\u9fff]")
VALID_HTML_ID_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
SVG_VIEWBOX_RE = re.compile(
    r"^0\s+0\s+(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)$"
)


def is_fast_mode() -> bool:
    return os.environ.get("AI4M_E2E_FAST", "").strip() in ("1", "true", "yes")


def slugify(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", name.strip().lower()).strip("-")


def notebook_path(module_num: str, stem: str) -> Path:
    return COURSE_DIR / MODULE_DIRS[module_num] / f"{stem}.ipynb"


def lecture_paths_for_modules(module_nums: Sequence[str]) -> List[Path]:
    return [
        notebook_path(num, stem)
        for num in module_nums
        for stem in LECTURE_NOTEBOOKS[num]
    ]


def find_node_binary() -> Optional[str]:
    node = shutil.which("node")
    if node:
        return node
    win_default = Path(r"C:\Program Files\nodejs\node.exe")
    if win_default.exists():
        return str(win_default)
    return None


def contains_chinese(text: str) -> bool:
    return bool(CN_RE.search(text or ""))


# ---------------------------------------------------------------------------
# Notebook validators
# ---------------------------------------------------------------------------


def load_notebook(path: Path) -> Tuple[Optional[dict], Optional[str]]:
    """Safely parse a .ipynb file into nbformat v4 dict, returning (data, error)."""
    if not path.exists():
        return None, f"Notebook missing: {path}"
    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"Failed to parse JSON in {path.name}: {exc}"
    if not isinstance(data, dict):
        return None, f"Notebook root is not a JSON object: {path.name}"
    if data.get("nbformat") != 4:
        return None, f"Expected nbformat == 4 in {path.name}, got {data.get('nbformat')!r}"
    cells = data.get("cells")
    if not isinstance(cells, list) or len(cells) == 0:
        return None, f"Notebook has missing/empty cells list: {path.name}"
    return data, None


def _cell_source(cell: dict) -> str:
    src = cell.get("source", "")
    if isinstance(src, list):
        return "".join(src)
    return str(src)


def _is_setup_code_cell(src: str) -> bool:
    lowered = src.lower()
    return (
        "# colab-setup" in lowered
        or "# ai4m-style" in lowered
        or ("import ai4m_style" in lowered and len(src.splitlines()) <= 10)
    )


def validate_notebook_structure(
    path: Path,
    min_total: int = 18,
    min_code: int = 8,
    min_md: int = 8,
    max_code_lines: int = 120,
) -> List[str]:
    data, err = load_notebook(path)
    if err:
        return [err]
    assert data is not None
    cells = data["cells"]
    code_cells = [c for c in cells if c.get("cell_type") == "code"]
    md_cells = [c for c in cells if c.get("cell_type") == "markdown"]

    errors: List[str] = []
    if len(cells) < min_total:
        errors.append(f"{path.name}: total cells {len(cells)} < {min_total}")
    if len(code_cells) < min_code:
        errors.append(f"{path.name}: code cells {len(code_cells)} < {min_code}")
    if len(md_cells) < min_md:
        errors.append(f"{path.name}: markdown cells {len(md_cells)} < {min_md}")

    for idx, cell in enumerate(code_cells):
        lines = len(_cell_source(cell).splitlines())
        if lines > max_code_lines:
            errors.append(
                f"{path.name}: code cell #{idx} has {lines} lines > max {max_code_lines}"
            )
    return errors


def validate_pedagogical_markers(
    data: dict,
    name: str = "notebook",
    min_explain: int = 3,
    min_guess: int = 1,
    min_run: int = 1,
    min_edit: int = 1,
) -> List[str]:
    full_text = "\n".join(_cell_source(c) for c in data.get("cells", []))
    counts = {
        "📘": full_text.count("📘"),
        "🤔": full_text.count("🤔"),
        "▶️": full_text.count("▶"),  # covers both ▶️ and ▶
        "✏️": full_text.count("✏"),  # covers both ✏️ and ✏
    }
    mins = {
        "📘": min_explain,
        "🤔": min_guess,
        "▶️": min_run,
        "✏️": min_edit,
    }
    errors: List[str] = []
    for marker, req in mins.items():
        if counts[marker] < req:
            errors.append(f"{name}: marker '{marker}' count {counts[marker]} < {req}")
    return errors


def validate_colab_and_shape(
    data: dict,
    name: str = "notebook",
    require_colab: bool = True,
    require_shape: bool = True,
) -> List[str]:
    code_text = "\n".join(
        _cell_source(c) for c in data.get("cells", []) if c.get("cell_type") == "code"
    )
    errors: List[str] = []
    if require_colab and "# colab-setup" not in code_text:
        errors.append(f"{name}: missing '# colab-setup' marker in code cells")
    if require_shape and ".shape" not in code_text:
        errors.append(f"{name}: missing matrix '.shape' inspection in code cells")
    return errors


def _tokenize_code_cell(src: str) -> Tuple[List[Tuple[int, str]], List[str], bool]:
    """Tokenize a Python code cell into (NAME/OP tokens, COMMENT strings, tokenize_ok)."""
    sig_tokens: List[Tuple[int, str]] = []
    comments: List[str] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type in (tokenize.NAME, tokenize.OP):
                sig_tokens.append((tok.type, tok.string))
            elif tok.type == tokenize.COMMENT:
                comments.append(tok.string)
        return sig_tokens, comments, True
    except (tokenize.TokenError, IndentationError):
        return sig_tokens, comments, False


def _has_ai4m_use_tokens(sig_tokens: Sequence[Tuple[int, str]]) -> bool:
    targets = (
        ((tokenize.NAME, "ai4m"), (tokenize.OP, "."), (tokenize.NAME, "use"), (tokenize.OP, "(")),
        ((tokenize.NAME, "ai4m_style"), (tokenize.OP, "."), (tokenize.NAME, "use"), (tokenize.OP, "(")),
    )
    for i in range(len(sig_tokens) - 3):
        window = tuple(sig_tokens[i : i + 4])
        if window in targets:
            return True
    return False


def validate_ai4m_style(
    data: dict,
    name: str = "notebook",
    require_if_plotting: bool = False,
) -> List[str]:
    cells = data.get("cells", [])
    md_text = "\n".join(
        _cell_source(c) for c in cells if c.get("cell_type") == "markdown"
    )

    uses_plot = False
    has_import = False
    has_use = False
    has_marker = "<!-- ai4m-style -->" in md_text.lower()

    for cell in cells:
        if cell.get("cell_type") != "code":
            continue
        src = _cell_source(cell)
        sig_tokens, comments, tok_ok = _tokenize_code_cell(src)
        if tok_ok:
            names = {s for t, s in sig_tokens if t == tokenize.NAME}
            if "matplotlib" in names or "seaborn" in names:
                uses_plot = True
            if "ai4m_style" in names:
                has_import = True
            if _has_ai4m_use_tokens(sig_tokens):
                has_use = True
            if any(re.search(r"#\s*ai4m-style(?:\b|$|[：:])", c, re.IGNORECASE) for c in comments):
                has_marker = True
        else:
            # Safe fallback when IPython magic/partial syntax prevents full tokenization
            non_comment_lines = "\n".join(
                ln.split("#", 1)[0] for ln in src.splitlines()
            )
            if "matplotlib" in non_comment_lines or "seaborn" in non_comment_lines:
                uses_plot = True
            if re.search(r"\bai4m_style\b", non_comment_lines):
                has_import = True
            if "ai4m.use(" in non_comment_lines or "ai4m_style.use(" in non_comment_lines:
                has_use = True
            if re.search(r"^\s*#\s*ai4m-style(?:\b|$|[：:])", src, re.MULTILINE | re.IGNORECASE):
                has_marker = True

    if require_if_plotting and not uses_plot:
        return []

    if not (has_import and (has_use or has_marker)):
        return [f"{name}: ai4m_style not adopted (expected import ai4m_style + ai4m.use())"]
    return []


def validate_notebook_outputs(
    data: dict,
    name: str = "notebook",
    min_nonempty_ratio: float = 0.70,
    min_images: int = 1,
    require_exec_count: bool = False,
) -> List[str]:
    code_cells = [c for c in data.get("cells", []) if c.get("cell_type") == "code"]
    errors: List[str] = []
    non_setup_total = 0
    non_setup_nonempty = 0
    image_count = 0

    for idx, cell in enumerate(code_cells):
        src = _cell_source(cell).strip()
        if not src:
            continue
        tags = cell.get("metadata", {}).get("tags", []) or []
        allows_error = "raises-exception" in tags
        outputs = cell.get("outputs", [])
        for out in outputs:
            if out.get("output_type") == "error" and not allows_error:
                ename = out.get("ename", "Error")
                evalue = out.get("evalue", "")
                errors.append(f"{name}: code cell #{idx} has error {ename}: {evalue}")
            data_bundle = out.get("data", {})
            if isinstance(data_bundle, dict) and (
                "image/png" in data_bundle or "image/svg+xml" in data_bundle
            ):
                image_count += 1

        if not _is_setup_code_cell(src):
            non_setup_total += 1
            if outputs:
                non_setup_nonempty += 1
            if require_exec_count and cell.get("execution_count") is None:
                errors.append(f"{name}: code cell #{idx} missing execution_count")

    if non_setup_total == 0:
        errors.append(f"{name}: zero non-setup code cells")
    else:
        ratio = non_setup_nonempty / non_setup_total
        if ratio < min_nonempty_ratio:
            errors.append(
                f"{name}: non-empty output coverage {non_setup_nonempty}/{non_setup_total} "
                f"({ratio:.1%}) < {min_nonempty_ratio:.0%}"
            )

    if image_count < min_images:
        errors.append(f"{name}: image output count {image_count} < {min_images}")

    return errors


def validate_no_placeholders(data: dict, name: str = "notebook") -> List[str]:
    errors: List[str] = []
    always_forbidden = [
        re.compile(r"raise\s+NotImplementedError"),
        re.compile(r"pass\s*#\s*placeholder", re.IGNORECASE),
    ]
    todo_pat = re.compile(r"#\s*TODO\b", re.IGNORECASE)
    practice_comment_re = re.compile(r"^\s*#.*(?:🏋|练习)", re.MULTILINE)
    for idx, cell in enumerate(data.get("cells", [])):
        if cell.get("cell_type") != "code":
            continue
        src = _cell_source(cell)
        for pat in always_forbidden:
            if pat.search(src):
                errors.append(f"{name}: code cell #{idx} contains stub/placeholder ({pat.pattern})")
        _, comments, tok_ok = _tokenize_code_cell(src)
        if tok_ok:
            has_todo = any(todo_pat.search(c) for c in comments)
            has_practice = any(("🏋" in c or "练习" in c) for c in comments)
        else:
            has_todo = bool(todo_pat.search(src))
            has_practice = bool(practice_comment_re.search(src))
        if has_todo and not has_practice:
            errors.append(f"{name}: code cell #{idx} contains stub/placeholder ({todo_pat.pattern})")
    return errors


def validate_counterexamples(data: dict, name: str = "notebook") -> List[str]:
    all_text = "\n".join(_cell_source(c) for c in data.get("cells", []))
    keywords = ("反例", "对比", "陷阱", "泄漏", "外推", "踩坑", "误区")
    if not any(kw in all_text for kw in keywords):
        return [f"{name}: missing counterexample/pitfall diagnostic narrative ({'/'.join(keywords)})"]
    return []


def extract_notebook_svg_refs(data: dict) -> List[str]:
    refs: List[str] = []
    md_img_re = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
    html_img_re = re.compile(r'<img[^>]+src=["\']([^"\']+)["\']', re.IGNORECASE)
    for cell in data.get("cells", []):
        if cell.get("cell_type") != "markdown":
            continue
        src = _cell_source(cell)
        for m in md_img_re.finditer(src):
            refs.append(m.group(1).strip())
        for m in html_img_re.finditer(src):
            refs.append(m.group(1).strip())
    return refs


def execute_notebook_isolated(
    nb_path: Path,
    tmp_dir: Path,
    course_dir: Path = COURSE_DIR,
    timeout: int = 120,
) -> Tuple[Optional[Any], List[str]]:
    """Copy notebook & sibling data/img to tmp_dir and execute via ExecutePreprocessor."""
    import nbformat
    from nbconvert.preprocessors import CellExecutionError, ExecutePreprocessor

    mod_tmp = tmp_dir / nb_path.parent.name
    mod_tmp.mkdir(parents=True, exist_ok=True)
    target_nb = mod_tmp / nb_path.name
    shutil.copy2(nb_path, target_nb)

    for sub in ("data", "img"):
        src_sub = nb_path.parent / sub
        dst_sub = mod_tmp / sub
        if src_sub.exists() and not dst_sub.exists():
            shutil.copytree(src_sub, dst_sub)

    with target_nb.open("r", encoding="utf-8") as fh:
        nb = nbformat.read(fh, as_version=4)

    prev_pp = os.environ.get("PYTHONPATH")
    os.environ["PYTHONPATH"] = (
        f"{course_dir}{os.pathsep}{prev_pp}" if prev_pp else str(course_dir)
    )
    errors: List[str] = []
    try:
        ep = ExecutePreprocessor(timeout=timeout, kernel_name="python3")
        ep.preprocess(nb, {"metadata": {"path": str(mod_tmp)}})
    except (CellExecutionError, Exception) as exc:
        errors.append(f"{nb_path.name} execution failed: {exc}")
        return nb, errors
    finally:
        if prev_pp is None:
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = prev_pp

    for idx, cell in enumerate(nb.cells):
        if cell.get("cell_type") != "code":
            continue
        tags = cell.get("metadata", {}).get("tags", []) or []
        if "raises-exception" in tags:
            continue
        for out in cell.get("outputs", []):
            if out.get("output_type") == "error":
                errors.append(
                    f"{nb_path.name} cell #{idx} error {out.get('ename')}: {out.get('evalue')}"
                )
    return nb, errors


# ---------------------------------------------------------------------------
# SVG validators
# ---------------------------------------------------------------------------


def validate_svg_file(
    path: Path,
    expected_width: Optional[int] = None,
    require_bg: Optional[str] = None,
    require_palette: bool = False,
    forbid_bold: bool = False,
    min_text_nodes: int = 0,
) -> List[str]:
    if not path.exists():
        return [f"Missing SVG file: {path}"]
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"Failed reading SVG {path.name}: {exc}"]
    if not raw.strip():
        return [f"Empty SVG file: {path.name}"]

    try:
        root = DefusedET.fromstring(raw)
    except (DefusedXmlException, DefusedET.ParseError, Exception) as exc:
        return [f"Invalid/unsafe SVG XML in {path.name}: {exc}"]

    if not root.tag.endswith("svg"):
        return [f"Root tag in {path.name} is {root.tag!r}, expected <svg>"]

    errors: List[str] = []
    vb = (root.attrib.get("viewBox") or "").strip()
    m = SVG_VIEWBOX_RE.match(vb)
    if not m:
        errors.append(f"{path.name}: missing or invalid viewBox {vb!r}")
    elif expected_width is not None and float(m.group(1)) != float(expected_width):
        errors.append(
            f"{path.name}: viewBox width {m.group(1)} != expected {expected_width}"
        )

    lowered = raw.lower()
    if require_bg and require_bg.lower() not in lowered:
        errors.append(f"{path.name}: missing required background color {require_bg}")

    if require_palette:
        palette = ("#1f4e79", "#b84a39", "#16324f", "#8c2d19")
        if not any(c in lowered for c in palette):
            errors.append(f"{path.name}: missing course palette accent colors")

    if forbid_bold:
        if re.search(r"font-weight\s*[:=]\s*['\"]?\s*(?:bold|[6-9]00)\b", lowered):
            errors.append(f"{path.name}: forbidden bold font-weight found")

    if min_text_nodes > 0:
        text_nodes = [
            el for el in root.iter()
            if el.tag.endswith("text") and "".join(el.itertext()).strip()
        ]
        if len(text_nodes) < min_text_nodes:
            errors.append(
                f"{path.name}: non-empty <text> nodes {len(text_nodes)} < {min_text_nodes}"
            )

    return errors


# ---------------------------------------------------------------------------
# Slide & voiceover validators
# ---------------------------------------------------------------------------


def validate_slide_deck_files(deck_dir: Path, prefix: str, check_logos: bool = True) -> List[str]:
    if not deck_dir.is_dir():
        return [f"Missing slide directory: {deck_dir}"]
    required = [
        deck_dir / f"build_{prefix}_slides.py",
        deck_dir / "index.html",
        deck_dir / f"{prefix}_voiceover_script.md",
    ]
    if check_logos:
        required.extend([
            deck_dir / "figs" / "liu_logo.png",
            deck_dir / "figs" / "loe_logo.png",
        ])
    errors: List[str] = []
    for req in required:
        if not req.exists() or req.stat().st_size == 0:
            errors.append(f"{deck_dir.name}: missing or empty {req.relative_to(deck_dir)}")
    return errors


def validate_slide_html(
    html_path: Path,
    min_slides: int = 8,
    require_chinese_notes: bool = True,
    check_local_images: bool = True,
) -> Tuple[int, List[str]]:
    if not html_path.exists():
        return 0, [f"Missing slide HTML: {html_path}"]
    raw = html_path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(raw, "lxml")
    slides = soup.select("section.slide")
    errors: List[str] = []

    if len(slides) < min_slides:
        errors.append(f"{html_path.parent.name}: slide count {len(slides)} < {min_slides}")

    if require_chinese_notes:
        for idx, slide in enumerate(slides, 1):
            notes = (slide.get("data-notes") or "").strip()
            if not notes:
                errors.append(f"{html_path.parent.name}: slide #{idx} has empty data-notes")
            elif not contains_chinese(notes):
                errors.append(f"{html_path.parent.name}: slide #{idx} data-notes lacks Chinese")

    if soup.find(id="notesDrawer") is None:
        errors.append(f"{html_path.parent.name}: missing #notesDrawer element")
    if "toggleNotes" not in raw:
        errors.append(f"{html_path.parent.name}: missing toggleNotes() handler")
    if not re.search(r"font-weight\s*:\s*400", raw):
        errors.append(f"{html_path.parent.name}: missing font-weight: 400 typography rule")

    if check_local_images:
        for img in soup.find_all("img"):
            src = (img.get("src") or "").strip()
            if not src or src.startswith(("http://", "https://", "data:")):
                continue
            target = (html_path.parent / src).resolve()
            if not target.exists():
                errors.append(f"{html_path.parent.name}: missing slide image asset {src}")

    return len(slides), errors


def validate_voiceover_script(
    md_path: Path,
    expected_slide_count: Optional[int] = None,
    min_chars: int = 1500,
) -> List[str]:
    if not md_path.exists():
        return [f"Missing voiceover script: {md_path}"]
    raw = md_path.read_text(encoding="utf-8", errors="replace")
    errors: List[str] = []
    if len(raw.strip()) < min_chars:
        errors.append(f"{md_path.name}: length {len(raw.strip())} < {min_chars} chars")
    if not contains_chinese(raw):
        errors.append(f"{md_path.name}: contains no Chinese narration")

    headings = re.findall(r"^##\s+Slide\b", raw, flags=re.MULTILINE | re.IGNORECASE)
    if not headings:
        errors.append(f"{md_path.name}: missing '## Slide ...' section headings")
    elif expected_slide_count is not None and len(headings) != expected_slide_count:
        errors.append(
            f"{md_path.name}: '## Slide' count {len(headings)} != HTML slide count {expected_slide_count}"
        )
    return errors


# ---------------------------------------------------------------------------
# Interactive HTML Guide validators
# ---------------------------------------------------------------------------


def check_inline_js_syntax(scripts: Sequence[str], label: str = "guide") -> List[str]:
    node = find_node_binary()
    if not node:
        return [f"{label}: Node.js binary not found for JS syntax check"]
    errors: List[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        for idx, code in enumerate(scripts):
            if not code.strip():
                continue
            js_file = Path(tmp) / f"inline_{idx}.js"
            js_file.write_text(code, encoding="utf-8")
            proc = subprocess.run(
                [node, "--check", str(js_file)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if proc.returncode != 0:
                msg = (proc.stderr or proc.stdout).strip().splitlines()[:3]
                errors.append(f"{label} inline <script #{idx}> syntax error: {' | '.join(msg)}")
    return errors


def find_external_cdn_urls(html_text: str) -> List[str]:
    """Detect external http(s) resource dependencies in HTML/CSS/JS."""
    soup = BeautifulSoup(html_text, "lxml")
    hits: List[str] = []
    for tag, attr in (("script", "src"), ("link", "href"), ("img", "src"), ("iframe", "src")):
        for el in soup.find_all(tag):
            val = (el.get(attr) or "").strip()
            if val.lower().startswith(("http://", "https://")):
                hits.append(f"<{tag} {attr}={val!r}>")
    for style in soup.find_all("style"):
        css = style.string or style.get_text()
        for m in re.finditer(r"@import\s+[^;]*https?://[^\s;'\")]+", css, re.IGNORECASE):
            hits.append(m.group(0))
        for m in re.finditer(r"url\(\s*['\"]?(https?://[^'\")\s]+)", css, re.IGNORECASE):
            hits.append(f"css url({m.group(1)})")
    return hits


def validate_guide_html(
    html_path: Path,
    min_controls: int = 2,
    require_visual: bool = True,
    check_js: bool = True,
    check_ids: bool = True,
) -> List[str]:
    if not html_path.exists():
        return [f"Missing interactive guide: {html_path}"]
    raw = html_path.read_text(encoding="utf-8", errors="replace")
    errors: List[str] = []
    if "<!doctype html>" not in raw.lower():
        errors.append(f"{html_path.name}: missing <!DOCTYPE html>")

    cdn_hits = find_external_cdn_urls(raw)
    if cdn_hits:
        errors.append(f"{html_path.name}: external CDN URLs forbidden: {cdn_hits[:5]}")

    soup = BeautifulSoup(raw, "lxml")
    if require_visual:
        visuals = soup.find_all(["svg", "canvas"])
        if not visuals:
            errors.append(f"{html_path.name}: expected >= 1 <svg> or <canvas> visualization")

    controls = soup.select(
        'input[type="range"], input[type="number"], input[type="search"], '
        'input[type="checkbox"], input[type="radio"], button, select'
    )
    if len(controls) < min_controls:
        errors.append(f"{html_path.name}: interactive controls {len(controls)} < {min_controls}")

    if check_ids:
        all_ids: Set[str] = set()
        for el in soup.find_all(id=True):
            el_id = str(el["id"])
            all_ids.add(el_id)
            if not VALID_HTML_ID_RE.match(el_id):
                errors.append(f"{html_path.name}: invalid HTML id {el_id!r}")
        for a in soup.find_all("a", href=True):
            href = str(a["href"]).strip()
            if href.startswith("#") and len(href) > 1:
                target_id = urllib.parse.unquote(href[1:])
                if target_id not in all_ids:
                    errors.append(f"{html_path.name}: broken internal anchor {href!r}")

    if check_js:
        inline_scripts = [
            s.string or s.get_text() for s in soup.find_all("script") if not s.get("src")
        ]
        errors.extend(check_inline_js_syntax(inline_scripts, label=html_path.name))

    return errors


# ---------------------------------------------------------------------------
# Markdown dead-link & Colab URL scanner
# ---------------------------------------------------------------------------


def scan_markdown_links(
    md_path: Path,
    repo_root: Path = REPO_ROOT,
    course_dir: Path = COURSE_DIR,
    stale_patterns: Sequence[str] = STALE_DOC_PATTERNS,
) -> List[str]:
    if not md_path.exists():
        return [f"Missing markdown doc: {md_path}"]
    raw = md_path.read_text(encoding="utf-8", errors="replace")
    errors: List[str] = []

    for pat in stale_patterns:
        if pat in raw:
            errors.append(f"{md_path.name}: contains stale filename reference {pat!r}")

    # Strip fenced code blocks before scanning links
    stripped = re.sub(r"```.*?```", "", raw, flags=re.DOTALL)

    # Scan all Colab GitHub URLs directly (handles nested [![Open In Colab](img)](colab_url) badges)
    seen_colab: Set[str] = set()
    for m in re.finditer(
        r"https://colab\.research\.google\.com/github/[^/]+/[^/]+/blob/[^/]+/([^\s)\]>\"']+)",
        stripped,
    ):
        rel_repo = urllib.parse.unquote(m.group(1).split("#")[0].split("?")[0])
        if rel_repo in seen_colab:
            continue
        seen_colab.add(rel_repo)
        cand_course = (course_dir / rel_repo).resolve()
        cand_repo = (repo_root / rel_repo).resolve()
        if not cand_course.exists() and not cand_repo.exists():
            errors.append(f"{md_path.name}: broken Colab GitHub path {rel_repo!r}")

    # Replace nested image tags ![alt](src) before scanning [text](target) links
    # First check relative image paths, then replace image tags with placeholder text
    for m in re.finditer(r"!\[[^\]]*\]\(([^)]+?)(?:\s+\"[^\"]*\")?\)", stripped):
        target = m.group(1).strip().strip("<>").strip()
        if not target or target.startswith(("#", "mailto:", "http://", "https://", "data:")):
            continue
        rel_part = urllib.parse.unquote(target.split("#")[0].split("?")[0])
        if rel_part and not (md_path.parent / rel_part).resolve().exists():
            errors.append(f"{md_path.name}: broken relative image link {target!r}")

    link_scan_text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "BADGE", stripped)
    for m in re.finditer(r"\[[^\]]*\]\(([^)]+?)(?:\s+\"[^\"]*\")?\)", link_scan_text):
        target = m.group(1).strip().strip("<>").strip()
        if not target or target.startswith(("#", "mailto:", "http://", "https://")):
            continue
        rel_part = urllib.parse.unquote(target.split("#")[0].split("?")[0])
        if not rel_part:
            continue
        resolved = (md_path.parent / rel_part).resolve()
        if not resolved.exists():
            errors.append(f"{md_path.name}: broken relative link {target!r}")

    return errors


# ---------------------------------------------------------------------------
# Website dist, quiz, and font validators
# ---------------------------------------------------------------------------


def validate_dist_internal_links(dist_dir: Path) -> List[str]:
    if not dist_dir.is_dir():
        return [f"Missing dist directory: {dist_dir}"]
    errors: List[str] = []
    for html_file in sorted(dist_dir.rglob("*.html")):
        if "files" in html_file.relative_to(dist_dir).parts:
            continue
        raw = html_file.read_text(encoding="utf-8", errors="replace")
        soup = BeautifulSoup(raw, "lxml")
        for tag, attr in (("a", "href"), ("link", "href"), ("script", "src"), ("img", "src")):
            for el in soup.find_all(tag):
                val = (el.get(attr) or "").strip()
                if (
                    not val
                    or val.startswith(("#", "http://", "https://", "mailto:", "javascript:", "data:"))
                ):
                    continue
                rel_part = urllib.parse.unquote(val.split("#")[0].split("?")[0])
                if not rel_part:
                    continue
                target = (html_file.parent / rel_part).resolve()
                if not target.exists():
                    rel_src = html_file.relative_to(dist_dir)
                    errors.append(f"{rel_src}: broken {tag}[{attr}] -> {val!r}")
                    if len(errors) >= 30:
                        return errors
    return errors


def extract_quiz_info(html_text: str) -> Dict[str, Any]:
    """Opaque-box extraction of R6 interactive quiz metadata & DOM structure."""
    soup = BeautifulSoup(html_text, "lxml")

    quiz_keys: List[str] = []
    for attr in ("data-quiz-key", "data-progress-key"):
        for el in soup.find_all(attrs={attr: True}):
            val = str(el.get(attr) or "").strip()
            if val.startswith("quiz/"):
                quiz_keys.append(val)
    for m in re.finditer(r"""["'](quiz/[A-Za-z0-9_./-]+\.html)["']""", html_text):
        if m.group(1) not in quiz_keys:
            quiz_keys.append(m.group(1))

    # Count quiz questions via semantic attributes/classes or embedded JSON
    question_els = soup.select(
        "[data-quiz-question], .quiz-question, .quiz-card, .quiz-item, fieldset[data-q], [data-question-index]"
    )
    question_count = len(question_els)
    if question_count == 0:
        for script in soup.find_all("script"):
            txt = script.string or script.get_text()
            if "quiz" in txt.lower() and ("question" in txt.lower() or "options" in txt.lower()):
                try:
                    if script.get("type") == "application/json":
                        parsed = json.loads(txt)
                        if isinstance(parsed, list):
                            question_count = len(parsed)
                        elif isinstance(parsed, dict) and isinstance(parsed.get("questions"), list):
                            question_count = len(parsed["questions"])
                except ValueError:
                    pass

    # Check clickable options and explanation presence
    option_els = soup.select(
        "[data-quiz-option], .quiz-option, .quiz-opt, .quiz-choice, "
        "[data-quiz-question] button, .quiz-question button, .quiz-card button, "
        ".quiz-item button, [data-quiz-question] input[type='radio'], "
        ".quiz-question input[type='radio'], .quiz-card input[type='radio']"
    )
    has_explanation = bool(
        soup.select("[data-quiz-explanation], .quiz-explanation, .quiz-feedback, .quiz-rationale")
        or ("explanation" in html_text.lower() and ("解析" in html_text or "辨析" in html_text))
        or ("解析" in html_text and "quiz" in html_text.lower())
    )

    return {
        "quiz_keys": quiz_keys,
        "question_count": question_count,
        "option_count": len(option_els),
        "has_explanation": has_explanation,
    }


def validate_quiz_contract(
    html_text: str,
    expected_quiz_key: Optional[str] = None,
    label: str = "page",
) -> List[str]:
    info = extract_quiz_info(html_text)
    errors: List[str] = []

    keys = info["quiz_keys"]
    if not keys:
        errors.append(f"{label}: missing 'quiz/<slug>/<stem>.html' progress key")
    else:
        for k in keys:
            if len(k) > 200:
                errors.append(f"{label}: quiz key exceeds 200 chars ({len(k)}): {k!r}")
        if expected_quiz_key and expected_quiz_key not in keys:
            errors.append(f"{label}: expected quiz key {expected_quiz_key!r}, found {keys}")

    q_cnt = info["question_count"]
    if not (3 <= q_cnt <= 5):
        errors.append(f"{label}: quiz question count {q_cnt} outside required [3, 5] range")

    if info["option_count"] < q_cnt * 2:
        errors.append(f"{label}: insufficient interactive quiz option elements ({info['option_count']})")

    if not info["has_explanation"]:
        errors.append(f"{label}: missing quiz explanation/feedback markup or data")

    return errors


def validate_quiz_key_limit(key: str) -> List[str]:
    """Mirror functions/api/progress.js key validation contract."""
    if not isinstance(key, str) or not key.strip():
        return ["Quiz/progress key must be a non-empty string"]
    if len(key.strip()) > 200:
        return [f"Quiz/progress key length {len(key.strip())} exceeds 200-char API limit"]
    return []


def validate_woff2_coverage(woff2_path: Path, required_chars: Iterable[str]) -> Tuple[int, List[str]]:
    if not woff2_path.exists():
        return 0, [f"Missing WOFF2 font: {woff2_path}"]
    try:
        font = TTFont(str(woff2_path))
        cmap = font.getBestCmap() or {}
    except Exception as exc:
        return 0, [f"Invalid WOFF2 font {woff2_path.name}: {exc}"]

    missing = [
        ch for ch in sorted(set(required_chars))
        if ch.isprintable() and ch not in (" ", "\u3000", "\ufeff") and ord(ch) not in cmap
    ]
    return len(cmap), missing


def has_interactive_guides_nav_link(nav: Any) -> bool:
    """Return True iff header .nav-links contains an interactive-sandbox/guides link distinct from guide.html."""
    if nav is None:
        return False
    for a in nav.find_all("a"):
        href_norm = (a.get("href") or "").strip().split("#")[0].split("?")[0].lower()
        href_base = href_norm.rsplit("/", 1)[-1]
        if not href_base or href_base == "guide.html":
            continue
        text = a.get_text(" ", strip=True)
        if (
            "沙盒" in text
            or "交互" in text
            or "guides" in href_norm
            or "sandbox" in href_norm
            or href_base.endswith("_guide.html")
        ):
            return True
    return False


# ---------------------------------------------------------------------------
# Local ThreadingHTTPServer (supports mock /api/me & /api/progress)
# ---------------------------------------------------------------------------


class _ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


class LocalCourseServer:
    """Serve a directory on 127.0.0.1:<ephemeral_port> with optional mock cloud API."""

    def __init__(self, root_dir: Path, mock_user: Optional[dict] = None) -> None:
        self.root_dir = Path(root_dir)
        self.mock_user = mock_user
        self.progress_store: Dict[str, int] = {}
        self.captured_puts: List[dict] = []
        self._httpd: Optional[_ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def base_url(self) -> str:
        assert self._httpd is not None
        host, port = self._httpd.server_address[:2]
        return f"http://{host}:{port}"

    def __enter__(self) -> "LocalCourseServer":
        server_ref = self
        root_str = str(self.root_dir)

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args: Any, **kwargs: Any) -> None:
                super().__init__(*args, directory=root_str, **kwargs)

            def log_message(self, format: str, *args: Any) -> None:
                return

            def _send_json(self, code: int, payload: dict) -> None:
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self) -> None:
                path = urllib.parse.urlsplit(self.path).path
                if path == "/api/me":
                    if server_ref.mock_user is None:
                        self._send_json(200, {"user": None})
                    else:
                        self._send_json(200, {"user": server_ref.mock_user})
                    return
                if path == "/api/progress":
                    if server_ref.mock_user is None:
                        self._send_json(401, {"error": "未登录"})
                    else:
                        self._send_json(200, {"progress": dict(server_ref.progress_store)})
                    return
                super().do_GET()

            def do_PUT(self) -> None:
                path = urllib.parse.urlsplit(self.path).path
                if path != "/api/progress":
                    self._send_json(404, {"error": "Not found"})
                    return
                if server_ref.mock_user is None:
                    self._send_json(401, {"error": "未登录"})
                    return
                length = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(length) if length > 0 else b"{}"
                try:
                    data = json.loads(raw.decode("utf-8"))
                except ValueError:
                    self._send_json(400, {"error": "Invalid JSON"})
                    return

                server_ref.captured_puts.append(data)
                if data.get("reset"):
                    server_ref.progress_store.clear()
                elif isinstance(data.get("keys"), list):
                    for k in data["keys"]:
                        if isinstance(k, str) and 0 < len(k.strip()) <= 200:
                            server_ref.progress_store[k.strip()] = 1
                elif "item_key" in data:
                    k = str(data.get("item_key") or "").strip()
                    if not k or len(k) > 200:
                        self._send_json(400, {"error": "无效的课件标识"})
                        return
                    if data.get("done"):
                        server_ref.progress_store[k] = 1
                    else:
                        server_ref.progress_store.pop(k, None)
                self._send_json(200, {"progress": dict(server_ref.progress_store)})

        self._httpd = _ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
        if self._thread is not None:
            self._thread.join(timeout=3)


# ---------------------------------------------------------------------------
# Playwright context helper (bundled Chromium with msedge fallback)
# ---------------------------------------------------------------------------


@contextlib.contextmanager
def open_playwright_browser():
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    browser = None
    try:
        try:
            browser = pw.chromium.launch(headless=True)
        except Exception:
            browser = pw.chromium.launch(headless=True, channel="msedge")
        yield browser
    finally:
        if browser is not None:
            browser.close()
        pw.stop()
