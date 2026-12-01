#!/usr/bin/env python3
"""
Build the 01b · Python Crash Course HTML Slide Deck
Strictly following the Organic Electronics (`oe-course-slides`) visual design system:
- Font: 100% Arial Regular (font-weight: 400 everywhere, zero bold) + Consolas Regular for code
- Palette: Deep Navy (#1F4E79) + Muted Terracotta Coral (#B84A39) + Neutrals (#262626, #666666, #CBD5E1, #FFFFFF)
- Pure white (#FFFFFF) / transparent cards with thin hairline borders (zero pastel boxes or solid header banners)
- Visual-first (少文字 · 多图 · 展示代码): BioRender/Nature flat-vector SVGs + RDKit ACS-1996 ChemDraw molecules + clean Python code & live outputs
- Bilingual split: Concise academic English slide body + rich beginner-friendly Chinese speaker notes (press N)
"""
import html
import re
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem
from rdkit.Chem.Draw import rdMolDraw2D

OUT_DIR = Path(__file__).resolve().parent
OUT_HTML = OUT_DIR / "index.html"

# ── Locked oe-course-slides Palette ──────────────────────────────────────────
NAVY       = "#1F4E79"
NAVY_MID   = "#5B84B1"
NAVY_TINT  = "#D6E4F0"
CORAL      = "#B84A39"
CORAL_MID  = "#D9887A"
CORAL_TINT = "#F8F1F0"
INK        = "#262626"
MUTED      = "#666666"
BORDER     = "#CBD5E1"
WHITE      = "#FFFFFF"

PARTS = [
    (1, "01 · Basics"),
    (2, "02 · Containers"),
    (3, "03 · Logic & Def"),
    (4, "04 · NumPy & Debug"),
]


def rdkit_svg_group(smiles: str, tx: float, ty: float, w: int, h: int,
                    bond_len: float = 22, scale: float = 1.0,
                    stroke_color: str = INK) -> str:
    """Generate an ACS-1996 ChemDraw-style vector <g> via RDKit."""
    mol = Chem.MolFromSmiles(smiles)
    AllChem.Compute2DCoords(mol)
    drawer = rdMolDraw2D.MolDraw2DSVG(w, h)
    opts = drawer.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = 1.9
    opts.fixedBondLength = bond_len
    opts.multipleBondOffset = 0.20
    opts.padding = 0.08
    opts.useBWAtomPalette()
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText()
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner)
    inner = re.sub(r"<rect[^>]*style='opacity:1\.0;fill:#FFFFFF[^>]*/>", "", inner)
    inner = inner.replace("#000000", stroke_color)
    # Remove any bold font-weight inside RDKit SVG text
    inner = inner.replace("font-weight:bold", "font-weight:400")
    return f'<g transform="translate({tx},{ty}) scale({scale})">{inner}</g>'


# ── Minimal 2-Color Editorial Python Syntax Highlighter (Zero Bold) ──────────
KW_SET = {
    "def", "return", "if", "elif", "else", "for", "in", "while",
    "import", "from", "as", "and", "or", "not", "True", "False", "None",
}
BUILTIN_SET = {
    "print", "type", "len", "round", "max", "min", "sum", "sorted",
    "enumerate", "zip", "range", "list", "dict", "tuple", "str", "int", "float",
}
TOKEN_RE = re.compile(
    r'(?P<comment>#[^\n]*)'
    r'|(?P<string>f?"(?:\\.|[^"\\])*"|f?\'(?:\\.|[^\'\\])*\')'
    r'|(?P<number>\b\d+(?:\.\d+)?(?:e[+-]?\d+)?\b)'
    r'|(?P<ident>\b[A-Za-z_][A-Za-z0-9_]*\b)'
)


def highlight_py(code: str) -> str:
    out = []
    pos = 0
    for m in TOKEN_RE.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        kind = m.lastgroup
        val = html.escape(m.group(0))
        if kind == "comment":
            out.append(f'<span class="tok-cm">{val}</span>')
        elif kind == "string":
            out.append(f'<span class="tok-st">{val}</span>')
        elif kind == "number":
            out.append(f'<span class="tok-num">{val}</span>')
        elif kind == "ident":
            raw = m.group(0)
            if raw in KW_SET:
                out.append(f'<span class="tok-kw">{val}</span>')
            elif raw in BUILTIN_SET:
                out.append(f'<span class="tok-bi">{val}</span>')
            else:
                out.append(val)
        pos = m.end()
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


def code_panel(title: str, code: str, output: str = "", badge: str = "PYTHON",
               accent: str = NAVY, error_output: bool = False) -> str:
    """Pure-white hairline-bordered code + output panel (oe-course-slides style)."""
    highlighted = highlight_py(code.strip("\n"))
    out_html = ""
    if output:
        out_cls = "code-out is-err" if error_output else "code-out"
        out_label = "TRACEBACK" if error_output else "OUTPUT"
        out_html = (
            f'<div class="{out_cls}">'
            f'<div class="code-out-label">{out_label}</div>'
            f'<pre>{html.escape(output.strip(chr(10)))}</pre>'
            f'</div>'
        )
    return (
        f'<div class="code-card">'
        f'  <div class="code-head">'
        f'    <span class="code-title" style="color:{accent};">{html.escape(title)}</span>'
        f'    <span class="code-badge" style="color:{accent}; border-color:{accent};">{html.escape(badge)}</span>'
        f'  </div>'
        f'  <pre class="code-body"><code>{highlighted}</code></pre>'
        f'  {out_html}'
        f'</div>'
    )


def svg_wrap(body: str, vb: str = "0 0 720 468", defs_extra: str = "") -> str:
    return f'''<svg class="fig-svg" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="sh" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#1F4E79" flood-opacity="0.04"/>
    </filter>
    <marker id="aNavy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1L10 5L0 9z" fill="{NAVY}"/>
    </marker>
    <marker id="aCoral" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1L10 5L0 9z" fill="{CORAL}"/>
    </marker>
    <marker id="aSlate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 1L10 5L0 9z" fill="{MUTED}"/>
    </marker>
    <linearGradient id="gNavy" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{NAVY}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{NAVY}" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="gCoral" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{CORAL}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{CORAL}" stop-opacity="0.02"/>
    </linearGradient>
    {defs_extra}
  </defs>
  {body}
</svg>'''


