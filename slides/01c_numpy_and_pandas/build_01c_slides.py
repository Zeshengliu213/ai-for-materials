#!/usr/bin/env python3
"""Build 01c · NumPy Arrays & Pandas DataFrames HTML Slide Deck (oe-course-slides style)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · NumPy Matrices"),
    (2, "02 · AqSolDB Audit"),
    (3, "03 · Selection & Filter"),
    (4, "04 · GroupBy & Export"),
]


# ── BESPOKE VECTOR FIGURES FOR 01C ───────────────────────────────────────────

def fig_04_1d_annealing() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 266, "1D Vectorized Broadcasting: °C  +  273.15  →  K",
                      "Scalar broadcast adds 273.15 to all 5 annealing temperatures simultaneously", NAVY))
    tc = ["25.0", "60.0", "100.0", "150.0", "200.0"]
    tk = ["298.15", "333.15", "373.15", "423.15", "473.15"]
    mask = [False, False, True, True, True]

    b.append(f'<text x="96" y="106" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">temp_c</text>')
    b.append(f'<text x="96" y="178" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">temp_k</text>')
    b.append(f'<text x="96" y="238" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">&gt; 350 K</text>')

    for i in range(5):
        x = 114 + i * 116
        # temp_c box
        b.append(f'<rect x="{x}" y="84" width="102" height="34" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+51}" y="106" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">{tc[i]}°C</text>')
        # +273.15 arrow
        b.append(f'<line x1="{x+51}" y1="119" x2="{x+51}" y2="150" stroke="{NAVY_MID}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
        if i == 2:
            b.append(f'<rect x="{x+60}" y="124" width="66" height="18" rx="4" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
            b.append(f'<text x="{x+93}" y="137" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">+273.15</text>')
        # temp_k box
        col = CORAL if mask[i] else BORDER
        fill = CORAL_TINT if mask[i] else WHITE
        b.append(f'<rect x="{x}" y="156" width="102" height="34" rx="6" fill="{fill}" fill-opacity="0.55" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+51}" y="178" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{tk[i]} K</text>')
        # Boolean mask badge
        mcol = CORAL if mask[i] else MUTED
        mtxt = "True ✓" if mask[i] else "False"
        b.append(f'<rect x="{x+14}" y="216" width="74" height="28" rx="14" fill="{WHITE}" stroke="{mcol}" stroke-width="1.1"/>')
        b.append(f'<text x="{x+51}" y="234" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{mcol}">{mtxt}</text>')

    # Bottom Card: Filtered Result + Stats
    b.append(svg_card(12, 290, 696, 166, "Boolean Masking & Instant Array Statistics", None, CORAL))
    b.append(f'<rect x="34" y="352" width="380" height="84" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="224" y="378" text-anchor="middle" font-size="12" fill="{CORAL}">temp_k[temp_k &gt; 350]</text>')
    b.append(f'<text x="224" y="408" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{INK}">[373.15,  423.15,  473.15]</text>')
    b.append(f'<text x="224" y="426" text-anchor="middle" font-size="11" fill="{MUTED}">Selects only True positions in 1 expression</text>')

    b.append(f'<rect x="434" y="352" width="252" height="84" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="560" y="378" text-anchor="middle" font-size="12" fill="{NAVY}">Built-in Aggregations</text>')
    b.append(f'<text x="560" y="404" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">.mean() = 380.15 K</text>')
    b.append(f'<text x="560" y="424" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{MUTED}">.std()  =  62.42 K</text>')
    return svg_wrap("\n".join(b))


def fig_05_2d_matrix() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "2D Feature Matrix X_acenes — shape = (5 samples, 3 features)",
                      "Rows = molecules (axis 0) · Columns = descriptors (axis 1)", NAVY))

    headers = ["col 0: n_rings", "col 1: MolWt", "col 2: Gap (eV)"]
    rows = [
        ("row 0 · benzene",     ["1", "78.11",  "4.90"]),
        ("row 1 · naphthalene", ["2", "128.17", "3.95"]),
        ("row 2 · anthracene",  ["3", "178.23", "3.26"]),
        ("row 3 · tetracene",   ["4", "228.29", "2.61"]),
        ("row 4 · pentacene",   ["5", "278.35", "2.12"]),
    ]

    x0, y0, cw, ch = 190, 108, 152, 42
    # Highlight slice X[:3, :2] (Navy tint border)
    b.append(f'<rect x="{x0-4}" y="{y0-4}" width="{cw*2+8}" height="{ch*3+8}" rx="8" fill="{NAVY_TINT}" fill-opacity="0.38" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{x0+cw}" y="{y0-12}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">X[:3, :2]  (3×2 block)</text>')

    # Highlight col 2 X[:, 2] (Coral tint border)
    b.append(f'<rect x="{x0+cw*2+6}" y="{y0-4}" width="{cw-2}" height="{ch*5+8}" rx="8" fill="{CORAL_TINT}" fill-opacity="0.48" stroke="{CORAL}" stroke-width="1.6"/>')
    b.append(f'<text x="{x0+cw*2+cw/2+5}" y="{y0-12}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">X[:, 2]  (all gaps)</text>')

    # Column headers inside top
    for j, hd in enumerate(headers):
        cx = x0 + j * cw + cw / 2 + (5 if j == 2 else 0)
        b.append(f'<text x="{cx}" y="{y0-30}" text-anchor="middle" font-size="11.5" fill="{MUTED}">{hd}</text>')

    # Matrix cells
    for i, (rname, vals) in enumerate(rows):
        ry = y0 + i * ch
        b.append(f'<text x="{x0-14}" y="{ry+26}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{rname}</text>')
        for j, v in enumerate(vals):
            cx = x0 + j * cw + (8 if j == 2 else 0)
            b.append(f'<rect x="{cx+4}" y="{ry+4}" width="{cw-12}" height="{ch-8}" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
            vcol = CORAL if j == 2 else (NAVY if i < 3 else INK)
            b.append(f'<text x="{cx+cw/2-2}" y="{ry+26}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{vcol}">{v}</text>')

    # axis=0 arrows downward to column means
    means = ["3.00", "178.23", "3.37"]
    my = y0 + 5 * ch + 44
    b.append(f'<text x="{x0-14}" y="{my+24}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">mean(axis=0)</text>')
    for j, mval in enumerate(means):
        cx = x0 + j * cw + cw / 2 + (5 if j == 2 else 0)
        b.append(f'<line x1="{cx}" y1="{y0+5*ch+8}" x2="{cx}" y2="{my-4}" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
        b.append(f'<rect x="{cx-64}" y="{my}" width="128" height="36" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
        b.append(f'<text x="{cx}" y="{my+23}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">{mval}</text>')

    b.append(f'<text x="360" y="438" text-anchor="middle" font-size="12" fill="{MUTED}">axis=0 collapses rows (gives 1 mean per feature column) — the exact shape sklearn expects</text>')
    return svg_wrap("\n".join(b))


def fig_07_aqsoldb_audit() -> str:
    b = []
    # Top flow: CSV -> DataFrame
    b.append(svg_card(12, 8, 696, 152, "Loading Real Materials Data: AqSolDB (solubility.csv)", None, NAVY))
    b.append(f'<rect x="34" y="64" width="176" height="74" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="122" y="92" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">solubility.csv</text>')
    b.append(f'<text x="122" y="114" text-anchor="middle" font-size="11.5" fill="{MUTED}">2.2 MB · comma-sep</text>')
    b.append(f'<line x1="212" y1="101" x2="294" y2="101" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="253" y="91" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">pd.read_csv()</text>')

    b.append(f'<rect x="300" y="64" width="386" height="74" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="493" y="88" text-anchor="middle" font-size="13.5" fill="{NAVY}">df  (pandas.DataFrame)</text>')
    b.append(f'<text x="493" y="110" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">9,482 compounds  ×  20 descriptor columns</text>')
    b.append(f'<text x="493" y="128" text-anchor="middle" font-size="11" fill="{MUTED}">Name · SMILES · Solubility (logS) · MolWt · MolLogP · NumAromaticRings ...</text>')

    # Bottom 3 Audit Cards
    audits = [
        ("STEP 1", "df.head()", "Preview first 5 rows", ["Inspect string formats", "Verify units & SMILES", "Spot salt counterions"], NAVY),
        ("STEP 2", "df.shape & .columns", "Check dimensions", ["shape → (9482, 20)", "No () on attributes!", "Verify exact col names"], CORAL),
        ("STEP 3", "df.describe()", "Summary statistics", ["logS: −2.88 ± 2.37", "MolWt: 266.6 ± 184.9", "MolLogP: 1.97 mean"], NAVY),
    ]
    for i, (st, cmd, sub, pts, col) in enumerate(audits):
        x = 12 + i * 236
        b.append(svg_card(x, 178, 224, 278, cmd, sub, col))
        b.append(f'<rect x="{x+76}" y="244" width="72" height="22" rx="11" fill="{WHITE}" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="{x+112}" y="259" text-anchor="middle" font-size="10.5" fill="{col}">{st}</text>')
        for j, pt in enumerate(pts):
            b.append(f'<text x="{x+22}" y="{304 + j*42}" font-size="12.5" fill="{INK}">· {pt}</text>')
    return svg_wrap("\n".join(b))


def fig_09_selection_counts() -> str:
    b = []
    # Top Card: Quantitative Horizontal Bar Chart of NumAromaticRings.value_counts()
    b.append(svg_card(12, 8, 696, 266, 'Real AqSolDB Distribution: df["NumAromaticRings"].value_counts()',
                      "Counts of compounds by aromatic ring count (N = 9,482 total)", NAVY))
    bars = [
        ("0 rings", 3927, NAVY),
        ("1 ring",  2635, NAVY),
        ("2 rings", 2087, NAVY_MID),
        ("3 rings",  472, CORAL),
        ("4 rings",  179, CORAL),
    ]
    max_v = 3927
    for i, (lbl, val, col) in enumerate(bars):
        y = 78 + i * 36
        bw = (val / max_v) * 465
        b.append(f'<text x="114" y="{y+18}" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="128" y="{y+2}" width="{bw:.1f}" height="22" rx="4" fill="{col}" opacity="0.82"/>')
        b.append(f'<text x="{138+bw:.1f}" y="{y+18}" font-size="12" font-family="Consolas, monospace" fill="{col}">{val:,}</text>')

    # Bottom 2 cards: Column vs Row selection syntax
    b.append(svg_card(12, 290, 340, 166, "Selecting Columns", "Single bracket vs. Double bracket", NAVY))
    b.append(f'<rect x="30" y="358" width="304" height="36" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="182" y="381" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">df["Solubility"]  → 1D Series</text>')
    b.append(f'<rect x="30" y="404" width="304" height="36" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="427" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">df[["Name","MolWt"]] → 2D DataFrame</text>')

    b.append(svg_card(368, 290, 340, 166, "Positional Row Slice: df.iloc[0:3]", "Same half-open [a:b) rule as Python lists", CORAL))
    for i, rlbl in enumerate(["row 0 ✓", "row 1 ✓", "row 2 ✓", "row 3 ✗"]):
        rx = 388 + i * 76
        active = i < 3
        col = CORAL if active else BORDER
        fill = CORAL_TINT if active else WHITE
        b.append(f'<rect x="{rx}" y="366" width="68" height="44" rx="6" fill="{fill}" fill-opacity="0.55" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{rx+34}" y="393" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col if active else MUTED}">{rlbl}</text>')
    b.append(f'<text x="538" y="438" text-anchor="middle" font-size="11.5" fill="{MUTED}">iloc[0:3] returns rows 0, 1, 2 (excludes 3)</text>')
    return svg_wrap("\n".join(b))


def fig_10_pah_filter() -> str:
    b = []
    # Top Card: Multi-condition Screening Funnel + RDKit Pyrene
    b.append(svg_card(12, 8, 696, 302, "Multi-Condition Boolean Screening: Isolating Pure PAHs",
                      "AqSolDB (N = 9,482)  →  Polycyclic Aromatic Hydrocarbons (N = 65)", NAVY))

    # Funnel steps on left
    steps = [
        ("Full AqSolDB Dataset", "9,482 compounds", 340, NAVY),
        ("NumAromaticRings >= 3", "≥ 3 fused/aromatic rings", 270, NAVY_MID),
        ("&  NumHeteroatoms == 0", "Pure C & H only (no O, N, S, Cl)", 210, CORAL),
        ("Matched PAH Subset", "65 compounds (e.g. pyrene)", 170, CORAL),
    ]
    for i, (t1, t2, w, col) in enumerate(steps):
        y = 74 + i * 56
        x = 210 - w / 2
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{w}" height="42" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="210" y="{y+18}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{t1}</text>')
        b.append(f'<text x="210" y="{y+34}" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
        if i < 3:
            b.append(f'<line x1="210" y1="{y+42}" x2="210" y2="{y+55}" stroke="{col}" stroke-width="1.3" marker-end="url(#aSlate)"/>')

    # RDKit Pyrene card on right inside top card
    b.append(f'<rect x="424" y="76" width="260" height="214" rx="9" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="554" y="100" text-anchor="middle" font-size="12.5" fill="{CORAL}">Matched Example: Pyrene</text>')
    b.append(rdkit_svg_group("c1cc2ccc3cccc4ccc(c1)c2c34", 464, 108, 180, 128, bond_len=21, stroke_color=NAVY))
    b.append(f'<text x="554" y="256" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Rings = 4 · Heteroatoms = 0</text>')
    b.append(f'<text x="554" y="276" text-anchor="middle" font-size="11.5" fill="{CORAL}">Row 105 · Highly hydrophobic PAH</text>')

    # Bottom Card: Pandas Boolean Syntax Guardrail
    b.append(svg_card(12, 326, 696, 130, "Pandas Boolean Guardrail: Never Use Python 'and' / 'or' on Series!", None, CORAL))
    b.append(f'<rect x="34" y="382" width="306" height="54" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="187" y="405" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">✗ df[cond1 and cond2]</text>')
    b.append(f'<text x="187" y="425" text-anchor="middle" font-size="11" fill="{MUTED}">Raises ValueError (ambiguous truth)</text>')

    b.append(f'<rect x="366" y="382" width="320" height="54" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="526" y="405" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">✓ df[(cond1) &amp; (cond2)]</text>')
    b.append(f'<text x="526" y="425" text-anchor="middle" font-size="11" fill="{MUTED}">Use &amp; (and), | (or), ~ (not) + parentheses</text>')
    return svg_wrap("\n".join(b))


def fig_12_sort_logscale() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 224, "Derived Column: Converting logS to Molar Concentration (mol/L)",
                      'df["Solubility_molL"] = 10 ** df["Solubility"]  spans 15 orders of magnitude', NAVY))
    # Log-scale axis from logS = -14 to +1
    x0, x1, y_ax = 56, 664, 140
    b.append(f'<line x1="{x0}" y1="{y_ax}" x2="{x1}" y2="{y_ax}" stroke="{INK}" stroke-width="1.5"/>')
    ticks = [(-14, "10⁻¹⁴", CORAL), (-10, "10⁻¹⁰", CORAL), (-6, "10⁻⁶", NAVY_MID), (-3, "10⁻³", NAVY), (0, "1 mol/L", NAVY)]
    for val, lbl, col in ticks:
        px = x0 + ((val + 14) / 15.0) * (x1 - x0)
        b.append(f'<line x1="{px:.1f}" y1="{y_ax-6}" x2="{px:.1f}" y2="{y_ax+6}" stroke="{col}" stroke-width="1.5"/>')
        b.append(f'<text x="{px:.1f}" y="{y_ax+24}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">logS={val}</text>')
        b.append(f'<text x="{px:.1f}" y="{y_ax+42}" text-anchor="middle" font-size="11" fill="{MUTED}">{lbl}</text>')
    # Markers for mean (-2.88) and Dechlorane Plus (-13.17)
    px_mean = x0 + ((-2.88 + 14) / 15.0) * (x1 - x0)
    b.append(f'<circle cx="{px_mean:.1f}" cy="{y_ax}" r="6" fill="{NAVY}"/>')
    b.append(f'<text x="{px_mean:.1f}" y="{y_ax-16}" text-anchor="middle" font-size="11.5" fill="{NAVY}">Dataset mean (−2.88)</text>')
    px_min = x0 + ((-13.17 + 14) / 15.0) * (x1 - x0)
    b.append(f'<circle cx="{px_min:.1f}" cy="{y_ax}" r="6" fill="{CORAL}"/>')
    b.append(f'<text x="{px_min+62:.1f}" y="{y_ax-16}" text-anchor="middle" font-size="11.5" fill="{CORAL}">Dechlorane Plus (−13.17)</text>')

    # Bottom Card: sort_values top-3 most insoluble
    b.append(svg_card(12, 248, 696, 208, 'df.sort_values("Solubility").head(3) — Least Water-Soluble Compounds', None, CORAL))
    rows = [
        ("1", "Dechlorane Plus (C₁₈H₁₂Cl₁₂)", "−13.17", "6.73 × 10⁻¹⁴ mol/L"),
        ("2", "Octachlorodibenzo-p-dioxin",   "−12.06", "8.70 × 10⁻¹³ mol/L"),
        ("3", "Copper(II) oleate",            "−12.00", "1.00 × 10⁻¹² mol/L"),
    ]
    for i, (rk, nm, ls, mol) in enumerate(rows):
        y = 306 + i * 46
        b.append(f'<rect x="32" y="{y}" width="656" height="36" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="54" y="{y+23}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">#{rk}</text>')
        b.append(f'<text x="84" y="{y+23}" font-size="12.5" fill="{INK}">{nm}</text>')
        b.append(f'<text x="488" y="{y+23}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">logS = {ls}</text>')
        b.append(f'<text x="672" y="{y+23}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">{mol}</text>')
    return svg_wrap("\n".join(b))


def fig_13_groupby_chart() -> str:
    """Real AqSolDB groupby chart: NumAromaticRings (0..4) vs Mean logS."""
    b = []
    b.append(svg_card(12, 8, 696, 448, "Real AqSolDB Trend: More Aromatic Rings → Lower Solubility",
                      'df.groupby("NumAromaticRings")["Solubility"].agg(["count", "mean", "std"])', NAVY))

    # Plot area: y from 0 down to -6.0 (inverted downward bars from 0 line!)
    ox, oy_top, pw, ph = 94, 102, 574, 276
    # Zero line at top
    b.append(f'<line x1="{ox}" y1="{oy_top}" x2="{ox+pw}" y2="{oy_top}" stroke="{INK}" stroke-width="1.4"/>')
    b.append(f'<line x1="{ox}" y1="{oy_top}" x2="{ox}" y2="{oy_top+ph}" stroke="{INK}" stroke-width="1.2"/>')

    def y_of(logs): return oy_top + (abs(logs) / 6.0) * ph

    for tick in [0, -1, -2, -3, -4, -5, -6]:
        yt = y_of(tick)
        if tick != 0:
            b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.8" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{yt+4:.1f}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{tick}</text>')

    data = [
        (0, -2.10, 3927, NAVY_MID),
        (1, -2.50, 2635, NAVY_MID),
        (2, -4.16, 2087, NAVY),
        (3, -4.46,  472, CORAL),
        (4, -5.04,  179, CORAL),
    ]
    pts = []
    for i, (rings, mean_v, cnt, col) in enumerate(data):
        cx = ox + 64 + i * 112
        yb = y_of(mean_v)
        bh = yb - oy_top
        b.append(f'<rect x="{cx-28}" y="{oy_top}" width="56" height="{bh:.1f}" rx="4" fill="{col}" fill-opacity="0.22" stroke="{col}" stroke-width="1.4"/>')
        b.append(f'<text x="{cx}" y="{yb+18:.1f}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{mean_v:.2f}</text>')
        b.append(f'<text x="{cx}" y="{oy_top-12}" text-anchor="middle" font-size="12" fill="{INK}">{rings} rings</text>')
        b.append(f'<text x="{cx}" y="{oy_top+bh/2+4:.1f}" text-anchor="middle" font-size="10.5" fill="{MUTED}">n={cnt:,}</text>')
        pts.append(f"{cx},{yb:.1f}")

    # Monotonic trend polyline
    b.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{CORAL}" stroke-width="2.0"/>')
    for i, (rings, mean_v, _, col) in enumerate(data):
        cx = ox + 64 + i * 112
        yb = y_of(mean_v)
        b.append(f'<circle cx="{cx}" cy="{yb:.1f}" r="5" fill="{WHITE}" stroke="{CORAL}" stroke-width="2"/>')

    b.append(f'<text x="44" y="{oy_top+ph/2}" text-anchor="middle" font-size="12" fill="{MUTED}" transform="rotate(-90 44 {oy_top+ph/2})">Mean logS (log mol/L)</text>')
    b.append(f'<text x="380" y="432" text-anchor="middle" font-size="12" fill="{CORAL}">Stronger π–π stacking &amp; larger hydrophobic surface → ~1,000× lower solubility from 0 to 4 rings</text>')
    return svg_wrap("\n".join(b))


def fig_14_nan_export() -> str:
    b = []
    # Top Card: NaN detection & dropna()
    b.append(svg_card(12, 8, 696, 266, "Handling Missing Experimental Data: isna().sum() → dropna()", None, NAVY))

    # Left mini-table (with NaN)
    b.append(f'<rect x="34" y="68" width="234" height="184" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="151" y="92" text-anchor="middle" font-size="12" fill="{NAVY}">Raw exp_df (4 rows)</text>')
    b.append(f'<line x1="34" y1="102" x2="268" y2="102" stroke="{BORDER}" stroke-width="1"/>')
    raw_rows = [("0", "pentacene", "1.5", INK), ("1", "rubrene", "8.0", INK), ("2", "C8-BTBT", "NaN", CORAL), ("3", "P3HT", "0.1", INK)]
    for i, (idx, sm, mv, col) in enumerate(raw_rows):
        y = 124 + i * 32
        if mv == "NaN":
            b.append(f'<rect x="42" y="{y-16}" width="218" height="26" rx="4" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1"/>')
        b.append(f'<text x="56" y="{y}" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{idx}</text>')
        b.append(f'<text x="86" y="{y}" font-size="12" font-family="Consolas, monospace" fill="{col}">{sm}</text>')
        b.append(f'<text x="248" y="{y}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{col}">{mv}</text>')

    # Arrow -> dropna()
    b.append(f'<line x1="274" y1="160" x2="368" y2="160" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="321" y="148" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">.dropna()</text>')
    b.append(f'<text x="321" y="180" text-anchor="middle" font-size="10.5" fill="{MUTED}">removes NaN row</text>')

    # Right mini-table (clean)
    b.append(f'<rect x="376" y="84" width="308" height="154" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="530" y="108" text-anchor="middle" font-size="12" fill="{NAVY}">clean_exp (3 rows · ML-ready)</text>')
    b.append(f'<line x1="376" y1="118" x2="684" y2="118" stroke="{BORDER}" stroke-width="1"/>')
    clean_rows = [("0", "pentacene", "1.5 cm²/Vs"), ("1", "rubrene", "8.0 cm²/Vs"), ("3", "P3HT", "0.1 cm²/Vs")]
    for i, (idx, sm, mv) in enumerate(clean_rows):
        y = 144 + i * 32
        b.append(f'<text x="402" y="{y}" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{idx}</text>')
        b.append(f'<text x="434" y="{y}" font-size="12" font-family="Consolas, monospace" fill="{INK}">{sm}</text>')
        b.append(f'<text x="662" y="{y}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">{mv}</text>')

    # Bottom Card: Clean CSV Export (index=False)
    b.append(svg_card(12, 290, 696, 166, 'Clean Export: pah.to_csv("pah_subset.csv", index=False)', None, CORAL))
    b.append(f'<rect x="34" y="352" width="306" height="82" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="187" y="378" text-anchor="middle" font-size="12" fill="{CORAL}">Without index=False (Default)</text>')
    b.append(f'<text x="187" y="406" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Unnamed: 0, Name, Solubility</text>')
    b.append(f'<text x="187" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Adds unwanted extra index column!</text>')

    b.append(f'<rect x="366" y="352" width="320" height="82" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="526" y="378" text-anchor="middle" font-size="12" fill="{NAVY}">With index=False (Best Practice ✓)</text>')
    b.append(f'<text x="526" y="406" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Name, SMILES, Solubility, MolWt</text>')
    b.append(f'<text x="526" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Clean header ready for downstream ML</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 01C",
            "NumPy Arrays & Pandas DataFrames",
            "2D Feature Matrices & Auditing Real Solubility Data (AqSolDB, N = 9,482)",
            "Companion Notebook: 01c_numpy_and_pandas.ipynb",
            "欢迎进入 01c 节《NumPy 数组与 Pandas 表格速成》。从这一节开始，我们正式告别手工拼凑的小列表，进入二维特征矩阵和近万条真实化合物的 AqSolDB 水溶解度数据库实战。",
            total
        ),
        roadmap_slide(
            "Lecture 01c Roadmap: Matrices to Real Materials Tables",
            [
                ("PART 01", "NumPy Matrices", ["1D broadcasting (°C → K)", "Boolean masking", "2D shape (N, d) slicing", "axis=0 column means"], NAVY),
                ("PART 02", "AqSolDB Audit", ["list[dict] → DataFrame", "pd.read_csv() loading", "head(), shape, columns", "describe() sanity check"], CORAL),
                ("PART 03", "Selection & Filter", ["Series vs. DataFrame", "value_counts() breakdown", "iloc[0:3] row slices", "Multi-condition & PAHs"], NAVY),
                ("PART 04", "GroupBy & Export", ["Derived columns (10**logS)", "sort_values() extremes", "groupby() rings → logS", "NaN dropna & to_csv()"], CORAL),
            ],
            "GOAL",
            "Turn raw experimental CSV files into clean, audited feature matrices ready for plotting (01d) and machine learning (Module 02).",
            "01c 节分为四个部分：先掌握二维 NumPy 矩阵的行列切片与 axis=0 统计；接着用 Pandas 读入包含 9,482 个化合物的 AqSolDB 数据库并用三板斧摸清表结构；然后完成多条件多环芳烃筛选；最后用 groupby 验证物理规律并清理缺失值导出干净表格。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "NumPy 1D & 2D Feature Matrices",
            "Vectorized physics conversions and 2D (samples × features) slicing",
            "Broadcasting · boolean masks · X.shape · X[:3, :2] · X.mean(axis=0)",
            PARTS,
            "第一部分巩固 NumPy：用退火温度批量换算理解广播机制，并认识机器学习里最标准的二维特征矩阵 X（行是样本、列是特征）。",
            3, total
        ),
        split_slide(
            "1D Vectorization, Broadcasting & Boolean Masking",
            fig_04_1d_annealing(),
            code_panel(
                "01c · Annealing Temperature Conversion",
                '''import numpy as np

# 5 annealing temperatures (°C) -> Kelvin (K)
temp_c = np.array([25.0, 60.0, 100.0, 150.0, 200.0])
temp_k = temp_c + 273.15

print("K:", temp_k)
print("mean:", round(temp_k.mean(), 2),
      "| std:", round(temp_k.std(), 2))
print("> 350 K:", temp_k[temp_k > 350])''',
                '''K: [298.15 333.15 373.15 423.15 473.15]
mean: 380.15 | std: 62.42
> 350 K: [373.15 423.15 473.15]''',
                badge="CELL 04", accent=NAVY
            ),
            "BROADCASTING",
            "Adding a scalar (+ 273.15) broadcasts across every array element automatically; boolean masks filter values in one bracket.",
            "退火实验测了 5 个摄氏温度，写成 temp_c + 273.15 时 NumPy 会自动把标量 273.15 广播到每一个元素。方括号里直接塞条件 temp_k > 350 会生成布尔掩码，一行挑出高于 350 K 的所有实验点。",
            4, total
        ),
        split_slide(
            "2D Feature Matrix X: Shape, Slicing & axis=0",
            fig_05_2d_matrix(),
            code_panel(
                "01c · Acene Feature Matrix (5 × 3)",
                '''# 5 samples × 3 features [n_rings, MolWt, Gap]
X_acenes = np.array([
    [1,  78.11, 4.90],
    [2, 128.17, 3.95],
    [3, 178.23, 3.26],
    [4, 228.29, 2.61],
    [5, 278.35, 2.12],
])
print("shape:", X_acenes.shape)
print("top-left 3x2:\\n", X_acenes[:3, :2])
print("all gaps:", X_acenes[:, 2])
print("col means:", np.round(X_acenes.mean(axis=0), 2))''',
                '''shape: (5, 3)
top-left 3x2: [[1. 78.11], [2. 128.17], [3. 178.23]]
all gaps: [4.9  3.95 3.26 2.61 2.12]
col means: [  3.   178.23   3.37]''',
                badge="CELL 06", accent=NAVY
            ),
            "ML CONVENTION",
            "In scientific Python and scikit-learn, rows are always samples (axis=0) and columns are features (axis=1)—X[:, 2] extracts column 2.",
            "二维 NumPy 矩阵就是后续所有机器学习模型的标准输入 X：行代表样品（这里 5 个并苯分子），列代表特征（环数、分子量、带隙）。切片时逗号前选行、逗号后选列；求每列特征平均值一定要写 axis=0（竖着跨行压缩）。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "First Contact with AqSolDB (N = 9,482)",
            "Loading real aqueous solubility data and auditing it in three lines",
            "pd.DataFrame · pd.read_csv · df.head() · df.shape · df.describe()",
            PARTS,
            "第二部分正式请出 Pandas，读入真实水溶解度数据库 AqSolDB（9,482 个化合物 × 20 列），养成拿到陌生数据先用三招做体检的习惯。",
            6, total
        ),
        split_slide(
            "Loading CSV Data & The 3-Step Table Audit",
            fig_07_aqsoldb_audit(),
            code_panel(
                "01c · Reading & Auditing AqSolDB",
                '''import pandas as pd

df = pd.read_csv("data/solubility.csv")
print(f"Loaded {len(df)} compounds.")

# 3-step audit for any new dataset:
df.head(3)                 # 1. inspect rows
print("shape:", df.shape)  # 2. dimensions (no ())
print("cols:", list(df.columns[:5]))
df.describe().round(2)     # 3. numeric stats''',
                '''Loaded 9482 compounds.
shape: (9482, 20)
cols: ['Name', 'SMILES', 'Solubility', 'MolWt', 'MolLogP']
Solubility mean = -2.88, std = 2.37 | MolWt mean = 266.58''',
                badge="CELL 12–16", accent=NAVY
            ),
            "FIRST HABIT",
            "Never train a model blindly: always inspect head(), shape/columns, and describe() first to verify scale, units, and anomalies.",
            "读入任何新 CSV 表格后，永远先做三步体检：df.head() 看前几行长什么样、df.shape（不带括号的属性）看行数和列数、df.describe() 一眼扫清所有数值列的均值、标准差和极值。",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Selection, iloc & Boolean Filtering",
            "Extracting feature columns and screening candidate molecules",
            "df['col'] · df[['c1','c2']] · value_counts() · iloc[0:3] · (cond1) & (cond2)",
            PARTS,
            "第三部分学习如何像操作实验台一样精准切片表格：按列名取单列或多列、按位置取行、以及用多条件布尔筛选从近万个化合物里挑出 65 个纯多环芳烃。",
            8, total
        ),
        split_slide(
            "Column Selection, value_counts() & Positional iloc",
            fig_09_selection_counts(),
            code_panel(
                "01c · Columns, Counts & Row Slicing",
                '''# Multi-column selection -> DataFrame (double [[]])
df[["Name", "Solubility", "MolWt"]].head(3)

# Single column -> Series stats & value_counts()
print("Mean logS:", round(df["Solubility"].mean(), 2))
print(df["NumAromaticRings"].value_counts().head(5))

# Positional row slice (half-open: rows 0, 1, 2)
df.iloc[0:3]''',
                '''Mean logS: -2.88
NumAromaticRings:
  0.0 -> 3927 | 1.0 -> 2635 | 2.0 -> 2087
  3.0 ->  472 | 4.0 ->  179''',
                badge="CELL 20–23", accent=NAVY
            ),
            "INDEXING CLARITY",
            "Single brackets df['col'] return a 1D Series; double brackets df[['c1','c2']] return a 2D DataFrame; iloc[0:3] slices rows 0, 1, 2.",
            "在 Pandas 里，单层方括号取出单列是一维 Series，适合接 .mean() 或 .value_counts() 统计频次；双层方括号取出多列子表；按行号位置切行用 df.iloc[0:3]，同样遵守左闭右开铁律。",
            9, total
        ),
        split_slide(
            "Multi-Condition Boolean Filtering: Screening 65 PAHs",
            fig_10_pah_filter(),
            code_panel(
                "01c · Screening Pure PAHs from AqSolDB",
                '''# Single condition: highly soluble (logS > 0)
very_sol = df[df["Solubility"] > 0]
print("logS > 0 count:", len(very_sol))

# Multi-condition: >= 3 aromatic rings AND 0 heteroatoms
pah = df[
    (df["NumAromaticRings"] >= 3) &
    (df["NumHeteroatoms"] == 0)
]
print("Matched PAHs:", len(pah))
pah[["Name", "Solubility", "NumAromaticRings"]].head(3)''',
                '''logS > 0 count: 1005
Matched PAHs: 65
  104: 1,1':4',1''-terphenyl  (3 rings)
  105: pyrene                 (4 rings)''',
                badge="CELL 25", accent=CORAL
            ),
            "PANDAS OPERATORS",
            "Always combine Pandas boolean masks with & (and), | (or), ~ (not) and wrap every condition in parentheses (...).",
            "组合多条件筛选材料时，Pandas 里必须把 Python 的 and / or 换成位运算符 & 和 |，而且每个独立条件外面都要套上圆括号。这里我们一行从 9,482 个化合物里精准筛出了 65 个不含杂原子的纯多环芳烃（如芘 pyrene）。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "GroupBy, Missing Data & Clean Export",
            "Deriving physical columns, verifying structure–property trends, and exporting CSVs",
            "Derived column · sort_values() · groupby().agg() · isna() / dropna() · to_csv(index=False)",
            PARTS,
            "第四部分把数据清洗与科学洞察串起来：新增摩尔浓度列、按溶解度排序找极值、用 groupby 验证“芳香环越多越难溶”的化学直觉，最后处理缺失值并干净导出。",
            11, total
        ),
        split_slide(
            "Derived Columns & sort_values(): Finding Extremes",
            fig_12_sort_logscale(),
            code_panel(
                "01c · Molar Concentration & Sorting",
                '''# Vectorized new column: mol/L = 10^(logS)
df["Solubility_molL"] = 10 ** df["Solubility"]

# Sort ascending to inspect least soluble molecules
cols = ["Name", "MolWt", "Solubility", "Solubility_molL"]
df.sort_values("Solubility")[cols].head(3)''',
                '''5241  dechlorane plus      logS=-13.17  6.73e-14 mol/L
6691  octachlorodioxin     logS=-12.06  8.70e-13 mol/L
1288  copper(2+) oleate    logS=-12.00  1.00e-12 mol/L''',
                badge="CELL 29", accent=CORAL
            ),
            "FEATURE CREATION",
            "Assigning df['new_col'] = ... computes vectorized physical transforms across all 9,482 rows instantly—no loop required.",
            "给 DataFrame 新增计算列极其简单：直接写 df['Solubility_molL'] = 10 ** df['Solubility']，近万行瞬间算完。再用 sort_values('Solubility') 从低到高排序，立刻能揪出全库最难溶于水的极端疏水分子。",
            12, total
        ),
        split_slide(
            "GroupBy Statistics: Verifying Aromatic Ring Trends",
            fig_13_groupby_chart(),
            code_panel(
                "01c · Structure–Property Verification",
                '''# Group by aromatic ring count and aggregate logS
summary = (
    df.groupby("NumAromaticRings")["Solubility"]
      .agg(["count", "mean", "std"])
      .head(5)
      .round(2)
)
print(summary)''',
                '''                  count  mean   std
NumAromaticRings
0.0                3927 -2.10  2.35
1.0                2635 -2.50  1.60
2.0                2087 -4.16  2.25
3.0                 472 -4.46  2.17
4.0                 179 -5.04  2.93''',
                badge="CELL 31", accent=NAVY
            ),
            "CHEMICAL INSIGHT",
            "One line of groupby().agg() quantitatively confirms our physical intuition: adding 0 → 4 aromatic rings drops mean logS by ~3 orders of magnitude.",
            "groupby 是材料数据分析的利器：按芳香环数量分组后同时统计样本数、均值和标准差，只需一行代码，就从近万条真实数据里定量验证了“芳香环越多、π–π 堆积和疏水性越强、水溶解度呈数量级下降”的规律。",
            13, total
        ),
        split_slide(
            "Missing Values (NaN), dropna() & Clean CSV Export",
            fig_14_nan_export(),
            code_panel(
                "01c · Auditing NaNs & Exporting Subsets",
                '''exp_df = pd.DataFrame({
    "sample": ["pentacene", "rubrene", "C8-BTBT", "P3HT"],
    "mobility": [1.5, 8.0, None, 0.1],
})
print(exp_df.isna().sum())   # count NaNs per column

clean_exp = exp_df.dropna()  # drop incomplete rows

# Export without writing a redundant index column
pah.to_csv("pah_subset.csv", index=False)''',
                '''sample      0
mobility    1
-> clean_exp keeps 3 complete rows
Saved 65 records to pah_subset.csv''',
                badge="CELL 33–34", accent=CORAL
            ),
            "CLEAN PIPELINE",
            "Always check df.isna().sum() before ML training, and pass index=False to to_csv() to avoid polluting exported files with 'Unnamed: 0'.",
            "真实实验数据常有漏测（在 Pandas 里显示为 NaN），送进机器学习模型前必须先用 isna().sum() 查清缺失情况，再用 dropna() 清理或后续插补。导出子表时务必加上 index=False，避免下次读取时多出一列无用的 Unnamed: 0。",
            14, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 01c",
            [
                ("01 · NUMPY 2D", "Matrices & Axes", ["Broadcasting: temp_c + 273.15", "X.shape = (samples, features)", "X[:, 2] & X.mean(axis=0)"], NAVY),
                ("02 · AUDIT", "First Contact", ["pd.read_csv() → DataFrame", "head(), shape, describe()", "Verify scale & units early"], CORAL),
                ("03 · SCREENING", "Select & Filter", ["df['c'] vs df[['c1','c2']]", "iloc[0:3] half-open rows", "Combine masks with & and ()"], NAVY),
                ("04 · INSIGHT", "GroupBy & Export", ["Vectorized derived columns", "groupby().agg() verifies physics", "isna().sum() & index=False"], CORAL),
            ],
            "NEXT LECTURE · 01d",
            "01d_plotting_and_scipy.ipynb — Publication-Grade Matplotlib/Seaborn & SciPy Curve Fitting / XRD Peak Finding",
            "PRACTICE",
            "Complete Exercises 01c-1 through 01c-4 in the notebook before moving to scientific visualization in 01d.",
            "本节我们完成了从二维 NumPy 矩阵到真实 AqSolDB 表格审计、多条件筛选、分组统计与清洗导出的全流程。下一节 01d 我们将把这些数据画成发表级科研图表，并用 SciPy 做 Arrhenius 拟合、XRD 自动寻峰和光谱积分！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "01c · NumPy Arrays & Pandas DataFrames — AI for Materials Science",
        "Slide Overview · 01c NumPy & Pandas",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