def svg_card(x, y, w, h, title=None, subtitle=None, accent=NAVY, border=BORDER):
    parts = [f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{WHITE}" stroke="{border}" stroke-width="1.2"/></g>']
    if title:
        cx = x + w / 2.0
        if subtitle:
            parts.append(f'<text x="{cx:.1f}" y="{y+25}" text-anchor="middle" font-size="14" fill="{accent}">{html.escape(title)}</text>')
            parts.append(f'<text x="{cx:.1f}" y="{y+43}" text-anchor="middle" font-size="11.5" fill="{MUTED}">{html.escape(subtitle)}</text>')
            parts.append(f'<line x1="{x+16}" y1="{y+54}" x2="{x+w-16}" y2="{y+54}" stroke="{accent}" stroke-width="1" opacity="0.38"/>')
        else:
            parts.append(f'<text x="{cx:.1f}" y="{y+28}" text-anchor="middle" font-size="14" fill="{accent}">{html.escape(title)}</text>')
            parts.append(f'<line x1="{x+16}" y1="{y+40}" x2="{x+w-16}" y2="{y+40}" stroke="{accent}" stroke-width="1" opacity="0.38"/>')
    return "\n".join(parts)


# ══════════════════════════════════════════════════════════════════════════════
# BESPOKE VECTOR FIGURES (BioRender / Nature Flat-Vector Style)
# ══════════════════════════════════════════════════════════════════════════════

def fig_04_jupyter() -> str:
    """Anatomy of a Jupyter Notebook + Keyboard Shortcuts."""
    b = []
    # Main notebook frame
    b.append(svg_card(12, 10, 696, 336, "Jupyter Notebook (.ipynb) Anatomy",
                      "Unified Lab Logbook + Executable Python Kernel", NAVY))
    # Toolbar strip
    b.append(f'<rect x="34" y="74" width="652" height="28" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<circle cx="52" cy="88" r="4.5" fill="{NAVY}"/>')
    b.append(f'<circle cx="67" cy="88" r="4.5" fill="{CORAL}"/>')
    b.append(f'<circle cx="82" cy="88" r="4.5" fill="{BORDER}"/>')
    b.append(f'<text x="104" y="92" font-size="11.5" fill="{MUTED}">01b_python_crash_course.ipynb</text>')
    b.append(f'<rect x="576" y="79" width="98" height="18" rx="4" fill="{WHITE}" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="625" y="92" text-anchor="middle" font-size="10.5" fill="{NAVY}">Python 3 Kernel</text>')

    # Markdown Cell
    b.append(f'<rect x="34" y="114" width="652" height="72" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<rect x="34" y="114" width="5" height="72" rx="2" fill="{NAVY_MID}"/>')
    b.append(f'<rect x="50" y="124" width="94" height="20" rx="4" fill="{WHITE}" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="97" y="138" text-anchor="middle" font-size="10.5" fill="{NAVY}">Markdown Cell</text>')
    b.append(f'<text x="158" y="139" font-size="13.5" fill="{INK}">## 1. Pentacene Band Gap Calculation</text>')
    b.append(f'<text x="158" y="162" font-size="12" fill="{MUTED}">Prose, equations (Eg = LUMO − HOMO), and embedded schematics</text>')
    b.append(f'<text x="158" y="178" font-size="11" fill="{NAVY_MID}">Double-click to edit · Shift + Enter to render</text>')

    # Code Cell
    b.append(f'<rect x="34" y="198" width="652" height="134" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<rect x="34" y="198" width="5" height="134" rx="2" fill="{NAVY}"/>')
    b.append(f'<rect x="50" y="210" width="94" height="20" rx="4" fill="{WHITE}" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="97" y="224" text-anchor="middle" font-size="10.5" fill="{CORAL}">Code Cell [1]</text>')
    b.append(f'<text x="158" y="225" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">print("Hello, organic electronics!")  # comment skipped</text>')
    b.append(f'<text x="158" y="246" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">1240 / 1.8   # last expression auto-displays</text>')
    b.append(f'<line x1="50" y1="262" x2="670" y2="262" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 3"/>')
    b.append(f'<text x="54" y="282" font-size="10.5" fill="{MUTED}">OUT [1]:</text>')
    b.append(f'<text x="158" y="282" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">Hello, organic electronics!</text>')
    b.append(f'<text x="158" y="304" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">688.8888888888889</text>')
    b.append(f'<text x="410" y="304" font-size="11.5" fill="{MUTED}">← onset wavelength λ (nm)</text>')

    # Bottom 4 shortcut keycap cards
    keys = [
        ("Shift + Enter", "Run cell & advance", NAVY),
        ("Ctrl + Enter", "Run cell in place", NAVY),
        ("Esc → B / A", "Insert cell Below / Above", CORAL),
        ("Esc → D, D", "Delete selected cell", CORAL),
    ]
    for i, (k, desc, col) in enumerate(keys):
        x = 12 + i * 176
        b.append(f'<rect x="{x}" y="362" width="166" height="92" rx="9" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
        b.append(f'<rect x="{x+18}" y="378" width="130" height="28" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+83}" y="396" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{k}</text>')
        b.append(f'<text x="{x+83}" y="434" text-anchor="middle" font-size="12" fill="{INK}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_05_variables() -> str:
    """RDKit Pentacene + 4 Labeled Sample Vials (str, float, int, bool) + Naming Rules."""
    b = []
    # Top card: Pentacene structure
    b.append(svg_card(12, 8, 696, 134, "Organic Semiconductor Benchmark: Pentacene (p-type)", None, NAVY))
    b.append(rdkit_svg_group("c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", 125, 42, 470, 95, bond_len=21, stroke_color=NAVY))
    b.append(f'<text x="615" y="96" font-size="12" fill="{MUTED}">C₂₂H₁₄ · 5 rings</text>')

    # Middle: 4 Labeled Sample Vials (Variable = Label -> Memory Value)
    vials = [
        ("name", '"pentacene"', "str", "Text / SMILES", NAVY),
        ("homo", "-5.0", "float", "Decimal (eV)", NAVY),
        ("n_rings", "5", "int", "Exact count", CORAL),
        ("is_p_type", "True", "bool", "Logic switch", CORAL),
    ]
    for i, (var, val, typ, role, col) in enumerate(vials):
        x = 12 + i * 176
        b.append(f'<g filter="url(#sh)"><rect x="{x}" y="158" width="166" height="196" rx="10" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/></g>')
        # Label tag
        b.append(f'<rect x="{x+20}" y="172" width="126" height="26" rx="5" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+83}" y="189" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{var}</text>')
        # Arrow down
        marker = "aNavy" if col == NAVY else "aCoral"
        b.append(f'<line x1="{x+83}" y1="199" x2="{x+83}" y2="225" stroke="{col}" stroke-width="1.3" marker-end="url(#{marker})"/>')
        # Vial body (subtle physical tint only for liquid inside vial)
        tint = NAVY_TINT if col == NAVY else CORAL_TINT
        b.append(f'<rect x="{x+30}" y="232" width="106" height="62" rx="10" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<rect x="{x+32}" y="264" width="102" height="28" rx="8" fill="{tint}" opacity="0.65"/>')
        b.append(f'<text x="{x+83}" y="268" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{INK}">{html.escape(val)}</text>')
        # Type pill + role
        b.append(f'<text x="{x+83}" y="317" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{col}">type → {typ}</text>')
        b.append(f'<text x="{x+83}" y="338" text-anchor="middle" font-size="11.5" fill="{MUTED}">{role}</text>')

    # Bottom Naming Rules bar
    b.append(f'<rect x="12" y="370" width="696" height="86" rx="10" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="34" y="397" font-size="12.5" fill="{NAVY}">NAMING RULES</text>')
    b.append(f'<line x1="34" y1="406" x2="686" y2="406" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="34" y="432" font-size="13" fill="{NAVY}">✓  band_gap, mol_3ht</text>')
    b.append(f'<text x="242" y="432" font-size="13" fill="{CORAL}">✗  3ht (starts with digit)</text>')
    b.append(f'<text x="454" y="432" font-size="13" fill="{INK}">Case-sensitive: homo ≠ HOMO</text>')
    return svg_wrap("\n".join(b))


def fig_06_arithmetic() -> str:
    """Pentacene HOMO-LUMO Energy Diagram + Optical Wavelength + IEEE-754 Float Precision."""
    b = []
    # Left card: Energy Level Diagram
    b.append(svg_card(12, 10, 344, 306, "Pentacene Energy Levels", "Eg = LUMO − HOMO → λ = 1240 / Eg", NAVY))
    # Vacuum level
    b.append(f'<line x1="62" y1="92" x2="318" y2="92" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    b.append(f'<text x="318" y="84" text-anchor="end" font-size="11" fill="{MUTED}">E_vac = 0.0 eV</text>')
    # LUMO bar (Coral)
    b.append(f'<rect x="92" y="138" width="166" height="24" rx="4" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.4"/>')
    b.append(f'<text x="175" y="154" text-anchor="middle" font-size="12.5" fill="{CORAL}">LUMO = −3.2 eV</text>')
    # Bandgap vertical double arrow
    b.append(f'<line x1="175" y1="166" x2="175" y2="246" stroke="{INK}" stroke-width="1.5" marker-start="url(#aCoral)" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="190" y="188" width="142" height="40" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="261" y="205" text-anchor="middle" font-size="12.5" fill="{INK}">Eg = 1.80 eV</text>')
    b.append(f'<text x="261" y="221" text-anchor="middle" font-size="11.5" fill="{CORAL}">λ = 688.9 nm (Red)</text>')
    # HOMO bar (Navy)
    b.append(f'<rect x="92" y="250" width="166" height="24" rx="4" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="175" y="266" text-anchor="middle" font-size="12.5" fill="{NAVY}">HOMO = −5.0 eV</text>')
    # Energy axis
    b.append(f'<line x1="56" y1="292" x2="56" y2="96" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
    b.append(f'<text x="44" y="196" text-anchor="middle" font-size="11.5" fill="{MUTED}" transform="rotate(-90 44 196)">Energy (eV)</text>')

    # Right card: Binary Float Precision (Why 1.7999999999999998?)
    b.append(svg_card(372, 10, 336, 306, "Why −3.2 − (−5.0) = 1.7999999999999998?",
                      "Binary (IEEE-754) Floating-Point Storage", CORAL))
    b.append(f'<rect x="394" y="84" width="292" height="44" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="540" y="102" text-anchor="middle" font-size="11.5" fill="{MUTED}">Decimal −3.2 in Base-2 Binary</text>')
    b.append(f'<text x="540" y="119" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">−11.001100110011... (infinite repeat)</text>')
    b.append(f'<line x1="540" y1="129" x2="540" y2="154" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#aSlate)"/>')
    b.append(f'<rect x="394" y="159" width="292" height="52" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="179" text-anchor="middle" font-size="11.5" fill="{MUTED}">Truncated at 53 binary bits (~16th decimal)</text>')
    b.append(f'<text x="540" y="200" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">1.799999999999999<tspan fill="{CORAL}">8</tspan></text>')
    b.append(f'<line x1="540" y1="212" x2="540" y2="237" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="394" y="242" width="292" height="54" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="540" y="263" text-anchor="middle" font-size="12" fill="{NAVY}">Clean display with round() or f-string</text>')
    b.append(f'<text x="540" y="284" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">round(gap, 2) → 1.8   |   f"{{gap:.2f}}" → 1.80</text>')

    # Bottom strip: 5 key Python operators
    ops = [
        ("/", "True division", "1240 / 1.8 → 688.9", NAVY),
        ("**", "Power (not ^)", "2 ** 10 → 1024", CORAL),
        ("//", "Floor quotient", "17 // 5 → 3", NAVY),
        ("%", "Remainder", "17 % 5 → 2", NAVY),
        ("+=", "In-place add", "n_atoms += 14", CORAL),
    ]
    for i, (op, name, ex, col) in enumerate(ops):
        x = 12 + i * 141
        b.append(f'<rect x="{x}" y="334" width="132" height="122" rx="9" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+66}" y="368" text-anchor="middle" font-size="22" font-family="Consolas, monospace" fill="{col}">{op}</text>')
        b.append(f'<line x1="{x+16}" y1="382" x2="{x+116}" y2="382" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="{x+66}" y="406" text-anchor="middle" font-size="12" fill="{INK}">{name}</text>')
        b.append(f'<text x="{x+66}" y="434" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{ex}</text>')
    return svg_wrap("\n".join(b))


def fig_08_strings_smiles() -> str:
    """RDKit Thiophene + 0-based / negative index tape + [1:4] half-open slice + strip/split."""
    b = []
    # Top: RDKit Thiophene + SMILES tape
    b.append(svg_card(12, 8, 696, 286, 'SMILES String Indexing: Thiophene = "c1ccsc1"',
                      "Zero-based forward index (Navy) · Negative reverse index (Coral)", NAVY))
    # RDKit Thiophene on left
    b.append(rdkit_svg_group("c1ccsc1", 26, 86, 150, 145, bond_len=24, stroke_color=NAVY))
    b.append(f'<text x="100" y="248" text-anchor="middle" font-size="12" fill="{MUTED}">P3HT repeat unit</text>')
    b.append(f'<text x="100" y="266" text-anchor="middle" font-size="11.5" fill="{NAVY}">len = 7 chars</text>')

    # 7-slot character tape on right
    chars = list("c1ccsc1")
    x0, y0, cw, ch = 196, 134, 68, 56
    # Half-open slice highlight bracket [1:4] -> indices 1,2,3
    b.append(f'<rect x="{x0+cw}" y="{y0-4}" width="{cw*3}" height="{ch+8}" rx="8" fill="{NAVY_TINT}" opacity="0.55"/>')
    b.append(f'<line x1="{x0+cw+2}" y1="{y0+ch+38}" x2="{x0+cw*4-2}" y2="{y0+ch+38}" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<line x1="{x0+cw+2}" y1="{y0+ch+30}" x2="{x0+cw+2}" y2="{y0+ch+38}" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<line x1="{x0+cw*4-2}" y1="{y0+ch+30}" x2="{x0+cw*4-2}" y2="{y0+ch+38}" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<text x="{x0+cw*2.5}" y="{y0+ch+58}" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">thiophene[1:4] → "1cc"   (includes 1, excludes 4)</text>')

    for i, ch_str in enumerate(chars):
        cx = x0 + i * cw
        stroke = NAVY if 1 <= i < 4 else BORDER
        sw = "1.6" if 1 <= i < 4 else "1.1"
        b.append(f'<text x="{cx+cw/2}" y="{y0-16}" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">{i}</text>')
        b.append(f'<rect x="{cx+3}" y="{y0}" width="{cw-6}" height="{ch}" rx="7" fill="{WHITE}" stroke="{stroke}" stroke-width="{sw}"/>')
        cfill = CORAL if ch_str == "s" else INK
        b.append(f'<text x="{cx+cw/2}" y="{y0+36}" text-anchor="middle" font-size="22" font-family="Consolas, monospace" fill="{cfill}">{ch_str}</text>')
        b.append(f'<text x="{cx+cw/2}" y="{y0+ch+22}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">{i-7}</text>')

    b.append(f'<text x="198" y="96" font-size="11.5" fill="{NAVY}">Forward index →</text>')
    b.append(f'<text x="670" y="96" text-anchor="end" font-size="11.5" fill="{CORAL}">← Reverse index (−1 = last)</text>')

    # Bottom: CSV line cleaning pipeline (.strip -> .split)
    b.append(svg_card(12, 310, 696, 146, "Cleaning Raw Experimental Text Lines: .strip() → .split(',')", None, CORAL))
    # Box 1: Raw
    b.append(f'<rect x="30" y="370" width="212" height="62" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="136" y="391" text-anchor="middle" font-size="11" fill="{CORAL}">RAW FILE LINE</text>')
    b.append(f'<text x="136" y="415" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">"  pentacene, -5.0\\n"</text>')
    # Arrow 1
    b.append(f'<line x1="244" y1="401" x2="294" y2="401" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="269" y="391" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">.strip()</text>')
    # Box 2: Stripped
    b.append(f'<rect x="298" y="370" width="166" height="62" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="381" y="391" text-anchor="middle" font-size="11" fill="{MUTED}">CLEANED</text>')
    b.append(f'<text x="381" y="415" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">"pentacene, -5.0"</text>')
    # Arrow 2
    b.append(f'<line x1="466" y1="401" x2="522" y2="401" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="494" y="391" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">.split(",")</text>')
    # Box 3: List
    b.append(f'<rect x="526" y="370" width="164" height="62" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="608" y="391" text-anchor="middle" font-size="11" fill="{NAVY}">LIST OF FIELDS</text>')
    b.append(f'<text x="608" y="415" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">["pentacene", "-5.0"]</text>')
    return svg_wrap("\n".join(b))


def fig_09_list_tuple() -> str:
    """Mutable List (Acene Series with RDKit structures + .append) vs. Immutable Tuple (Unit Cell Unpacking)."""
    b = []
    # Left Card: list [...]
    b.append(svg_card(12, 10, 382, 446, "list [ ... ] — Mutable Sequence",
                      "Indexed, editable, grows with .append()", NAVY))
    acene_items = [
        ("0", "benzene", "c1ccccc1", 1),
        ("1", "naphthalene", "c1ccc2ccccc2c1", 2),
        ("2", "anthracene", "c1ccc2cc3ccccc3cc2c1", 3),
        ("3", "tetracene", "c1ccc2cc3cc4ccccc4cc3cc2c1", 4),
    ]
    for idx, (i_str, name, smi, n) in enumerate(acene_items):
        y = 80 + idx * 66
        b.append(f'<rect x="30" y="{y}" width="346" height="54" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<rect x="38" y="{y+12}" width="30" height="30" rx="5" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1"/>')
        b.append(f'<text x="53" y="{y+32}" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">{i_str}</text>')
        b.append(f'<text x="80" y="{y+32}" font-size="13" font-family="Consolas, monospace" fill="{INK}">"{name}"</text>')
        b.append(rdkit_svg_group(smi, 214, y+4, 152, 46, bond_len=12, stroke_color=NAVY))

    # .append("pentacene") row
    b.append(f'<line x1="203" y1="346" x2="203" y2="372" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="215" y="364" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">.append("pentacene")</text>')
    b.append(f'<rect x="30" y="378" width="346" height="58" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="5 3"/>')
    b.append(f'<rect x="38" y="392" width="30" height="30" rx="5" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="53" y="412" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">4</text>')
    b.append(f'<text x="80" y="412" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">"pentacene"</text>')
    b.append(rdkit_svg_group("c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", 206, 384, 162, 46, bond_len=11, stroke_color=CORAL))

    # Right Card: tuple (...)
    b.append(svg_card(410, 10, 298, 446, "tuple ( ... ) — Locked Record",
                      "Immutable fixed coordinates & unpacking", CORAL))
    # Unit cell 3D wireframe diagram
    b.append(f'<g transform="translate(480, 86)">')
    # back face
    b.append(f'<polygon points="36,12 138,12 138,106 36,106" fill="{CORAL_TINT}" fill-opacity="0.35" stroke="{CORAL_MID}" stroke-width="1.1" stroke-dasharray="4 3"/>')
    # front face
    b.append(f'<polygon points="8,42 110,42 110,136 8,136" fill="none" stroke="{CORAL}" stroke-width="1.5"/>')
    # connecting edges
    for (x1,y1,x2,y2) in [(8,42,36,12),(110,42,138,12),(110,136,138,106),(8,136,36,106)]:
        b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="59" y="154" text-anchor="middle" font-size="11.5" fill="{NAVY}">a = 5.9 Å</text>')
    b.append(f'<text x="142" y="128" font-size="11.5" fill="{CORAL}">b = 7.6 Å</text>')
    b.append(f'<text x="2" y="92" text-anchor="end" font-size="11.5" fill="{INK}">c = 15.6 Å</text>')
    b.append(f'</g>')

    # Unpacking diagram
    b.append(f'<rect x="434" y="264" width="250" height="44" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="559" y="291" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{INK}">(5.9,  7.6,  15.6)</text>')
    # 3 arrows down to a, b, c
    for i, (var, val, col) in enumerate([("a", "5.9", NAVY), ("b", "7.6", CORAL), ("c", "15.6", INK)]):
        cx = 476 + i * 83
        b.append(f'<line x1="{cx}" y1="309" x2="{cx}" y2="344" stroke="{col}" stroke-width="1.3" marker-end="url(#aSlate)"/>')
        b.append(f'<rect x="{cx-33}" y="350" width="66" height="48" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx}" y="370" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{var}</text>')
        b.append(f'<text x="{cx}" y="388" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{val}</text>')

    b.append(f'<text x="559" y="424" text-anchor="middle" font-size="12" fill="{CORAL}">Cannot .append() or overwrite</text>')
    b.append(f'<text x="559" y="442" text-anchor="middle" font-size="11.5" fill="{MUTED}">Safe for (a, b, c), (x, y, z), array.shape</text>')
    return svg_wrap("\n".join(b))


def fig_10_dict_to_df() -> str:
    """dict Key->Value Lookup Map + list[dict] -> pandas.DataFrame Bridge."""
    b = []
    # Top Card: dict key -> value
    b.append(svg_card(12, 8, 696, 200, "dict { key: value } — Lookup by Name, Not Position", None, NAVY))
    kv = [
        ('"name"', '"pentacene"', NAVY),
        ('"homo"', '-5.0', NAVY),
        ('"lumo"', '-3.2', CORAL),
        ('"mobility"', '1.0  (added)', CORAL),
    ]
    for i, (k, v, col) in enumerate(kv):
        y = 60 + i * 34
        b.append(f'<rect x="44" y="{y}" width="144" height="26" rx="5" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="116" y="{y+17}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{k}</text>')
        marker = "aNavy" if col == NAVY else "aCoral"
        b.append(f'<line x1="190" y1="{y+13}" x2="262" y2="{y+13}" stroke="{col}" stroke-width="1.3" marker-end="url(#{marker})"/>')
        b.append(f'<rect x="268" y="{y}" width="184" height="26" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="360" y="{y+17}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">{v}</text>')
    # Callout on right inside top card
    b.append(f'<rect x="476" y="64" width="210" height="126" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="581" y="90" text-anchor="middle" font-size="12.5" fill="{NAVY}">Why dict beats list here?</text>')
    b.append(f'<line x1="494" y1="100" x2="668" y2="100" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="494" y="124" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">✗ mol[1]  (which property?)</text>')
    b.append(f'<text x="494" y="150" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">✓ mol["homo"]  (self-doc)</text>')
    b.append(f'<text x="494" y="176" font-size="11.5" fill="{MUTED}">O(1) instant key lookup</text>')

    # Bottom Card: list[dict] -> DataFrame Bridge
    b.append(svg_card(12, 224, 696, 232, "Bridge to 01c: list[dict]  →  pandas.DataFrame", None, CORAL))
    # Left stack of 3 dicts
    rows = [
        ("[0]", 'pentacene', '-5.0', '-3.2'),
        ("[1]", 'rubrene', '-5.4', '-3.1'),
        ("[2]", 'C60', '-6.1', '-4.0'),
    ]
    for i, (idx, nm, h, l) in enumerate(rows):
        y = 282 + i * 52
        b.append(f'<rect x="30" y="{y}" width="278" height="40" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="44" y="{y+24}" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">{idx}</text>')
        b.append(f'<text x="74" y="{y+24}" font-size="11" font-family="Consolas, monospace" fill="{INK}">{{"name":"{nm}", "homo":{h}, "lumo":{l}}}</text>')

    # Bridge arrow
    b.append(f'<line x1="316" y1="354" x2="386" y2="354" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="351" y="340" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">pd.DataFrame()</text>')
    b.append(f'<text x="351" y="374" text-anchor="middle" font-size="10.5" fill="{MUTED}">Next: 01c</text>')

    # Right DataFrame table
    tx, ty = 396, 282
    b.append(f'<rect x="{tx}" y="{ty}" width="292" height="148" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    # Header row
    b.append(f'<line x1="{tx}" y1="{ty+34}" x2="{tx+292}" y2="{ty+34}" stroke="{NAVY}" stroke-width="1.2"/>')
    cols = [(tx+24, ""), (tx+86, "name"), (tx+182, "homo"), (tx+250, "lumo")]
    for cx, cname in cols:
        b.append(f'<text x="{cx}" y="{ty+22}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">{cname}</text>')
    for i, (idx, nm, h, l) in enumerate(rows):
        ry = ty + 34 + i * 38
        if i > 0:
            b.append(f'<line x1="{tx}" y1="{ry}" x2="{tx+292}" y2="{ry}" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="{tx+24}" y="{ry+24}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{MUTED}">{i}</text>')
        b.append(f'<text x="{tx+86}" y="{ry+24}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<text x="{tx+182}" y="{ry+24}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">{h}</text>')
        b.append(f'<text x="{tx+250}" y="{ry+24}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">{l}</text>')
    return svg_wrap("\n".join(b))


def fig_12_conditionals() -> str:
    """if / elif / else Decision Flowchart + Optical Bandgap Spectrum Bar."""
    b = []
    b.append(svg_card(12, 10, 696, 306, "Decision Flowchart: Optical Bandgap Screening",
                      "Branches evaluated top-to-bottom · First True branch wins", NAVY))
    # Input pill
    b.append(f'<rect x="276" y="76" width="168" height="32" rx="16" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="360" y="96" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">gap = 1.8 eV</text>')
    b.append(f'<line x1="360" y1="108" x2="360" y2="132" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')

    # Diamond 1: gap < 1.0?
    b.append(f'<polygon points="360,136 446,164 360,192 274,164" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="360" y="168" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">if gap &lt; 1.0:</text>')
    # True -> Left
    b.append(f'<line x1="274" y1="164" x2="176" y2="164" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
    b.append(f'<text x="230" y="156" text-anchor="middle" font-size="11" fill="{MUTED}">True</text>')
    b.append(f'<rect x="34" y="140" width="136" height="48" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="102" y="161" text-anchor="middle" font-size="12" fill="{INK}">Narrow Gap</text>')
    b.append(f'<text x="102" y="179" text-anchor="middle" font-size="11" fill="{MUTED}">NIR (&gt; 1240 nm)</text>')

    # False -> Down to Diamond 2
    b.append(f'<line x1="360" y1="192" x2="360" y2="218" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="382" y="210" font-size="11" fill="{CORAL}">False</text>')

    # Diamond 2: gap < 3.0?
    b.append(f'<polygon points="360,222 454,252 360,282 266,252" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<text x="360" y="256" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">elif gap &lt; 3.0:</text>')
    # True -> Left (MATCHED!)
    b.append(f'<line x1="266" y1="252" x2="176" y2="252" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="224" y="244" text-anchor="middle" font-size="11" fill="{NAVY}">True ✓</text>')
    b.append(f'<rect x="34" y="226" width="136" height="52" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<text x="102" y="248" text-anchor="middle" font-size="12.5" fill="{NAVY}">Medium Gap</text>')
    b.append(f'<text x="102" y="266" text-anchor="middle" font-size="11" fill="{INK}">Visible absorber</text>')

    # False -> Right (else)
    b.append(f'<line x1="454" y1="252" x2="538" y2="252" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
    b.append(f'<text x="494" y="244" text-anchor="middle" font-size="11" fill="{MUTED}">else</text>')
    b.append(f'<rect x="544" y="226" width="140" height="52" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="614" y="248" text-anchor="middle" font-size="12" fill="{INK}">Wide Gap</text>')
    b.append(f'<text x="614" y="266" text-anchor="middle" font-size="11" fill="{MUTED}">Transparent (UV)</text>')

    # Bottom Card: Optical Bandgap Scale + Key Syntax Pitfalls
    b.append(svg_card(12, 330, 696, 126, "Bandgap Regimes & Key Syntax Rules", None, CORAL))
    # Spectrum bar
    b.append(f'<rect x="36" y="384" width="170" height="22" rx="4" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="121" y="399" text-anchor="middle" font-size="11.5" fill="{CORAL}">NIR (&lt; 1.0 eV)</text>')
    b.append(f'<rect x="210" y="384" width="276" height="22" rx="4" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="348" y="399" text-anchor="middle" font-size="11.5" fill="{NAVY}">Visible (1.0 – 3.0 eV) · Pentacene 1.8 eV</text>')
    b.append(f'<rect x="490" y="384" width="194" height="22" rx="4" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="587" y="399" text-anchor="middle" font-size="11.5" fill="{MUTED}">UV / Insulator (≥ 3.0 eV)</text>')
    # Syntax reminders
    b.append(f'<text x="36" y="438" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">== compare  vs  = assign</text>')
    b.append(f'<text x="274" y="438" font-size="12" font-family="Consolas, monospace" fill="{INK}">and · or · not</text>')
    b.append(f'<text x="444" y="438" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">Colon : + 4-space indent</text>')
    return svg_wrap("\n".join(b))


def fig_13_for_loops() -> str:
    """for-loop conveyor belt + enumerate() + zip() visual pairing."""
    b = []
    # Top Card: for mol in molecules
    b.append(svg_card(12, 10, 696, 188, "for mol in molecules:  — Automated Batch Processing", None, NAVY))
    items = [("pentacene", "1.80 eV"), ("rubrene", "2.30 eV"), ("C60", "2.10 eV")]
    for i, (nm, gp) in enumerate(items):
        x = 34 + i * 224
        b.append(f'<rect x="{x}" y="72" width="196" height="44" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+98}" y="99" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">mol = {nm}</text>')
        b.append(f'<line x1="{x+98}" y1="116" x2="{x+98}" y2="142" stroke="{NAVY}" stroke-width="1.2" marker-end="url(#aNavy)"/>')
        b.append(f'<rect x="{x+18}" y="147" width="160" height="34" rx="6" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1"/>')
        b.append(f'<text x="{x+98}" y="169" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">gap = {gp}</text>')
        if i < 2:
            b.append(f'<line x1="{x+198}" y1="94" x2="{x+220}" y2="94" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#aSlate)"/>')

    # Bottom Left: enumerate()
    b.append(svg_card(12, 214, 340, 242, "enumerate(acenes)", "Yields (index, element) pairs", NAVY))
    for i, nm in enumerate(["benzene", "naphthalene", "anthracene", "tetracene"]):
        y = 282 + i * 40
        b.append(f'<rect x="34" y="{y}" width="42" height="28" rx="5" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1"/>')
        b.append(f'<text x="55" y="{y+19}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">{i}</text>')
        b.append(f'<line x1="78" y1="{y+14}" x2="108" y2="{y+14}" stroke="{BORDER}" stroke-width="1.2"/>')
        b.append(f'<rect x="110" y="{y}" width="218" height="28" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="219" y="{y+19}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">({i}, "{nm}")</text>')

    # Bottom Right: zip()
    b.append(svg_card(368, 214, 340, 242, "zip(acenes, n_rings)", "Pairs two aligned lists 1-to-1", CORAL))
    pairs = [("benzene", "1"), ("naphthalene", "2"), ("anthracene", "3"), ("tetracene", "4")]
    for i, (nm, nr) in enumerate(pairs):
        y = 282 + i * 40
        b.append(f'<rect x="388" y="{y}" width="128" height="28" rx="5" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
        b.append(f'<text x="452" y="{y+19}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">"{nm}"</text>')
        b.append(f'<line x1="518" y1="{y+14}" x2="556" y2="{y+14}" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
        b.append(f'<rect x="562" y="{y}" width="126" height="28" rx="5" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
        b.append(f'<text x="625" y="{y+19}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">{nr} rings</text>')
    return svg_wrap("\n".join(b))


def fig_14_comp_while() -> str:
    """Left: List Comprehension 4-line->1-line anatomy; Right: while convergence plot."""
    b = []
    # Top Card: List Comprehension Anatomy
    b.append(svg_card(12, 8, 696, 174, "List Comprehension Anatomy — 4 Lines Collapsed into 1", None, NAVY))
    # Formula tokens in boxes
    b.append(f'<text x="34" y="106" font-size="22" font-family="Consolas, monospace" fill="{INK}">[</text>')
    # Box 1: transform
    b.append(f'<rect x="52" y="72" width="166" height="52" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="135" y="95" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">m["name"]</text>')
    b.append(f'<text x="135" y="114" text-anchor="middle" font-size="10.5" fill="{MUTED}">1. Output expression</text>')
    # Box 2: loop
    b.append(f'<rect x="232" y="72" width="194" height="52" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.3"/>')
    b.append(f'<text x="329" y="95" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">for m in molecules</text>')
    b.append(f'<text x="329" y="114" text-anchor="middle" font-size="10.5" fill="{MUTED}">2. Iterate sequence</text>')
    # Box 3: filter
    b.append(f'<rect x="440" y="72" width="234" height="52" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.4"/>')
    b.append(f'<text x="557" y="95" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">if (lumo-homo) &lt; 2.2</text>')
    b.append(f'<text x="557" y="114" text-anchor="middle" font-size="10.5" fill="{MUTED}">3. Optional filter</text>')
    b.append(f'<text x="680" y="106" font-size="22" font-family="Consolas, monospace" fill="{INK}">]</text>')
    b.append(f'<text x="360" y="156" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">Result → ["pentacene", "C60"]</text>')

    # Bottom Card: while loop convergence chart (n_rings vs gap)
    b.append(svg_card(12, 198, 696, 258, "while gap >= 2.0:  — Iterative Ring Extension Until Target Reached",
                      "Each fused ring reduces gap by 0.75 eV (stops at n = 5, gap = 1.80 eV)", CORAL))
    # Axes
    ox, oy, pw, ph = 86, 404, 570, 128
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    # Threshold line at gap = 2.0 eV (y scale: 0 to 5.2 eV)
    def y_of(g): return oy - (g / 5.2) * ph
    y_th = y_of(2.0)
    b.append(f'<line x1="{ox}" y1="{y_th:.1f}" x2="{ox+pw}" y2="{y_th:.1f}" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    b.append(f'<text x="{ox+10}" y="{y_th+16:.1f}" text-anchor="start" font-size="11.5" fill="{CORAL}">Target threshold: gap = 2.0 eV</text>')

    # Points
    pts = [(1, 4.80), (2, 4.05), (3, 3.30), (4, 2.55), (5, 1.80)]
    coords = []
    for n, g in pts:
        px = ox + 55 + (n - 1) * 115
        py = y_of(g)
        coords.append((px, py, n, g))
    poly = " ".join(f"{px:.1f},{py:.1f}" for px, py, _, _ in coords)
    b.append(f'<polyline points="{poly}" fill="none" stroke="{NAVY}" stroke-width="2.0"/>')
    for px, py, n, g in coords:
        is_stop = (n == 5)
        col = CORAL if is_stop else NAVY
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{WHITE}" stroke="{col}" stroke-width="2.2"/>')
        b.append(f'<text x="{px:.1f}" y="{py-12:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{g:.2f} eV</text>')
        lbl = f"n={n} (STOP ✓)" if is_stop else f"n={n}"
        b.append(f'<text x="{px:.1f}" y="{oy+20}" text-anchor="middle" font-size="12" fill="{col}">{lbl}</text>')
    b.append(f'<text x="44" y="{oy-ph/2:.1f}" text-anchor="middle" font-size="11.5" fill="{MUTED}" transform="rotate(-90 44 {oy-ph/2:.1f})">Band gap (eV)</text>')
    return svg_wrap("\n".join(b))


def fig_15_functions() -> str:
    """Reusable Function Black-Box Diagram + Positional vs Keyword Calls."""
    b = []
    b.append(svg_card(12, 10, 696, 264, "Function Architecture: Inputs  →  def Machine  →  return Output", None, NAVY))

    # Left: Inputs
    inputs = [
        ("name", '"pentacene"', NAVY),
        ("homo", "-5.0", NAVY),
        ("lumo", "-3.2", NAVY),
        ('unit="eV"', "default", CORAL),
    ]
    for i, (p, val, col) in enumerate(inputs):
        y = 74 + i * 44
        b.append(f'<rect x="34" y="{y}" width="154" height="32" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="111" y="{y+20}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{p}: {val}</text>')
        b.append(f'<line x1="188" y1="{y+16}" x2="232" y2="{y+16}" stroke="{col}" stroke-width="1.2" marker-end="url(#aNavy)"/>')

    # Center: Function Box
    b.append(f'<rect x="238" y="72" width="234" height="178" rx="10" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<text x="355" y="100" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">def summarize_molecule(...)</text>')
    b.append(f'<line x1="254" y1="112" x2="456" y2="112" stroke="{NAVY}" stroke-width="1" opacity="0.4"/>')
    b.append(f'<text x="254" y="138" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">"""Format HOMO/LUMO/gap."""</text>')
    b.append(f'<text x="254" y="168" font-size="12" font-family="Consolas, monospace" fill="{INK}">gap = lumo - homo</text>')
    b.append(f'<text x="254" y="198" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">return f"{{name}}: {{gap:.2f}}"</text>')
    b.append(f'<text x="355" y="232" text-anchor="middle" font-size="11" fill="{MUTED}">Single source of truth</text>')

    # Right: Return output
    b.append(f'<line x1="472" y1="160" x2="514" y2="160" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="520" y="114" width="166" height="92" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="603" y="140" text-anchor="middle" font-size="11.5" fill="{CORAL}">RETURNED VALUE</text>')
    b.append(f'<text x="603" y="166" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">"pentacene:</text>')
    b.append(f'<text x="603" y="186" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">gap = 1.80 eV"</text>')

    # Bottom 2 cards: Positional vs Keyword calling
    b.append(svg_card(12, 290, 340, 166, "Positional Arguments", "Order matters · Defaults auto-filled", NAVY))
    b.append(f'<rect x="30" y="360" width="304" height="40" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="182" y="384" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">summarize_molecule("pentacene", -5.0, -3.2)</text>')
    b.append(f'<text x="182" y="428" text-anchor="middle" font-size="12" fill="{NAVY}">unit omitted → defaults to "eV"</text>')

    b.append(svg_card(368, 290, 340, 166, "Keyword Arguments", "Explicit names · Any order works", CORAL))
    b.append(f'<rect x="386" y="360" width="304" height="40" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="538" y="384" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">summarize_molecule(homo=-6.1, lumo=-4.0, name="C60")</text>')
    b.append(f'<text x="538" y="428" text-anchor="middle" font-size="12" fill="{CORAL}">Self-documenting & bug-proof</text>')
    return svg_wrap("\n".join(b))


def fig_17_numpy() -> str:
    """Vectorized NumPy Array Subtraction vs Python Loop + Function/Method/Attribute 3-way table."""
    b = []
    # Top Card: Vectorized SIMD subtraction
    b.append(svg_card(12, 8, 696, 286, "NumPy Vectorization: One Operation Across All Molecules",
                      "Element-wise C-speed math without writing a single for loop", NAVY))

    # Row 1: lumos
    vals_l = ["-3.2", "-3.1", "-4.0"]
    vals_h = ["-5.0", "-5.4", "-6.1"]
    vals_g = ["1.8", "2.3", "2.1"]
    mols   = ["pentacene", "rubrene", "C60"]

    b.append(f'<text x="130" y="102" text-anchor="end" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">lumos</text>')
    b.append(f'<text x="130" y="172" text-anchor="end" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">homos</text>')
    b.append(f'<text x="130" y="252" text-anchor="end" font-size="13" font-family="Consolas, monospace" fill="{INK}">gaps</text>')
    b.append(f'<text x="108" y="138" text-anchor="middle" font-size="18" fill="{MUTED}">−</text>')
    b.append(f'<text x="108" y="216" text-anchor="middle" font-size="18" fill="{NAVY}">=</text>')

    for i in range(3):
        cx = 160 + i * 176
        # Molecule label
        b.append(f'<text x="{cx+64}" y="76" text-anchor="middle" font-size="11.5" fill="{MUTED}">{mols[i]}</text>')
        # LUMO box
        b.append(f'<rect x="{cx}" y="82" width="128" height="34" rx="6" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx+64}" y="104" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{CORAL}">{vals_l[i]}</text>')
        # Minus vertical arrow
        b.append(f'<line x1="{cx+64}" y1="117" x2="{cx+64}" y2="148" stroke="{BORDER}" stroke-width="1.3"/>')
        # HOMO box
        b.append(f'<rect x="{cx}" y="152" width="128" height="34" rx="6" fill="{NAVY_TINT}" fill-opacity="0.5" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx+64}" y="174" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{NAVY}">{vals_h[i]}</text>')
        # Equals arrow
        b.append(f'<line x1="{cx+64}" y1="187" x2="{cx+64}" y2="225" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
        # Gap box
        is_sel = float(vals_g[i]) < 2.2
        sc = NAVY if is_sel else BORDER
        sw = "1.6" if is_sel else "1.1"
        b.append(f'<rect x="{cx}" y="230" width="128" height="36" rx="6" fill="{WHITE}" stroke="{sc}" stroke-width="{sw}"/>')
        b.append(f'<text x="{cx+64}" y="253" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{INK}">{vals_g[i]} eV</text>')
        if is_sel:
            b.append(f'<text x="{cx+64}" y="282" text-anchor="middle" font-size="10.5" fill="{NAVY}">&lt; 2.2 ✓</text>')

    # Bottom 3 cards: Function vs Method () vs Attribute (no ())
    trio = [
        ("Standalone Function", "len(gaps), round(x, 2)", "Pass data inside ( )", NAVY),
        ("Object Method  ( )", "gaps.mean(), df.head()", "Performs action / math", CORAL),
        ("Object Attribute", "gaps.shape, math.pi", "Stored value · NO ( )", NAVY),
    ]
    for i, (hd, ex, desc, col) in enumerate(trio):
        x = 12 + i * 236
        b.append(svg_card(x, 310, 224, 146, hd, None, col))
        b.append(f'<text x="{x+112}" y="384" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">{ex}</text>')
        b.append(f'<text x="{x+112}" y="424" text-anchor="middle" font-size="12" fill="{MUTED}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_18_tracebacks() -> str:
    """Annotated Python Traceback Anatomy + 6 Common Error Types."""
    b = []
    # Top Card: Traceback Anatomy
    b.append(svg_card(12, 8, 696, 212, "How to Read Any Python Traceback (Bottom-Up)", None, CORAL))
    b.append(f'<rect x="34" y="64" width="430" height="134" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="48" y="88" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">Traceback (most recent call last):</text>')
    b.append(f'<text x="48" y="110" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">  Cell In[14], line 1</text>')
    # Highlighted arrow line
    b.append(f'<rect x="42" y="120" width="414" height="24" rx="4" fill="{NAVY_TINT}" fill-opacity="0.55"/>')
    b.append(f'<text x="48" y="136" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">----&gt; 1 print(hom)</text>')
    # Highlighted final line
    b.append(f'<rect x="42" y="156" width="414" height="28" rx="4" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="48" y="175" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">NameError: name \'hom\' is not defined</text>')

    # Callout arrows on right
    b.append(f'<line x1="510" y1="170" x2="460" y2="170" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="518" y="166" font-size="12.5" fill="{CORAL}">Step 1 · Read LAST line</text>')
    b.append(f'<text x="518" y="184" font-size="11.5" fill="{MUTED}">Error type + exact reason</text>')

    b.append(f'<line x1="510" y1="132" x2="460" y2="132" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="518" y="128" font-size="12.5" fill="{NAVY}">Step 2 · Follow ----&gt;</text>')
    b.append(f'<text x="518" y="146" font-size="11.5" fill="{MUTED}">Exact offending code line</text>')

    # Bottom 6-error grid (2 rows x 3 cols)
    errs = [
        ("NameError", "Typo or unexecuted cell", NAVY),
        ("TypeError", 'Mixing str + float ("gap"+1.8)', CORAL),
        ("IndexError", "List index out of bounds", NAVY),
        ("KeyError", "Missing dict key / column", CORAL),
        ("SyntaxError", "Missing colon : or bracket", NAVY),
        ("IndentationError", "Misaligned 4-space block", CORAL),
    ]
    for i, (ename, edesc, col) in enumerate(errs):
        r, c = divmod(i, 3)
        x = 12 + c * 236
        y = 238 + r * 112
        b.append(f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="224" height="98" rx="9" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/></g>')
        b.append(f'<text x="{x+18}" y="{y+34}" font-size="13.5" font-family="Consolas, monospace" fill="{col}">{ename}</text>')
        b.append(f'<line x1="{x+18}" y1="{y+46}" x2="{x+206}" y2="{y+46}" stroke="{col}" stroke-width="1" opacity="0.35"/>')
        b.append(f'<text x="{x+18}" y="{y+74}" font-size="12" fill="{INK}">{edesc}</text>')
    return svg_wrap("\n".join(b))


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE BUILDERS (19 Slides, 100% oe-course-slides Structure)
# ══════════════════════════════════════════════════════════════════════════════

def section_divider_slide(part_idx: int, part_tag: str, title: str, subtitle: str,
                          desc: str, notes_cn: str, num: int, total: int) -> str:
    accent = NAVY if part_idx % 2 == 1 else CORAL
    steps_html = []
    for idx, label in PARTS:
        active = (idx == part_idx)
        cls = "div-step is-active" if active else "div-step"
        style = f'style="border-color:{accent}; color:{accent};"' if active else ""
        steps_html.append(f'<div class="{cls}" {style}>{html.escape(label)}</div>')
    return f'''
    <section class="slide slide-divider" data-title="{html.escape(part_tag + ' · ' + title)}" data-notes="{html.escape(notes_cn)}">
      <div class="top-bar" style="background:{accent};"></div>
      <div class="div-body">
        <div class="part-pill" style="color:{accent}; border-color:{accent};">{html.escape(part_tag)}</div>
        <h1 class="div-title">{html.escape(title)}</h1>
        <div class="div-rule" style="background:{accent};"></div>
        <p class="div-sub">{html.escape(subtitle)}</p>
        <p class="div-desc">{html.escape(desc)}</p>
      </div>
      <div class="div-progress">{"".join(steps_html)}</div>
      <div class="slide-num">{num} / {total}</div>
    </section>'''


def split_slide(title: str, svg_html: str, code_html: str,
                tk_label: str, tk_text: str, notes_cn: str, num: int, total: int) -> str:
    """Visual-first split slide: Large SVG figure (left) + Python Code & Output (right) + click-to-reveal Takeaway."""
    return f'''
    <section class="slide slide-content has-steps" data-title="{html.escape(title)}" data-notes="{html.escape(notes_cn)}">
      <h2 class="slide-title">{html.escape(title)}</h2>
      <div class="split-stage">
        <div class="stage-fig">{svg_html}</div>
        <div class="stage-code">{code_html}</div>
      </div>
      <div class="takeaway" data-step="1">
        <div class="takeaway-rule"></div>
        <div class="takeaway-text"><span class="tk-label">{html.escape(tk_label)} · </span>{html.escape(tk_text)}</div>
      </div>
      <div class="slide-num">{num} / {total}</div>
    </section>'''


def build_slides() -> str:
    total = 19
    slides = []

    # ── SLIDE 01: COVER ──────────────────────────────────────────────────────
    slides.append(f'''
    <section class="slide slide-cover" data-title="01b · Python Crash Course" data-notes="欢迎来到 AI for Materials Science 课程的 01b 节《Python 基础速成》。这一节我们不讲枯燥的计算机底层理论，而是直接以有机半导体材料（并五苯、噻吩、红荧烯、C60）为例子，用大量直观图解和可直接运行的短代码，把后续做机器学习、数据分析和科研绘图最核心的 Python 语法一次性打通。">
      <div class="top-bar" style="background:{NAVY};"></div>
      <div class="cover-inner">
        <div class="cover-kicker">AI FOR MATERIALS SCIENCE · MODULE 01B</div>
        <h1 class="cover-title">Python Crash Course</h1>
        <p class="cover-sub">Variables, Containers, Control Flow &amp; NumPy through Organic Semiconductors</p>
        <div class="cover-rule"></div>
        <p class="cover-meta">Companion Notebook: 01b_python_crash_course.ipynb</p>
        <p class="cover-source">Laboratory of Organic Electronics (LOE) · Linköping University</p>
      </div>
      <div class="cover-logos">
        <img src="./figs/liu_logo.png" alt="Linköping University" class="logo-liu" />
        <img src="./figs/loe_logo.png" alt="Laboratory of Organic Electronics" class="logo-loe" />
      </div>
      <div class="slide-num">1 / {total}</div>
    </section>''')

    # ── SLIDE 02: ROADMAP ────────────────────────────────────────────────────
    roadmap_cards = [
        ("PART 01", "Basics & Types", [
            "Jupyter Notebook workflow",
            "Variables & 4 core types",
            "Scientific arithmetic & floats",
            "Clean display with round()",
        ], NAVY),
        ("PART 02", "Strings & Containers", [
            "f-string formatting",
            "SMILES indexing & slicing",
            "list [...] vs. tuple (...)",
            "dict → DataFrame bridge",
        ], CORAL),
        ("PART 03", "Logic & Automation", [
            "if / elif / else screening",
            "for loops, enumerate & zip",
            "1-line list comprehensions",
            "while loops & def functions",
        ], NAVY),
        ("PART 04", "NumPy & Debugging", [
            "import scientific libraries",
            "Vectorized NumPy arrays",
            "Function vs. Method vs. Attr",
            "Reading Python tracebacks",
        ], CORAL),
    ]
    cards_html = []
    for idx, (tag, heading, bullets, col) in enumerate(roadmap_cards, 1):
        lis = "".join(f"<li>{html.escape(item)}</li>" for item in bullets)
        cards_html.append(f'''
        <div class="grid-card" data-step="{idx}">
          <div class="card-tag">{tag}</div>
          <div class="card-heading" style="color:{col};">{html.escape(heading)}</div>
          <div class="card-rule"></div>
          <ul class="card-list">{lis}</ul>
        </div>''')
    slides.append(f'''
    <section class="slide slide-content has-steps" data-title="Lecture 01b Roadmap" data-notes="这是 01b 节的整体路线图，共分四大模块：第一部分认识 Jupyter 与基础数据类型；第二部分掌握 SMILES 字符串与列表、元组、字典三大容器；第三部分学习条件筛选、循环与函数封装；第四部分体验 NumPy 向量化运算并学会冷静看懂报错信息。">
      <h2 class="slide-title">Lecture 01b Roadmap: From Zero to Scientific Python</h2>
      <div class="grid-4">{"".join(cards_html)}</div>
      <div class="takeaway" data-step="5">
        <div class="takeaway-rule"></div>
        <div class="takeaway-text"><span class="tk-label">GOAL · </span>Master the 20% of Python syntax that powers 95% of materials informatics and ML notebooks.</div>
      </div>
      <div class="slide-num">2 / {total}</div>
    </section>''')

    # ── PART 01 ──────────────────────────────────────────────────────────────
    slides.append(section_divider_slide(
        1, "PART 01", "Notebook, Variables & Arithmetic",
        "Interactive execution, typed variables, and scientific math",
        "Jupyter cells · str / float / int / bool · HOMO–LUMO band gap & float precision",
        "第一部分，我们从最基础的实验工具开始：认识 Jupyter Notebook 的两种格子，学会用变量给分子性质贴标签，并用 Python 做简单的能隙与波长换算。",
        3, total
    ))

    slides.append(split_slide(
        "Jupyter Notebook: Your Interactive Lab Logbook",
        fig_04_jupyter(),
        code_panel(
            "01b · First Code Cells",
            '''# Comments start with # (ignored by Python)
print("Hello, organic electronics!")

print("Focus: OFET charge transport")

# Last expression auto-displays without print()
1240 / 1.8''',
            '''Hello, organic electronics!
Focus: OFET charge transport
688.8888888888889''',
            badge="CELL 04–08", accent=NAVY
        ),
        "WORKFLOW",
        "Press Shift + Enter to run a cell and move on—Jupyter combines prose, live Python code, and outputs in one file.",
        "Jupyter Notebook 把实验记录本和代码运行环境合在了一起。上方浅色框是 Markdown 文字格，下方是可执行的 Code 代码格。写代码时井号 # 后面是给人看的注释，代码格最后一行如果直接写算式 1240 / 1.8，即使不写 print() 也会自动把结果打印出来。",
        4, total
    ))

    slides.append(split_slide(
        "Variables & The Four Core Python Data Types",
        fig_05_variables(),
        code_panel(
            "01b · Pentacene Properties",
            '''name = "pentacene"   # str  (text / SMILES)
homo = -5.0          # float (eV)
lumo = -3.2          # float (eV)
n_rings = 5          # int  (exact count)
is_p_type = True     # bool (True / False)

print(type(name))
print(type(homo))
print(type(n_rings))
print(type(is_p_type))''',
            '''<class 'str'>
<class 'float'>
<class 'int'>
<class 'bool'>''',
            badge="CELL 10–12", accent=NAVY
        ),
        "CORE RULE",
        "In Python, '=' assigns a value into a named label—inspect any unknown variable anytime with type(x).",
        "把变量想象成实验室里贴了标签的样品瓶：等号 = 不是数学上的相等，而是把右边的值装进左边这个名字里。左侧我们用经典的 p 型有机半导体并五苯展示了 Python 最核心的四种单值类型：字符串 str、浮点数 float、整数 int 和布尔值 bool。注意变量名不能以数字开头，而且严格区分大小写。",
        5, total
    ))

    slides.append(split_slide(
        "Scientific Arithmetic & Binary Float Precision",
        fig_06_arithmetic(),
        code_panel(
            "01b · Band Gap & Acene Formula",
            '''gap = lumo - homo            # -3.2 - (-5.0)
print(gap)

wavelength = 1240 / gap      # onset λ (nm)
print("λ (nm):", round(wavelength, 1))

n_carbons = 4 * n_rings + 2  # C_(4n+2)H_(2n+4)
n_atoms = n_carbons
n_atoms += 14                # add 14 H atoms
print("Atoms:", n_atoms, "| 2^10 =", 2 ** 10)''',
            '''1.7999999999999998
λ (nm): 688.9
Atoms: 36 | 2^10 = 1024''',
            badge="CELL 15–19", accent=CORAL
        ),
        "PRECISION",
        "A 16th-decimal tail (1.7999999999999998) is normal IEEE-754 binary math—use round() or f-strings for clean display.",
        "用 lumo 减去 homo 计算并五苯的能隙时，屏幕上竟然打印出 1.7999999999999998。这并不是代码写错了，而是计算机底层用二进制存十进制小数时的正常截断误差，平时完全不用担心，展示时用 round() 保留两位小数即可。另外记住乘方是两个星号 **，不是 ^。",
        6, total
    ))

    # ── PART 02 ──────────────────────────────────────────────────────────────
    slides.append(section_divider_slide(
        2, "PART 02", "Strings, SMILES & Data Containers",
        "Indexing molecular strings and organizing materials records",
        "f-strings · SMILES [0] / [-1] / [1:4] · list [...] · tuple (...) · dict {...}",
        "第二部分我们从单个变量升级到批量数据：学会用 f-string 漂亮地打印实验报告，掌握化学 SMILES 字符串的下标与切片铁律，并分清列表、元组和字典三种核心容器。",
        7, total
    ))

    slides.append(split_slide(
        "f-Strings & Zero-Based Indexing on SMILES",
        fig_08_strings_smiles(),
        code_panel(
            "01b · Thiophene SMILES & Cleaning",
            '''print(f"{name}: gap = {gap:.2f} eV")

thiophene = "c1ccsc1"
print(len(thiophene), thiophene[0], thiophene[-1])
print(thiophene[1:4])          # half-open [1, 4)
print("s" in thiophene, thiophene.count("c"))

raw = "  pentacene, -5.0, -3.2 \\n"
print(raw.strip().split(","))''',
            '''pentacene: gap = 1.80 eV
7 c 1
1cc
True 4
['pentacene', ' -5.0', ' -3.2']''',
            badge="CELL 21–26", accent=NAVY
        ),
        "TWO IRON RULES",
        "Python indexing always starts at 0, and slices [a:b] are half-open (include a, exclude b)—true for strings, lists, NumPy & Pandas.",
        "这一页有两条贯穿整个 Python 生态的铁律：第一，编号永远从 0 开始，-1 代表倒数第一个；第二，切片 [1:4] 是左闭右开，包含 1 号位但不包含 4 号位。在化学信息学里，分子结构常用 SMILES 字符串表示（例如噻吩 c1ccsc1），读实验文本文件时 .strip() 去首尾空格和 .split(',') 按逗号切分是最常用的清洗组合。",
        8, total
    ))

    slides.append(split_slide(
        "Ordered Sequences: list (Mutable) vs. tuple (Locked)",
        fig_09_list_tuple(),
        code_panel(
            "01b · Acene Series & Crystal Lattice",
            '''acenes = ["benzene", "naphthalene",
          "anthracene", "tetracene"]
acenes.append("pentacene")     # grows in place
print(acenes[1:3], len(acenes))

mobilities = [0.1, 1.0, 0.05, 20.0, 3.5]
print("max:", max(mobilities),
      "avg:", sum(mobilities) / len(mobilities))

lattice = (5.9, 7.6, 15.6)     # immutable tuple
a, b, c = lattice              # unpacking
print(f"a={a} Å, b={b} Å, c={c} Å")''',
            '''['naphthalene', 'anthracene'] 5
max: 20.0 avg: 4.93
a=5.9 Å, b=7.6 Å, c=15.6 Å''',
            badge="CELL 28–34", accent=NAVY
        ),
        "CHOOSING CONTAINERS",
        "Use list [...] for collections that grow or get sorted; use tuple (...) for fixed coordinates like lattice (a, b, c) and clean unpacking.",
        "当手头有一批并苯分子或一组器件迁移率时，用方括号列表 list 装起来，可以随时 .append() 追加、求 max/min 或 sorted 排序。而像并五苯晶胞常数 (a, b, c) 或原子三维坐标这类固定搭配、不希望被误改的数据，就用圆括号元组 tuple，还可以用 a, b, c = lattice 一行优雅拆包。",
        9, total
    ))

    slides.append(split_slide(
        "Named Records: dict & The Bridge to DataFrames",
        fig_10_dict_to_df(),
        code_panel(
            "01b · Molecule Dictionary & Mini-Table",
            '''pentacene = {
    "name": "pentacene",
    "homo": -5.0, "lumo": -3.2, "type": "p",
}
pentacene["mobility"] = 1.0    # insert new key
print("HOMO:", pentacene["homo"])

molecules = [
    {"name": "pentacene", "homo": -5.0, "lumo": -3.2},
    {"name": "rubrene",   "homo": -5.4, "lumo": -3.1},
    {"name": "C60",       "homo": -6.1, "lumo": -4.0},
]
print(molecules[0]["name"], molecules[0]["homo"])''',
            '''HOMO: -5.0
pentacene -5.0''',
            badge="CELL 36–38", accent=CORAL
        ),
        "DATA BRIDGE",
        "A list of dict records (list[dict]) is the exact conceptual blueprint for pandas.DataFrame tables in Lecture 01c.",
        "如果把一个分子的各项性质塞进列表里，过两天自己都忘了第 1 号位是 HOMO 还是 LUMO。字典 dict 用花括号存“键: 值”对，查找时直接报名字 pentacene['homo']。把多个分子的字典放进一个列表 molecules，本质上就是下一节要学的 Pandas DataFrame 数据表。",
        10, total
    ))

    # ── PART 03 ──────────────────────────────────────────────────────────────
    slides.append(section_divider_slide(
        3, "PART 03", "Control Flow, Loops & Functions",
        "Screening materials automatically with if, for, while, and def",
        "if / elif / else · for + enumerate / zip · list comprehensions · while · def",
        "第三部分让程序真正“动起来”：用 if 设定材料筛选门槛，用 for 和列表推导式批量处理成百上千个分子，用 while 模拟迭代收敛，最后用 def 把常用物理公式打包成可复用的函数。",
        11, total
    ))

    slides.append(split_slide(
        "Conditional Screening: if / elif / else",
        fig_12_conditionals(),
        code_panel(
            "01b · Bandgap & Mobility Screening",
            '''gap, mobility = 1.8, 1.0
print(gap < 2.0 and mobility > 0.5)  # True
print(n_rings == 5, n_rings != 4)    # True True

if gap < 1.0:
    print("Narrow gap: NIR absorber")
elif gap < 3.0:
    print("Medium gap: Visible absorber")
else:
    print("Wide gap: Transparent (UV)")''',
            '''True
True True
Medium gap: Visible absorber''',
            badge="CELL 42–46", accent=NAVY
        ),
        "SYNTAX GUARDRAIL",
        "Always end if / elif / else headers with a colon ':' and indent the body by 4 spaces—Python defines code blocks strictly by indentation.",
        "筛选材料时经常要组合条件，比如能隙小于 2.0 eV 且迁移率大于 0.5，用 and、or、not 连接即可。注意判断是否相等必须用双等号 ==。写 if / elif / else 时牢记两条铁规：条件末尾必须加冒号，下属代码块必须缩进 4 个空格，Python 完全靠缩进识别代码块归属。",
        12, total
    ))

    slides.append(split_slide(
        "Batch Iteration: for Loops, enumerate & zip",
        fig_13_for_loops(),
        code_panel(
            "01b · Batch Gap Calculation & Pairing",
            '''for mol in molecules:
    gap = mol["lumo"] - mol["homo"]
    print(f"{mol['name']:10s} gap = {gap:.2f} eV")

n_rings_list = [1, 2, 3, 4, 5]
for i, name in enumerate(acenes[:2]):
    print(f"#{i}: {name}")

for name, n in zip(acenes[:3], n_rings_list):
    print(f"{name} -> {n} rings")''',
            '''pentacene  gap = 1.80 eV
rubrene    gap = 2.30 eV
C60        gap = 2.10 eV
#0: benzene  |  #1: naphthalene
benzene -> 1 rings ...''',
            badge="CELL 48–50", accent=NAVY
        ),
        "LOOP HELPERS",
        "Pair for loops with enumerate() when you need both index and item, and zip() to walk two aligned property lists side by side.",
        "面对成百上千个候选分子，不可能手动一个个取下标。for 循环会自动把列表里的每个分子依次送进循环体计算能隙。配合内置小工具 enumerate() 可以同时拿到序号和名称，配合 zip() 则像拉链一样把分子名称列表和苯环数列表一对一配对遍历。",
        13, total
    ))

    slides.append(split_slide(
        "List Comprehensions & while Convergence Loops",
        fig_14_comp_while(),
        code_panel(
            "01b · 1-Line Screening & Ring Extension",
            '''# 1-line list comprehension + filter
gaps = [round(m["lumo"] - m["homo"], 2)
        for m in molecules]
low_gap = [m["name"] for m in molecules
           if (m["lumo"] - m["homo"]) < 2.2]
print("gaps:", gaps, "| <2.2:", low_gap)

# while loop: repeat until condition met
n, gap = 1, 4.8
while gap >= 2.0:
    n += 1
    gap -= 0.75   # mandatory state update!
print(f"Reached {gap:.2f} eV at n = {n} rings")''',
            '''gaps: [1.8, 2.3, 2.1] | <2.2: ['pentacene', 'C60']
Reached 1.80 eV at n = 5 rings''',
            badge="CELL 52–54", accent=CORAL
        ),
        "CONCISE VS. ITERATIVE",
        "Use list comprehensions for clean 1-line list transforms; use while (always updating the stop variable!) for convergence loops.",
        "数据处理里最常见的“遍历列表→计算→过滤→收集成新列表”，用列表推导式一行就能优雅写完。而当你事先不知道要迭代多少步（比如量子化学结构弛豫或神经网络训练），就用 while 循环。写 while 时务必确保循环体里有更新变量（如 gap -= 0.75），否则会陷入死循环。",
        14, total
    ))

    slides.append(split_slide(
        "Reusable Functions (def) & Default Arguments",
        fig_15_functions(),
        code_panel(
            "01b · Packaging Physics Formulas",
            '''def gap_to_wavelength(gap_ev):
    """Convert band gap (eV) to onset λ (nm)."""
    return 1239.84 / gap_ev

def summarize_molecule(name, homo, lumo, unit="eV"):
    gap = lumo - homo
    return f"{name}: gap = {gap:.2f} {unit}"

print(round(gap_to_wavelength(1.8), 1))
print(summarize_molecule("pentacene", -5.0, -3.2))
print(summarize_molecule(
    homo=-6.1, lumo=-4.0, name="C60"))''',
            '''688.8
pentacene: gap = 1.80 eV
C60: gap = 2.10 eV''',
            badge="CELL 59–61", accent=NAVY
        ),
        "MODULARITY",
        "Wrap repeated scientific equations into def functions with docstrings and defaults—change 1240 to 1239.84 once, update everywhere.",
        "前面我们反复写了好几遍 1240 / gap。把这段逻辑用 def 封装成函数 gap_to_wavelength()，用 docstring 注明单位，以后只要想把 1240 改成更精确的 1239.84，只需改函数内部这一处。给参数加上默认值（如 unit='eV'），并支持按参数名传参，代码会既清晰又不容易传错顺序。",
        15, total
    ))

    # ── PART 04 ──────────────────────────────────────────────────────────────
    slides.append(section_divider_slide(
        4, "PART 04", "Scientific Libraries & Debugging",
        "Vectorized NumPy arrays and reading Python tracebacks calmly",
        "import math / numpy as np · element-wise math · boolean masks · 6 common errors",
        "最后一部分是通向真正科学计算的最后两块拼图：先体验如何用 import 导入 NumPy 实现告别循环的向量化计算，再学会一套“从下往上看”的 Traceback 排错心法。",
        16, total
    ))

    slides.append(split_slide(
        "import & Vectorized NumPy Arrays",
        fig_17_numpy(),
        code_panel(
            "01b · Vectorized Band Gaps & Masking",
            '''import numpy as np

homos = np.array([-5.0, -5.4, -6.1])
lumos = np.array([-3.2, -3.1, -4.0])

gaps = lumos - homos          # no for loop!
print("gaps:", gaps)
print("λ (nm):", np.round(1240 / gaps, 1))
print("mean:", round(gaps.mean(), 3),
      "| shape:", gaps.shape)
print("gaps < 2.2:", gaps[gaps < 2.2])''',
            '''gaps: [1.8 2.3 2.1]
λ (nm): [688.9 539.1 590.5]
mean: 2.067 | shape: (3,)
gaps < 2.2: [1.8 2.1]''',
            badge="CELL 65–67", accent=NAVY
        ),
        "VECTORIZATION",
        "NumPy arrays apply math element-wise at C speed—and remember: methods take () (gaps.mean()), attributes do not (gaps.shape).",
        "普通 Python 列表不能直接相减，而转成 NumPy 数组（ndarray）后，lumos - homos 和 1240 / gaps 会自动对每个元素同时运算，底层用 C 语言执行，快上百倍。顺便牢记下方三张卡片的区别：独立函数 len(x)、要执行动作的方法 gaps.mean() 带括号，而现成存好的属性 gaps.shape 不带括号。",
        17, total
    ))

    slides.append(split_slide(
        "Reading Python Tracebacks Without Panic",
        fig_18_tracebacks(),
        code_panel(
            "01b · Three Classic Bugs to Recognize",
            '''# Bug 1: Typo or cell above not yet run
print(hom)
# -> NameError: name 'hom' is not defined

# Bug 2: Concatenating str + float directly
print("gap is " + 1.8)
# -> TypeError: can only concatenate str (not "float")
# Fix: f"gap is {1.8}"

# Bug 3: Index beyond list length (0..4)
print(acenes[10])
# -> IndexError: list index out of range''',
            '''NameError: name 'hom' is not defined
TypeError: can only concatenate str (not "float") to str
IndexError: list index out of range''',
            badge="CELL 70–74", accent=CORAL, error_output=True
        ),
        "DEBUGGING HABIT",
        "Never panic at red text: jump straight to the LAST line for ErrorType + reason, then follow '---->' to the exact buggy line.",
        "刚开始写代码看到一大片红色报错很正常，报错其实是 Python 在帮你定位问题。看报错的诀窍只有一条：直接滑到最底下的最后一行，那里永远写着“错误类型: 具体原因”，再顺着箭头 ----> 找到出错的那一行。右边这三个典型报错 NameError、TypeError、IndexError 几乎每个初学者都会遇到。",
        18, total
    ))

    # ── SLIDE 19: SUMMARY & NEXT LECTURE ─────────────────────────────────────
    sum_cards = [
        ("01 · TYPES & MATH", "Variables & Floats", [
            "4 types: str, float, int, bool",
            "Check types via type(x)",
            "Format floats with round() / :.2f",
        ], NAVY),
        ("02 · CONTAINERS", "Strings, Lists & Dicts", [
            "0-based index & half-open [a:b]",
            "list [...] editable vs tuple (...) fixed",
            "list[dict] → pandas.DataFrame",
        ], CORAL),
        ("03 · AUTOMATION", "Control Flow & def", [
            "if / elif / else (: + 4-space indent)",
            "for + enumerate / zip & 1-line comp",
            "Package formulas into def functions",
        ], NAVY),
        ("04 · SCIENTIFIC PYTHON", "NumPy & Debugging", [
            "Vectorized math: lumos - homos",
            "Method () vs. Attribute (no ())",
            "Read tracebacks bottom-up",
        ], CORAL),
    ]
    sc_html = []
    for idx, (tag, hd, bullets, col) in enumerate(sum_cards, 1):
        lis = "".join(f"<li>{html.escape(item)}</li>" for item in bullets)
        sc_html.append(f'''
        <div class="grid-card sum-card" data-step="{idx}">
          <div class="card-tag">{tag}</div>
          <div class="card-heading" style="color:{col};">{html.escape(hd)}</div>
          <div class="card-rule"></div>
          <ul class="card-list">{lis}</ul>
        </div>''')
    slides.append(f'''
    <section class="slide slide-content has-steps" data-title="Summary & Next Lecture" data-notes="到这里，我们已经把 Python 最核心的语法构件全部串通。下一节 01c《NumPy 与 Pandas》，我们将进入二维特征矩阵与真实材料数据库 AqSolDB（近万个化合物），动手完成盐类混合物清洗、多条件筛选与分组统计！">
      <h2 class="slide-title">Summary: Core Takeaways from Lecture 01b</h2>
      <div class="grid-4 sum-grid">{"".join(sc_html)}</div>
      <div class="next-bar" data-step="5">
        <span class="next-tag">NEXT LECTURE · 01c</span>
        <span class="next-text">01c_numpy_and_pandas.ipynb — 2D Feature Matrices, Pandas DataFrames &amp; Auditing AqSolDB (N = 9,482)</span>
      </div>
      <div class="takeaway" data-step="5">
        <div class="takeaway-rule"></div>
        <div class="takeaway-text"><span class="tk-label">PRACTICE · </span>Complete Exercises 01b-1, 01b-2, and 01b-3 in the notebook before moving to 01c.</div>
      </div>
      <div class="slide-num">{total} / {total}</div>
    </section>''')

    return "\n".join(slides)


def build_html() -> str:
    slides_html = build_slides()
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>01b · Python Crash Course — AI for Materials Science</title>
  <style>
    /* ── oe-course-slides Locked Design System ─────────────────────────────
       Font: 100% Arial Regular (font-weight: 400 !important everywhere)
       Palette: Deep Navy (#1F4E79) + Muted Terracotta Coral (#B84A39) + Neutrals
       Cards: Pure white (#FFFFFF) with thin hairline borders
    ──────────────────────────────────────────────────────────────────────── */
    :root {{
      --navy: {NAVY};
      --navy-mid: {NAVY_MID};
      --navy-tint: {NAVY_TINT};
      --coral: {CORAL};
      --coral-mid: {CORAL_MID};
      --coral-tint: {CORAL_TINT};
      --ink: {INK};
      --muted: {MUTED};
      --border: {BORDER};
      --white: {WHITE};
      --stage-bg: #F3F5F8;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-weight: 400 !important;
    }}

    html, body {{
      width: 100%;
      height: 100%;
      background: var(--stage-bg);
      color: var(--ink);
      font-family: 'Arial', sans-serif;
      overflow: hidden;
      -webkit-font-smoothing: antialiased;
    }}

    /* ── Viewport & 16:9 Scaled Stage (1280 × 720) ───────────────────────── */
    .deck-viewport {{
      position: fixed;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 16px 16px 52px 16px;
    }}

    .deck-stage {{
      position: relative;
      width: 1280px;
      height: 720px;
      background: var(--white);
      box-shadow: 0 12px 36px rgba(31, 78, 121, 0.09), 0 0 0 1px rgba(203, 213, 225, 0.85);
      transform-origin: center center;
      overflow: hidden;
    }}

    .slide {{
      position: absolute;
      inset: 0;
      width: 1280px;
      height: 720px;
      background: var(--white);
      opacity: 0;
      pointer-events: none;
      display: flex;
      flex-direction: column;
    }}

    body.transitions-ready .slide {{
      transition: opacity 0.35s ease;
    }}

    .slide.is-active {{
      opacity: 1;
      pointer-events: auto;
      z-index: 2;
    }}

    .top-bar {{
      width: 100%;
      height: 8px;
      flex-shrink: 0;
    }}

    .slide-num {{
      position: absolute;
      right: 36px;
      bottom: 18px;
      font-size: 13px;
      color: var(--muted);
      letter-spacing: 0.02em;
    }}

    /* ── Cover Slide ─────────────────────────────────────────────────────── */
    .slide-cover {{
      justify-content: space-between;
    }}

    .cover-inner {{
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 0 80px;
      text-align: center;
    }}

    .cover-kicker {{
      font-size: 16px;
      letter-spacing: 0.14em;
      color: var(--navy);
      margin-bottom: 34px;
    }}

    .cover-title {{
      font-size: 48px;
      color: #000000;
      letter-spacing: -0.01em;
      margin-bottom: 18px;
    }}

    .cover-sub {{
      font-size: 23px;
      color: var(--ink);
      margin-bottom: 36px;
    }}

    .cover-rule {{
      width: 360px;
      height: 1.5px;
      background: var(--border);
      margin-bottom: 30px;
    }}

    .cover-meta {{
      font-size: 17px;
      color: var(--ink);
      margin-bottom: 10px;
      font-family: 'Consolas', 'Courier New', monospace;
    }}

    .cover-source {{
      font-size: 15px;
      color: var(--muted);
    }}

    .cover-logos {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 44px;
      padding-bottom: 32px;
    }}

    .logo-liu {{ height: 32px; opacity: 0.9; }}
    .logo-loe {{ height: 34px; opacity: 0.9; }}

    /* ── Section Divider Slide ───────────────────────────────────────────── */
    .slide-divider {{
      justify-content: space-between;
    }}

    .div-body {{
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 0 96px;
    }}

    .part-pill {{
      display: inline-block;
      padding: 6px 22px;
      border-radius: 999px;
      border: 1.4px solid var(--navy);
      font-size: 14px;
      letter-spacing: 0.12em;
      background: var(--white);
      margin-bottom: 28px;
    }}

    .div-title {{
      font-size: 40px;
      color: #000000;
      margin-bottom: 18px;
    }}

    .div-rule {{
      width: 84px;
      height: 2px;
      margin-bottom: 22px;
    }}

    .div-sub {{
      font-size: 21px;
      color: var(--ink);
      margin-bottom: 14px;
    }}

    .div-desc {{
      font-size: 15px;
      color: var(--muted);
    }}

    .div-progress {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
      padding: 0 56px 52px 56px;
    }}

    .div-step {{
      text-align: center;
      padding: 11px 12px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--white);
      font-size: 13.5px;
      color: var(--muted);
    }}

    .div-step.is-active {{
      border-width: 1.5px;
    }}

    /* ── Content Slides ──────────────────────────────────────────────────── */
    .slide-content {{
      padding: 28px 46px 24px 46px;
    }}

    .slide-title {{
      text-align: center;
      font-size: 28px;
      color: #000000;
      line-height: 1.2;
      margin-bottom: 18px;
      flex-shrink: 0;
    }}

    /* Split Visual + Code Layout */
    .split-stage {{
      flex: 1;
      display: grid;
      grid-template-columns: 720px 1fr;
      gap: 20px;
      align-items: center;
      min-height: 0;
    }}

    .stage-fig {{
      width: 720px;
      height: 468px;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .fig-svg {{
      width: 100%;
      height: 100%;
      display: block;
    }}

    .fig-svg text {{
      font-family: 'Arial', sans-serif;
      font-weight: 400;
    }}

    .stage-code {{
      height: 468px;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }}

    /* Pure-White Editorial Code Card */
    .code-card {{
      background: var(--white);
      border: 1.2px solid var(--border);
      border-radius: 10px;
      overflow: hidden;
      box-shadow: 0 2px 10px rgba(31, 78, 121, 0.035);
      display: flex;
      flex-direction: column;
    }}

    .code-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 16px;
      border-bottom: 1px solid var(--border);
      background: var(--white);
    }}

    .code-title {{
      font-size: 14px;
      letter-spacing: 0.01em;
    }}

    .code-badge {{
      font-size: 10.5px;
      letter-spacing: 0.08em;
      padding: 2px 8px;
      border-radius: 4px;
      border: 1px solid var(--navy);
      background: var(--white);
    }}

    .code-body {{
      padding: 14px 16px;
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 13.5px;
      line-height: 1.56;
      color: var(--ink);
      background: var(--white);
      white-space: pre;
      overflow-x: auto;
    }}

    .tok-kw  {{ color: var(--navy); }}
    .tok-bi  {{ color: var(--navy-mid); }}
    .tok-st  {{ color: var(--coral); }}
    .tok-num {{ color: var(--coral); }}
    .tok-cm  {{ color: #7A8699; }}

    .code-out {{
      border-top: 1px dashed var(--border);
      padding: 11px 16px 13px 16px;
      background: var(--white);
    }}

    .code-out-label {{
      font-size: 10px;
      letter-spacing: 0.1em;
      color: var(--muted);
      margin-bottom: 5px;
    }}

    .code-out pre {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 12.8px;
      line-height: 1.48;
      color: var(--navy);
      white-space: pre-wrap;
    }}

    .code-out.is-err .code-out-label,
    .code-out.is-err pre {{
      color: var(--coral);
    }}

    /* ── 4-Card Grid (Roadmap & Summary) ─────────────────────────────────── */
    .grid-4 {{
      flex: 1;
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 20px;
      align-items: stretch;
      padding: 16px 0 18px 0;
    }}

    .sum-grid {{
      padding: 8px 0 14px 0;
    }}

    .grid-card {{
      background: var(--white);
      border: 1.2px solid var(--border);
      border-radius: 11px;
      padding: 24px 22px;
      display: flex;
      flex-direction: column;
    }}

    .sum-card {{
      padding: 20px 20px;
    }}

    .card-tag {{
      font-size: 11.5px;
      letter-spacing: 0.08em;
      color: var(--muted);
      margin-bottom: 10px;
    }}

    .card-heading {{
      font-size: 20px;
      margin-bottom: 14px;
    }}

    .card-rule {{
      height: 1px;
      background: var(--border);
      margin-bottom: 16px;
    }}

    .card-list {{
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 13px;
      font-size: 14.5px;
      color: var(--ink);
      line-height: 1.42;
    }}

    .card-list li::before {{
      content: "· ";
      color: var(--muted);
    }}

    /* Next Lecture Bar */
    .next-bar {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 16px;
      padding: 13px 22px;
      border: 1.2px solid var(--navy);
      border-radius: 9px;
      background: var(--white);
      margin-bottom: 14px;
    }}

    .next-tag {{
      font-size: 13px;
      letter-spacing: 0.08em;
      color: var(--navy);
    }}

    .next-text {{
      font-size: 15px;
      color: var(--ink);
    }}

    /* ── Bottom Takeaway Bar (Click-to-Reveal) ───────────────────────────── */
    .takeaway {{
      flex-shrink: 0;
      padding-top: 10px;
      padding-bottom: 14px;
    }}

    .takeaway-rule {{
      height: 1px;
      background: var(--border);
      margin-bottom: 11px;
    }}

    .takeaway-text {{
      font-size: 15.5px;
      color: #000000;
      line-height: 1.4;
      padding-right: 68px;
    }}

    .tk-label {{
      font-size: 13.5px;
      letter-spacing: 0.06em;
      color: var(--navy);
    }}

    /* Click-to-reveal transitions */
    [data-step] {{
      transition: opacity 0.32s ease, transform 0.32s ease;
    }}
    [data-step].is-hidden {{
      opacity: 0;
      transform: translateY(6px);
      pointer-events: none;
    }}

    /* ── Minimal Bottom Control Bar ──────────────────────────────────────── */
    .controls {{
      position: fixed;
      left: 50%;
      bottom: 10px;
      transform: translateX(-50%);
      display: flex;
      align-items: center;
      gap: 10px;
      background: var(--white);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 5px 14px;
      box-shadow: 0 4px 16px rgba(31, 78, 121, 0.08);
      z-index: 20;
      font-size: 12.5px;
      color: var(--muted);
    }}

    .controls button {{
      background: var(--white);
      border: 1px solid var(--border);
      color: var(--ink);
      border-radius: 999px;
      padding: 3px 11px;
      font-family: 'Arial', sans-serif;
      font-size: 12px;
      cursor: pointer;
    }}

    .controls button:hover {{
      border-color: var(--navy);
      color: var(--navy);
    }}

    .controls button.is-on {{
      border-color: var(--navy);
      color: var(--navy);
      background: var(--navy-tint);
    }}

    .prog-track {{
      width: 110px;
      height: 4px;
      background: #E2E8F0;
      border-radius: 999px;
      overflow: hidden;
    }}

    .prog-fill {{
      height: 100%;
      background: var(--navy);
      width: 0%;
      transition: width 0.25s ease;
    }}

    /* ── Chinese Speaker Notes Drawer (Press N) ──────────────────────────── */
    .notes-drawer {{
      position: fixed;
      left: 50%;
      bottom: 54px;
      transform: translateX(-50%);
      width: min(920px, 92vw);
      background: var(--white);
      border: 1.2px solid var(--navy);
      border-radius: 10px;
      padding: 16px 22px;
      box-shadow: 0 12px 32px rgba(31, 78, 121, 0.14);
      z-index: 25;
      display: none;
    }}

    .notes-drawer.is-open {{ display: block; }}

    .notes-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
      padding-bottom: 6px;
      border-bottom: 1px solid var(--border);
      font-size: 12px;
      color: var(--navy);
      letter-spacing: 0.06em;
    }}

    .notes-body {{
      font-family: 'Microsoft YaHei', 'PingFang SC', 'Arial', sans-serif;
      font-size: 14.5px;
      line-height: 1.68;
      color: var(--ink);
    }}

    /* ── Overview Grid Modal (Press G) ───────────────────────────────────── */
    .grid-modal {{
      position: fixed;
      inset: 0;
      background: rgba(243, 245, 248, 0.96);
      z-index: 30;
      display: none;
      padding: 32px 48px;
      overflow-y: auto;
    }}

    .grid-modal.is-open {{ display: block; }}

    .grid-modal-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      font-size: 18px;
      color: var(--navy);
    }}

    .thumb-list {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
      gap: 14px;
    }}

    .thumb-item {{
      background: var(--white);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px 16px;
      cursor: pointer;
    }}

    .thumb-item:hover, .thumb-item.is-cur {{
      border-color: var(--navy);
    }}

    .thumb-num {{
      font-size: 11px;
      color: var(--muted);
      margin-bottom: 4px;
    }}

    .thumb-title {{
      font-size: 14px;
      color: var(--ink);
    }}

    @media print {{
      body {{ background: #fff; overflow: visible; }}
      .controls, .notes-drawer, .grid-modal {{ display: none !important; }}
      .deck-viewport {{ position: static; padding: 0; display: block; }}
      .deck-stage {{ width: auto; height: auto; transform: none !important; box-shadow: none; }}
      .slide {{ position: relative; opacity: 1 !important; page-break-after: always; }}
      [data-step].is-hidden {{ opacity: 1 !important; transform: none !important; }}
    }}
  </style>
</head>
<body>
  <div class="deck-viewport">
    <div class="deck-stage" id="stage">
      {slides_html}
    </div>
  </div>

  <div class="notes-drawer" id="notesDrawer">
    <div class="notes-head">
      <span id="notesTitle">SPEAKER NOTES (中文讲稿)</span>
      <span style="cursor:pointer;" onclick="toggleNotes()">ESC / N 关闭</span>
    </div>
    <div class="notes-body" id="notesBody"></div>
  </div>

  <div class="grid-modal" id="gridModal">
    <div class="grid-modal-head">
      <span>Slide Overview · 01b Python Crash Course</span>
      <button onclick="toggleGrid()" style="padding:5px 14px;border:1px solid var(--border);border-radius:6px;background:#fff;cursor:pointer;">Close (G)</button>
    </div>
    <div class="thumb-list" id="thumbList"></div>
  </div>

  <div class="controls">
    <button onclick="prev()">← Prev</button>
    <span id="counter">1 / 19</span>
    <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
    <button onclick="next()">Next →</button>
    <button id="btnNotes" onclick="toggleNotes()">Notes (N)</button>
    <button onclick="toggleGrid()">Grid (G)</button>
    <button onclick="revealAllCurrent()">Show All</button>
  </div>

  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    const stage = document.getElementById('stage');
    const counter = document.getElementById('counter');
    const progFill = document.getElementById('progFill');
    const notesDrawer = document.getElementById('notesDrawer');
    const notesBody = document.getElementById('notesBody');
    const notesTitle = document.getElementById('notesTitle');
    const btnNotes = document.getElementById('btnNotes');
    const gridModal = document.getElementById('gridModal');
    const thumbList = document.getElementById('thumbList');

    let cur = 0;
    let step = 0;
    const params = new URLSearchParams(location.search);
    const showAllMode = params.get('all') === '1';

    function scaleStage() {{
      const vw = window.innerWidth - 32;
      const vh = window.innerHeight - 68;
      const s = Math.min(vw / 1280, vh / 720, 1.35);
      stage.style.transform = `scale(${{s}})`;
    }}
    window.addEventListener('resize', scaleStage);
    scaleStage();

    function getMaxStep(slide) {{
      const els = Array.from(slide.querySelectorAll('[data-step]'));
      return els.reduce((m, el) => Math.max(m, parseInt(el.dataset.step || '0', 10)), 0);
    }}

    function applySteps(slide, s) {{
      slide.querySelectorAll('[data-step]').forEach(el => {{
        const req = parseInt(el.dataset.step || '0', 10);
        el.classList.toggle('is-hidden', !showAllMode && req > s);
      }});
    }}

    function go(idx, revealAll = false) {{
      cur = Math.max(0, Math.min(slides.length - 1, idx));
      slides.forEach((sl, i) => sl.classList.toggle('is-active', i === cur));
      const maxS = getMaxStep(slides[cur]);
      step = (revealAll || showAllMode) ? maxS : 0;
      applySteps(slides[cur], step);
      counter.textContent = `${{cur + 1}} / ${{slides.length}}`;
      progFill.style.width = `${{((cur + 1) / slides.length) * 100}}%`;
      notesTitle.textContent = `SPEAKER NOTES · Slide ${{cur + 1}} — ${{slides[cur].dataset.title || ''}}`;
      notesBody.textContent = slides[cur].dataset.notes || '';
      location.hash = `#${{cur + 1}}`;
      renderGrid();
    }}

    function next() {{
      const maxS = getMaxStep(slides[cur]);
      if (step < maxS) {{
        step++;
        applySteps(slides[cur], step);
      }} else if (cur < slides.length - 1) {{
        go(cur + 1, false);
      }}
    }}

    function prev() {{
      if (step > 0) {{
        step--;
        applySteps(slides[cur], step);
      }} else if (cur > 0) {{
        go(cur - 1, true);
      }}
    }}

    function revealAllCurrent() {{
      step = getMaxStep(slides[cur]);
      applySteps(slides[cur], step);
    }}

    function toggleNotes() {{
      notesDrawer.classList.toggle('is-open');
      btnNotes.classList.toggle('is-on', notesDrawer.classList.contains('is-open'));
    }}

    function renderGrid() {{
      thumbList.innerHTML = slides.map((sl, i) => `
        <div class="thumb-item ${{i === cur ? 'is-cur' : ''}}" onclick="go(${{i}}, true); toggleGrid();">
          <div class="thumb-num">SLIDE ${{String(i + 1).padStart(2, '0')}}</div>
          <div class="thumb-title">${{sl.dataset.title || ''}}</div>
        </div>
      `).join('');
    }}

    function toggleGrid() {{
      gridModal.classList.toggle('is-open');
    }}

    document.addEventListener('keydown', e => {{
      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {{ e.preventDefault(); next(); }}
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); prev(); }}
      else if (e.key === 'n' || e.key === 'N') {{ toggleNotes(); }}
      else if (e.key === 'g' || e.key === 'G') {{ toggleGrid(); }}
      else if (e.key === 'Escape') {{
        notesDrawer.classList.remove('is-open');
        btnNotes.classList.remove('is-on');
        gridModal.classList.remove('is-open');
      }}
    }});

    // Initial slide from hash (#5) or query (?slide=5)
    const initFromQuery = parseInt(params.get('slide') || '', 10);
    const initFromHash = parseInt(location.hash.replace('#', ''), 10);
    const startIdx = !isNaN(initFromQuery) ? initFromQuery - 1 : (!isNaN(initFromHash) ? initFromHash - 1 : 0);
    go(startIdx, showAllMode);
    if (!showAllMode) {{
      requestAnimationFrame(() => document.body.classList.add('transitions-ready'));
    }}
  </script>
</body>
</html>'''


if __name__ == "__main__":
    html_text = build_html()
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes)")
