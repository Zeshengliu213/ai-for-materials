#!/usr/bin/env python3
"""Build 05b · Feature Engineering, Selection & SHAP HTML Slide Deck (oe-course-slides style)."""
import sys
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Descriptors & Filters"),
    (2, "02 · Ratios & MI"),
    (3, "03 · Selection & Leakage"),
    (4, "04 · Game Theory & SHAP"),
]


# ── BESPOKE VECTOR FIGURES FOR 05B ───────────────────────────────────────────

def fig_04_ro5_qed() -> str:
    b = []
    # Top Card: 4 benchmark molecules
    b.append(svg_card(12, 8, 696, 260, "Physicochemical Descriptors & Quantitative Drug-Likeness (QED)",
                      "RDKit descriptors + FractionCSP3 (sp3 saturation) + QED vs. Lipinski Ro5", NAVY))

    mols = [
        ("Paracetamol", "CC(=O)Nc1ccc(O)cc1",           "LogP=1.35 | TPSA=49.3", "Fsp3=0.12 | QED=0.595", NAVY, 24),
        ("Aspirin",     "CC(=O)Oc1ccccc1C(=O)O",         "LogP=1.31 | TPSA=63.6", "Fsp3=0.11 | QED=0.550", NAVY, 194),
        ("Ibuprofen",   "CC(C)Cc1ccc(C(C)C(=O)O)cc1",    "LogP=3.07 | TPSA=37.3", "Fsp3=0.46 | QED=0.822", NAVY, 364),
        ("Pentacene",   "c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", "LogP=6.30 | TPSA=0.0", "Fsp3=0.00 | QED=0.292", CORAL, 534),
    ]
    for nm, smi, l1, l2, col, x in mols:
        fill = CORAL_TINT if col == CORAL else WHITE
        b.append(f'<rect x="{x}" y="72" width="160" height="182" rx="8" fill="{fill}" fill-opacity="0.4" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+80}" y="92" text-anchor="middle" font-size="12.5" fill="{col}">{nm}</text>')
        b.append(rdkit_svg_group(smi, x + 10, 96, 140, 92, bond_len=15, stroke_color=col))
        b.append(f'<text x="{x+80}" y="210" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{l1}</text>')
        b.append(f'<text x="{x+80}" y="232" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{l2}</text>')

    # Bottom Card: Lipinski Ro5 & QED / SA bars
    b.append(svg_card(12, 284, 696, 172, "Lipinski Rule of Five (Oral Bioavailability) & Continuous QED / SA", None, CORAL))
    b.append(f'<rect x="28" y="340" width="322" height="98" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="189" y="362" text-anchor="middle" font-size="12" fill="{NAVY}">Lipinski Ro5 Heuristics (Hard Cutoffs)</text>')
    b.append(f'<text x="44" y="386" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">· MolWt &lt;= 500 Da    · MolLogP &lt;= 5</text>')
    b.append(f'<text x="44" y="408" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">· HBD   &lt;= 5         · HBA     &lt;= 10</text>')
    b.append(f'<text x="189" y="428" text-anchor="middle" font-size="10.5" fill="{CORAL}">Pentacene violates LogP (6.30 &gt; 5) &amp; Fsp3=0</text>')

    b.append(f'<rect x="368" y="340" width="324" height="98" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="530" y="362" text-anchor="middle" font-size="12" fill="{NAVY}">Continuous QED Score (0 -> 1) + SA</text>')
    bars = [("Ibuprofen", 0.822, NAVY, 378), ("Paracetamol", 0.595, NAVY_MID, 400), ("Pentacene", 0.292, CORAL, 422)]
    for lbl, val, col, yy in bars:
        bw = val * 165
        b.append(f'<text x="444" y="{yy+10}" text-anchor="end" font-size="10.5" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="454" y="{yy-1}" width="{bw:.1f}" height="12" rx="3" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{460+bw:.1f}" y="{yy+10}" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{val:.3f}</text>')
    return svg_wrap("\n".join(b))


def fig_05_pains_collinearity() -> str:
    b = []
    # Top Left: Rhodanine PAINS + Brenk alert
    b.append(svg_card(12, 8, 340, 224, "PAINS + Brenk Structural Alert", "Reactive assay interferent (false hit)", CORAL))
    b.append(rdkit_svg_group("O=C1NC(=S)SC1=Cc1ccccc1", 72, 66, 220, 108, bond_len=19, stroke_color=CORAL))
    b.append(f'<text x="182" y="186" text-anchor="middle" font-size="12" fill="{CORAL}">Rhodanine Michael Acceptor</text>')
    b.append(f'<text x="182" y="206" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">ene_rhod_A(235), Thiocarbonyl</text>')

    # Top Right: Clean Ibuprofen
    b.append(svg_card(368, 8, 340, 224, "Clean Drug Scaffold (0 Alerts)", "Passes both PAINS & Brenk catalogs", NAVY))
    b.append(rdkit_svg_group("CC(C)Cc1ccc(C(C)C(=O)O)cc1", 428, 66, 220, 108, bond_len=19, stroke_color=NAVY))
    b.append(f'<text x="538" y="186" text-anchor="middle" font-size="12" fill="{NAVY}">Ibuprofen (MW=206.3, QED=0.822)</text>')
    b.append(f'<text x="538" y="206" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">FilterCatalog.GetMatches() == [] ✓</text>')

    # Bottom Card: Collinearity Matrix |r| > 0.90 & VarianceThreshold
    b.append(svg_card(12, 246, 696, 210, "Redundant Size Cluster (|r| > 0.90) & Zero-Variance Columns",
                      "Highly collinear twin features split importance and destabilize weights", NAVY))

    labels = ["MolWt", "MolMR", "HeavyAt", "ValenceE", "LabuteASA"]
    mat = [
        [1.000, 0.925, 0.927, 0.924, 0.963],
        [0.925, 1.000, 0.969, 0.963, 0.985],
        [0.927, 0.969, 1.000, 0.990, 0.985],
        [0.924, 0.963, 0.990, 1.000, 0.979],
        [0.963, 0.985, 0.985, 0.979, 1.000],
    ]
    x0, y0, cw, ch = 108, 314, 52, 24
    for j, lb in enumerate(labels):
        b.append(f'<text x="{x0+j*cw+26}" y="{y0-6}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{lb}</text>')
    for i, lb in enumerate(labels):
        b.append(f'<text x="{x0-8}" y="{y0+i*ch+16}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{INK}">{lb}</text>')
        for j, v in enumerate(mat[i]):
            cx, cy = x0 + j * cw, y0 + i * ch
            fill = "#E2E8F0" if i == j else CORAL
            op = 0.7 if i == j else min(0.92, 0.18 + (v - 0.90) * 6.5)
            tc = MUTED if i == j else (WHITE if op > 0.55 else INK)
            b.append(f'<rect x="{cx+1}" y="{cy+1}" width="{cw-2}" height="{ch-2}" rx="3" fill="{fill}" fill-opacity="{op:.2f}"/>')
            b.append(f'<text x="{cx+26}" y="{cy+16}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{tc}">{v:.3f}</text>')

    b.append(f'<rect x="394" y="314" width="296" height="122" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="542" y="338" text-anchor="middle" font-size="12" fill="{CORAL}">Pre-Modeling Hygiene Rules</text>')
    b.append(f'<text x="410" y="364" font-size="11" font-family="Consolas, monospace" fill="{INK}">1. VarianceThreshold(0.01):</text>')
    b.append(f'<text x="418" y="382" font-size="10.5" fill="{MUTED}">Drops NumRadicalElectrons == 0</text>')
    b.append(f'<text x="410" y="406" font-size="11" font-family="Consolas, monospace" fill="{INK}">2. Collinearity |r| &gt; 0.90:</text>')
    b.append(f'<text x="418" y="424" font-size="10.5" fill="{CORAL}">HeavyAtom &lt;-&gt; ValenceE (0.990)</text>')
    return svg_wrap("\n".join(b))


def fig_07_ratios() -> str:
    b = []
    # Top Card: ChemRatioTransformer (29 -> 34)
    b.append(svg_card(12, 8, 696, 188, "ChemRatioTransformer (29 -> 34): Extensive Counts -> Intensive Ratios",
                      "Normalizing by molecular size isolates polarity & H-bonding (N = 3,000 AqSolDB sample)", NAVY))

    ratios = [
        ("TPSA", "LabuteASA", "PolarSurfaceFrac", "Polar surface ratio", NAVY, 74),
        ("NumHDonors+Acc", "HeavyAtomCount", "HBondDensity", "H-bonding per heavy atom", CORAL, 114),
        ("RingCount", "HeavyAtomCount", "RingDensity", "Ring density (+Arom/HB)", NAVY_MID, 154),
    ]
    for num, den, out, desc, col, y in ratios:
        marker = "url(#aCoral)" if col == CORAL else "url(#aNavy)"
        b.append(f'<rect x="28" y="{y}" width="176" height="28" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="116" y="{y+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">{num}</text>')
        b.append(f'<text x="220" y="{y+18}" text-anchor="middle" font-size="13" fill="{MUTED}">/</text>')
        b.append(f'<rect x="236" y="{y}" width="136" height="28" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="304" y="{y+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{den}</text>')
        b.append(f'<line x1="378" y1="{y+14}" x2="432" y2="{y+14}" stroke="{col}" stroke-width="1.6" marker-end="{marker}"/>')
        b.append(f'<rect x="440" y="{y}" width="250" height="28" rx="5" fill="{NAVY_TINT if col!=CORAL else CORAL_TINT}" fill-opacity="0.45" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="565" y="{y+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{out} ({desc})</text>')

    # Bottom Card: Pearson |r| & MI improvement bars on N = 3,000 AqSolDB
    b.append(svg_card(12, 212, 696, 244, "Signal Gain on AqSolDB (N = 3,000): RidgeCV 29D 1.3072 -> 34D 1.2982",
                      "Removing size confounding boosts PolarSurfaceFrac |r| 3.9x and HBondDensity MI 4.7x", CORAL))

    rows = [
        ("TPSA (raw)",          0.124, 0.102, MUTED, 286),
        ("PolarSurfaceFrac",    0.480, 0.194, NAVY,  324),
        ("NumHDonors (raw)",    0.227, 0.060, MUTED, 372),
        ("HBondDensity",        0.515, 0.281, CORAL, 410),
    ]
    b.append(f'<text x="250" y="274" font-size="11" fill="{NAVY}">Pearson |r| with logS</text>')
    b.append(f'<text x="480" y="274" font-size="11" fill="{CORAL}">Mutual Info (nats)</text>')
    for lbl, r_v, mi_v, col, y in rows:
        b.append(f'<text x="172" y="{y+15}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{col if col!=MUTED else INK}">{lbl}</text>')
        rw = (r_v / 0.6) * 190
        b.append(f'<rect x="184" y="{y+2}" width="{rw:.1f}" height="18" rx="4" fill="{col}" fill-opacity="0.78"/>')
        b.append(f'<text x="{192+rw:.1f}" y="{y+15}" font-size="11" font-family="Consolas, monospace" fill="{col}">{r_v:.3f}</text>')
        mw = (mi_v / 0.35) * 170
        b.append(f'<rect x="444" y="{y+2}" width="{mw:.1f}" height="18" rx="4" fill="{col}" fill-opacity="0.45" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="{452+mw:.1f}" y="{y+15}" font-size="11" font-family="Consolas, monospace" fill="{col}">{mi_v:.3f}</text>')
    return svg_wrap("\n".join(b))


def fig_08_volcano_mi() -> str:
    b = []
    # Left Card: Sabatier Volcano plot
    b.append(svg_card(12, 8, 344, 448, "Sabatier Volcano Curve: y = -x^2 + noise",
                      "Symmetric optimum blinds Pearson r = +0.049", CORAL))
    ox, oy, pw, ph = 56, 386, 272, 276
    def px(x): return ox + ((x + 2.2) / 4.4) * pw
    def py(y): return oy - ((y + 4.5) / 5.2) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    rng = np.random.default_rng(42)
    xs = rng.uniform(-2.0, 2.0, 90)
    ys = -(xs ** 2) + rng.normal(0, 0.25, 90)
    for xv, yv in zip(xs, ys):
        b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="2.7" fill="{NAVY}" fill-opacity="0.55"/>')

    # Parabolic envelope
    xf = np.linspace(-2.0, 2.0, 60)
    yf = -(xf ** 2)
    path_d = "M " + " L ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in zip(xf, yf))
    b.append(f'<path d="{path_d}" fill="none" stroke="{NAVY}" stroke-width="2.1"/>')
    # Flat Pearson linear fit
    b.append(f'<line x1="{px(-2.0):.1f}" y1="{py(-1.33):.1f}" x2="{px(2.0):.1f}" y2="{py(-1.28):.1f}" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="6 4"/>')
    b.append(f'<text x="{px(0):.1f}" y="{py(0.35):.1f}" text-anchor="middle" font-size="11.5" fill="{NAVY}">Optimal binding (peak)</text>')
    b.append(f'<text x="{px(0):.1f}" y="{py(-1.05):.1f}" text-anchor="middle" font-size="11" fill="{CORAL}">Linear fit: Pearson r = +0.049!</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+36}" text-anchor="middle" font-size="11.5" fill="{INK}">Adsorption Energy ΔE (centered)</text>')
    b.append(f'<text x="32" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{MUTED}" transform="rotate(-90 32 {oy-ph/2})">Catalytic Activity</text>')

    # Right Card: Mutual Information definition & comparison
    b.append(svg_card(372, 8, 336, 448, "Mutual Information (MI) Definition",
                      "Captures any linear or nonlinear statistical dependence", NAVY))
    b.append(f'<rect x="392" y="84" width="296" height="92" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="114" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">I(X;Y) = ∫∫ p(x,y) ln[p(x,y)/(p(x)p(y))]</text>')
    b.append(f'<text x="540" y="140" text-anchor="middle" font-size="11.5" fill="{INK}">I(X;Y) = 0  iff  X and Y are independent</text>')
    b.append(f'<text x="540" y="162" text-anchor="middle" font-size="11" fill="{MUTED}">Estimated via k-NN entropy (sklearn)</text>')

    b.append(f'<rect x="392" y="198" width="296" height="106" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="224" text-anchor="middle" font-size="12.5" fill="{CORAL}">Pearson r (Linear Only)</text>')
    b.append(f'<text x="540" y="256" text-anchor="middle" font-size="22" font-family="Consolas, monospace" fill="{CORAL}">r = +0.049  ✗</text>')
    b.append(f'<text x="540" y="284" text-anchor="middle" font-size="11" fill="{MUTED}">Left (+) &amp; right (-) slopes cancel to 0!</text>')

    b.append(f'<rect x="392" y="324" width="296" height="106" rx="8" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="540" y="350" text-anchor="middle" font-size="12.5" fill="{NAVY}">Mutual Information (Nonlinear)</text>')
    b.append(f'<text x="540" y="382" text-anchor="middle" font-size="22" font-family="Consolas, monospace" fill="{NAVY}">MI = 1.531  ✓</text>')
    b.append(f'<text x="540" y="410" text-anchor="middle" font-size="11" fill="{INK}">Detects Sabatier volcano &amp; U-curves cleanly</text>')
    return svg_wrap("\n".join(b))


def fig_10_selection_rfe() -> str:
    b = []
    # Top 3 selection family cards
    fams = [
        ("1. FILTER", "MI / Variance", ["Fast, model-agnostic", "Catches volcano curves", "Ignores redundancy"], NAVY, 12),
        ("2. EMBEDDED", "LassoCV / XGB", ["Selects during fit()", "L1 shrinks 34->15 feats", "15D Test RMSE = 1.258"], CORAL, 248),
        ("3. WRAPPER", "4-Stage RFE", ["VarThresh + Scaler + RFE", "Model-aware interactions", "34 -> 10D RMSE = 1.099"], NAVY, 484),
    ]
    for tag, hd, pts, col, x in fams:
        b.append(svg_card(x, 8, 224, 176, hd, tag, col))
        for j, pt in enumerate(pts):
            b.append(f'<text x="{x+20}" y="{94+j*32}" font-size="12" fill="{INK}">· {pt}</text>')

    # Bottom Card: 34D vs RFE 10D vs LassoCV benchmark + 10 kept features
    b.append(svg_card(12, 200, 696, 256, "AqSolDB Benchmark: Cutting 34 -> 10 Features (-71% Dimensions)",
                      "4-Stage Pipeline [VarThresh -> Scaler -> RFE(RF, 10) -> XGB] preserves predictive core", NAVY))

    bars = [
        ("All 34D XGBoost", 1.026, NAVY_MID, 272),
        ("RFE 10D XGBoost", 1.099, NAVY,     310),
        ("LassoCV 15/34D",  1.258, CORAL,    348),
    ]
    for lbl, rmse, col, y in bars:
        bw = (rmse / 1.55) * 320
        b.append(f'<text x="166" y="{y+16}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="180" y="{y+2}" width="{bw:.1f}" height="22" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{190+bw:.1f}" y="{y+18}" font-size="12" font-family="Consolas, monospace" fill="{col}">Test RMSE = {rmse:.3f}</text>')

    b.append(f'<rect x="28" y="384" width="664" height="58" rx="7" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="360" y="403" text-anchor="middle" font-size="11.5" fill="{NAVY}">10 Retained Features (-71% Dimensionality, ΔRMSE = +0.073):</text>')
    b.append(f'<text x="360" y="421" text-anchor="middle" font-size="10.2" font-family="Consolas, monospace" fill="{INK}">MolWt · MolLogP · MolMR · BalabanJ · BertzCT · HallKierAlpha · Kappa1</text>')
    b.append(f'<text x="360" y="436" text-anchor="middle" font-size="10.2" font-family="Consolas, monospace" fill="{NAVY}">MaxPartialCharge · PolarSurfaceFrac · HBondDensity</text>')
    return svg_wrap("\n".join(b))


def fig_11_pipeline_leakage() -> str:
    b = []
    # Top Card: Wrong vs Right CV workflow
    b.append(svg_card(12, 8, 696, 214, "Feature Selection & Scaling Must Live Inside sklearn.pipeline.Pipeline",
                      "Supervised filtering or scaling before CV leaks test-fold labels into feature ranks", CORAL))

    # Wrong row
    b.append(f'<rect x="28" y="74" width="664" height="58" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="44" y="98" font-size="12" fill="{CORAL}">✗ LEAKY:</text>')
    b.append(f'<text x="122" y="98" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Full (X, y) -> Top-10 Pearson filter -> 5-Fold CV</text>')
    b.append(f'<text x="122" y="119" font-size="10.5" fill="{CORAL}">Test-fold y peeks at which noisy columns correlate by chance!</text>')

    # Right row
    b.append(f'<rect x="28" y="146" width="664" height="58" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="44" y="170" font-size="12" fill="{NAVY}">✓ CLEAN:</text>')
    b.append(f'<text x="122" y="170" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">5-Fold Split -> Train Fold fits Pipeline(SelectKBest + Ridge) -> Val score</text>')
    b.append(f'<text x="122" y="191" font-size="10.5" fill="{NAVY}">Validation fold stays strictly unseen until scoring (pair with Scaffold Split!)</text>')

    # Bottom Card: Pure Noise Leakage Proof (n=80, p=500)
    b.append(svg_card(12, 238, 696, 218, "Empirical Proof: Pure Gaussian Noise (n = 80, p = 500, True R^2 = 0)",
                      "Out-of-pipeline selection manufactures fake predictive power out of zero signal", NAVY))

    b.append(f'<rect x="44" y="308" width="290" height="126" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="334" text-anchor="middle" font-size="12.5" fill="{CORAL}">Pre-CV Selection (Leaky)</text>')
    b.append(f'<text x="189" y="376" text-anchor="middle" font-size="26" font-family="Consolas, monospace" fill="{CORAL}">CV R^2 = +0.433</text>')
    b.append(f'<text x="189" y="410" text-anchor="middle" font-size="11" fill="{INK}">False mirage on random noise!</text>')

    b.append(f'<rect x="386" y="308" width="290" height="126" rx="8" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="531" y="334" text-anchor="middle" font-size="12.5" fill="{NAVY}">SelectKBest Inside Pipeline</text>')
    b.append(f'<text x="531" y="376" text-anchor="middle" font-size="26" font-family="Consolas, monospace" fill="{NAVY}">CV R^2 = -0.184</text>')
    b.append(f'<text x="531" y="410" text-anchor="middle" font-size="11" fill="{INK}">Honest rejection of pure noise ✓</text>')
    return svg_wrap("\n".join(b))


def fig_13_shapley_axioms() -> str:
    b = []
    # Top Card: 4 Axioms + Shapley formula
    b.append(svg_card(12, 8, 696, 178, "Cooperative Game Theory: The 4 Shapley Fairness Axioms",
                      "Unique marginal attribution satisfying all four axioms simultaneously", NAVY))

    axioms = [
        ("Efficiency", "Σ φ_j = f(x) - E[f]", NAVY, 24),
        ("Symmetry", "φ_A=+0.4846==φ_B", NAVY_MID, 194),
        ("Dummy", "φ_dummy = +7.4e-17", CORAL_MID, 364),
        ("Additivity", "φ(f1+f2) = φ(f1)+φ(f2)", CORAL, 534),
    ]
    for nm, desc, col, x in axioms:
        b.append(f'<rect x="{x}" y="72" width="160" height="58" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+80}" y="94" text-anchor="middle" font-size="12.5" fill="{col}">{nm}</text>')
        b.append(f'<text x="{x+80}" y="116" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{desc}</text>')

    b.append(f'<text x="360" y="162" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">φ_j = Σ [|S|!(d-|S|-1)!/d!] · [f(S ∪ {{j}}) - f(S)]</text>')

    # Bottom Card: Exact 16-Subset Verification on X_te_b[0] (Ridge alpha=1.0)
    b.append(svg_card(12, 200, 696, 256, "Exact 4-Feature (2^4 = 16 Coalitions) Check on X_te_b[0] (Ridge)",
                      "Exact Efficiency Balance: v_empty (-2.9856) + Σ φ_j = -1.482479 == v_full", CORAL))

    steps = [
        ("v_empty",       -2.9856, None,    MUTED,    272),
        ("+ MolLogP",     +0.1914, -2.9856, NAVY_MID, 306),
        ("+ TPSA",        +0.1662, -2.7942, NAVY_MID, 340),
        ("+ MolWt",       +0.7168, -2.6280, NAVY,     374),
        ("+ RingDensity", +0.4286, -1.9112, NAVY,     408),
    ]
    # Scale x from -3.5 to 0.3
    def sx(v): return 190 + ((v + 3.5) / 3.8) * 440
    x_zero = sx(0)
    b.append(f'<line x1="{x_zero:.1f}" y1="264" x2="{x_zero:.1f}" y2="434" stroke="{BORDER}" stroke-width="1"/>')
    for lbl, val, start, col, y in steps:
        b.append(f'<text x="148" y="{y+14}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        if start is None:
            x1, x2 = sx(val), sx(0)
            b.append(f'<rect x="{min(x1,x2):.1f}" y="{y}" width="{abs(x2-x1):.1f}" height="18" rx="3" fill="{col}" fill-opacity="0.78"/>')
            b.append(f'<text x="{min(x1,x2)-8:.1f}" y="{y+13}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{col}">{val:+.4f}</text>')
        else:
            x1, x2 = sx(start), sx(start + val)
            b.append(f'<rect x="{min(x1,x2):.1f}" y="{y}" width="{max(6, abs(x2-x1)):.1f}" height="18" rx="3" fill="{col}" fill-opacity="0.82"/>')
            b.append(f'<text x="{max(x1,x2)+8:.1f}" y="{y+13}" text-anchor="start" font-size="11" font-family="Consolas, monospace" fill="{col}">{val:+.4f}</text>')
    b.append(f'<text x="360" y="444" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Final Exact Sum = -1.482479 == v_full (Residual &lt; 1e-12 ✓)</text>')
    return svg_wrap("\n".join(b))


def fig_14_treeshap_audit() -> str:
    b = []
    # Left Card: TreeSHAP Waterfall (negative steps go LEFTWARD from E[f] toward pred!)
    b.append(svg_card(12, 8, 344, 448, "TreeSHAP: Single-Molecule Waterfall",
                      "xgb_10 worst #423: E[f] = -2.985 -> pred = -10.624", NAVY))

    # Scale v from -11.5 to 0.0 into x=[102, 330]
    def sx(v): return 102.0 + ((v + 11.5) / 11.5) * 228.0

    wf = [
        ("E[f] mean", -2.985, None,   MUTED,     True),
        ("MolLogP",   -5.198, -2.985, CORAL,     True),
        ("BertzCT",   -0.957, -8.183, CORAL,     True),
        ("PolarSurf", -0.816, -9.140, CORAL_MID, False),
        ("Other 7D",  -0.668, -9.956, NAVY_MID,  False),
    ]
    x_zero = sx(0.0)
    b.append(f'<line x1="{x_zero:.1f}" y1="70" x2="{x_zero:.1f}" y2="254" stroke="{BORDER}" stroke-width="1"/>')
    for idx, (lbl, val, start, col, lbl_left) in enumerate(wf):
        y = 76 + idx * 36
        b.append(f'<text x="94" y="{y+14}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        if start is None:
            x1, x2 = sx(val), sx(0.0)
        else:
            x1, x2 = sx(start + val), sx(start)  # negative val -> x1 < x2 (steps leftward!)
        lx = min(x1, x2)
        rx = max(x1, x2)
        w = max(8.0, rx - lx)
        b.append(f'<rect x="{lx:.1f}" y="{y+2}" width="{w:.1f}" height="17" rx="3" fill="{col}" fill-opacity="0.82"/>')
        if lbl_left:
            b.append(f'<text x="{lx-5:.1f}" y="{y+14}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{val:+.3f}</text>')
        else:
            b.append(f'<text x="{rx+5:.1f}" y="{y+14}" text-anchor="start" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{val:+.3f}</text>')

    b.append(f'<text x="184" y="274" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">pred = -10.624 == E[f] + Σ SHAP ✓</text>')
    b.append(f'<rect x="28" y="290" width="312" height="150" rx="8" fill="{CORAL_TINT}" fill-opacity="0.35" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="184" y="312" text-anchor="middle" font-size="11.5" fill="{CORAL}">Beeswarm Direction: High MolLogP -> Left (-logS)</text>')
    b.append(rdkit_svg_group("Clc1cc(Cl)c(Oc2c(Cl)c(Cl)cc(Cl)c2Cl)c(Cl)c1Cl", 44, 322, 280, 92, bond_len=15, stroke_color=CORAL))
    b.append(f'<text x="184" y="428" text-anchor="middle" font-size="10.0" fill="{MUTED}">Sample #423 (octachlorodiphenyl ether, true=-10.10)</text>')

    # Right Card: Counterexample 3 — Collinearity Distortion (MolLogP_noisy)
    b.append(svg_card(372, 8, 336, 448, "MDI vs. Perm vs. TreeSHAP (Collinearity)",
                      "Counterexample 3: MolLogP_noisy = MolLogP + N(0, 0.01)", CORAL))

    rows = [
        ("MolLogP",       0.213, 0.171, 0.181, 86),
        ("MolLogP_noisy", 0.493, 0.608, 0.439, 192),
        ("BalabanJ",      0.019, 0.000, 0.012, 298),
    ]
    for feat, mdi, perm, shp, y in rows:
        b.append(f'<text x="392" y="{y+12}" font-size="12" font-family="Consolas, monospace" fill="{INK}">{feat}</text>')
        for idx, (mname, val, col) in enumerate([("MDI", mdi, NAVY_MID), ("Perm", perm, CORAL), ("SHAP", shp, NAVY)]):
            yy = y + 20 + idx * 22
            bw = max(3, val * 250)
            b.append(f'<text x="424" y="{yy+12}" text-anchor="end" font-size="10" fill="{col}">{mname}</text>')
            b.append(f'<rect x="432" y="{yy+2}" width="{bw:.1f}" height="13" rx="3" fill="{col}" fill-opacity="0.82"/>')
            b.append(f'<text x="{440+bw:.1f}" y="{yy+12}" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{val*100:.1f}%</text>')

    b.append(f'<rect x="390" y="392" width="300" height="48" rx="6" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="540" y="413" text-anchor="middle" font-size="11" fill="{CORAL}">Noisy twin steals 43.9–60.8%; BalabanJ Perm=0.0%!</text>')
    b.append(f'<text x="540" y="430" text-anchor="middle" font-size="10.5" fill="{INK}">Drop collinear twins before interpreting XAI</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 05B",
            "Feature Engineering, Selection & SHAP",
            "Domain Ratios, Leakage-Free Pipelines & Cooperative Game Theory XAI",
            "Companion Notebook: 05b_feature_engineering_and_shap.ipynb",
            "欢迎来到第五章第二节 05b《特征工程、特征选择与 SHAP 博弈论可解释性》。在材料小样本建模中，1 个切中物理本质的特征胜过 100 个冗余列；同时，审稿人不仅看误差，更会追问模型凭什么给出这个预测。",
            total
        ),
        roadmap_slide(
            "Lecture 05b Roadmap: From Raw Descriptors to Explainable AI",
            [
                ("PART 01", "Descriptors & Filters", ["MolWt, LogP, TPSA, Fsp3", "Lipinski Ro5 & QED / SA", "PAINS & Brenk alerts", "Collinear clusters (r>0.9)"], NAVY),
                ("PART 02", "Ratios & MI", ["ChemRatioTransformer 29->34", "PolarSurfaceFrac & HBondDensity", "Sabatier volcano curve", "Mutual Info (1.531 vs 0.05)"], CORAL),
                ("PART 03", "Selection & Leakage", ["Filter / LassoCV / RFE", "34 -> 10 RFE (1.026 vs 1.099)", "Pipeline zero-leakage rule", "Noise trap (n=80, p=500)"], NAVY),
                ("PART 04", "Game Theory & SHAP", ["4 Shapley fairness axioms", "Exact 16-subset balance", "TreeSHAP beeswarm/waterfall", "MolLogP_noisy collinearity"], CORAL),
            ],
            "GOAL",
            "Engineer dimensionless physical features, prune redundancy inside leak-free Pipelines, and attribute predictions via exact Shapley game theory.",
            "本节围绕 3,000 个抽样干净的 AqSolDB 单组分分子，串联四步闭环：先做理化与反应性结构体检；再用 ChemRatioTransformer（29 维扩至 34 维）构造无量纲物理比率并用互信息捕捉火山型非线性；接着用 4 阶段 Pipeline 严防数据泄漏并完成 34 到 10 维精简；最后用合作博弈论 TreeSHAP 拆解模型黑箱。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Descriptors, Ro5 & MedChem Filters",
            "Physicochemical spaces, drug-likeness heuristics & structural alerts",
            "MolWt · MolLogP · TPSA · HBD/HBA · Fsp3 · QED · PAINS/Brenk · Collinearity",
            PARTS,
            "第一部分先建立特征工程前的体检标准：学会用脂水分配系数、sp3 碳占比、连续类药性 QED 和反应性片段警报器（PAINS/Brenk）过滤垃圾结构与孪生冗余特征。",
            3, total
        ),
        split_slide(
            "Physicochemical Descriptors, Lipinski Ro5 & QED",
            fig_04_ro5_qed(),
            code_panel(
                "05b · RDKit Descriptors & QED",
                '''from rdkit import Chem
from rdkit.Chem import Descriptors, QED

mols = [
    ("Paracetamol", "CC(=O)Nc1ccc(O)cc1"),
    ("Aspirin",     "CC(=O)Oc1ccccc1C(=O)O"),
    ("Ibuprofen",   "CC(C)Cc1ccc(C(C)C(=O)O)cc1"),
    ("Pentacene",   "c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1"),
]
for nm, smi in mols:
    m = Chem.MolFromSmiles(smi)
    lp = Descriptors.MolLogP(m)
    f3 = Descriptors.FractionCSP3(m)
    print(f"{nm:11s} LogP={lp:5.2f} "
          f"Fsp3={f3:.2f} QED={QED.qed(m):.3f}")''',
                '''Paracetamol LogP= 1.35 Fsp3=0.12 QED=0.595
Aspirin     LogP= 1.31 Fsp3=0.11 QED=0.550
Ibuprofen   LogP= 3.07 Fsp3=0.46 QED=0.822
Pentacene   LogP= 6.30 Fsp3=0.00 QED=0.292''',
                badge="§1.1 · PHYSCHEM", accent=NAVY, font_size=11.5
            ),
            "CHEMICAL INTUITION",
            "Combine Lipinski Ro5 heuristics with continuous QED (0–1), FractionCSP3 saturation, and synthetic accessibility (SA) before heavy modeling.",
            "对比对乙酰氨基酚、阿司匹林、布洛芬与并五苯：Lipinski 五规则用硬阈值判断口服类药性，而连续的 QED 把分子量、LogP、极性表面积 TPSA 和氢键供受体融合为 0 到 1 的综合评分（布洛芬 0.822 vs 并五苯 0.292）。FractionCSP3 则量化三维饱和度，在药物和可溶有机半导体筛选中常与合成可及性 SA 联用。",
            4, total
        ),
        split_slide(
            "PAINS / Brenk Alerts & Collinear Descriptor Clusters",
            fig_05_pains_collinearity(),
            code_panel(
                "05b · FilterCatalog & Collinearity Check",
                '''from rdkit.Chem.FilterCatalog import (
    FilterCatalog, FilterCatalogParams
)
params = FilterCatalogParams()
params.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS)
params.AddCatalog(FilterCatalogParams.FilterCatalogs.BRENK)
cat = FilterCatalog(params)

rhod = Chem.MolFromSmiles("O=C1NC(=S)SC1=Cc1ccccc1")
hits = [e.GetDescription() for e in cat.GetMatches(rhod)]
print("Rhodanine alerts:", hits)
# VarianceThreshold(0.01) & corr.abs() > 0.90 audit
# HeavyAtomCount <-> NumValenceElectrons: r = 0.990!''',
                '''Rhodanine alerts: ['ene_rhod_A(235)', 'Michael_acceptor_1', 'Thiocarbonyl_group']
Ibuprofen alerts: []
Collinear size cluster (|r| > 0.90):
  HeavyAtomCount <-> NumValenceElectrons (0.990)
  MolMR <-> LabuteASA (0.985) | MolWt <-> LabuteASA (0.963)''',
                badge="§1.1 · HYGIENE AUDIT", accent=CORAL, font_size=11.5
            ),
            "HYGIENE FIRST",
            "Screen out reactive PAINS/Brenk false positives first, then drop zero-variance and r > 0.90 collinear twins that dilute feature attribution.",
            "在化学高通量筛选库里常混入 PAINS 和 Brenk 警示结构（例如罗丹宁类迈克尔受体，容易非特异性共价结合制造假阳性）。同时，对 200 多个 RDKit 描述符做相关性审查会发现：分子量、重原子数、价电子数和 LabuteASA 表面积之间的相关系数高达 0.990，必须先清理零方差列并警惕孪生共线性。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Domain Ratios & Mutual Information",
            "Turning extensive size-scaling counts into intensive physical ratios",
            "ChemRatioTransformer (29 -> 34) · PolarSurfaceFrac · HBondDensity · Sabatier Volcano MI",
            PARTS,
            "第二部分展示特征工程最核心的物理魔法：用自定义 ChemRatioTransformer 把随分子量线性膨胀的“广延量”除以尺寸转化为无量纲“强度比值”，并用互信息打破皮尔逊线性相关的局限。",
            6, total
        ),
        split_slide(
            "Extensive Counts → Intensive Physical Ratios",
            fig_07_ratios(),
            code_panel(
                "05b · ChemRatioTransformer (29 -> 34)",
                '''class ChemRatioTransformer(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None): return self
    def transform(self, X):
        X_out = X.copy()
        n_h = np.maximum(X_out["HeavyAtomCount"].values, 1.0)
        asa = np.maximum(X_out["LabuteASA"].values, 1.0)
        X_out["PolarSurfaceFrac"] = X_out["TPSA"].values / asa
        X_out["HBondDensity"] = (
            X_out["NumHDonors"] + X_out["NumHAcceptors"]
        ) / n_h
        X_out["RingDensity"] = X_out["RingCount"] / n_h
        return X_out  # + AromaticAtomFrac, HBondRatio -> 34D''',
                '''RidgeCV 5-Fold RMSE: 29D = 1.3072 -> 34D = 1.2982
TPSA r=+0.124 (MI=0.102) -> PolarSurfaceFrac r=+0.480 (MI=0.194)
NumHDonors r=+0.227 (MI=0.060) -> HBondDensity r=+0.515 (MI=0.281)''',
                badge="§1.2 · CELL 10", accent=NAVY, font_size=11.5
            ),
            "DIMENSIONLESS PHYSICS",
            "ChemRatioTransformer expands 29 -> 34 features inside sklearn Pipelines; dividing by ASA or heavy atoms isolates true polarity and H-bonding density.",
            "为什么原始 TPSA 与溶解度的线性相关只有微弱的 +0.124？因为分子越大极性面积和疏水骨架同时膨胀！用符合 sklearn 规范的 ChemRatioTransformer 将 29 维拓展到 34 维后，PolarSurfaceFrac 的线性相关跃升至 +0.480，用氢键供受体总数除以重原子数 n_h 得到的 HBondDensity 互信息从 0.060 暴涨到 0.281，5 折 RidgeCV 误差也稳定从 1.3072 降至 1.2982。",
            7, total
        ),
        split_slide(
            "Why Mutual Information Catches the Sabatier Volcano",
            fig_08_volcano_mi(),
            code_panel(
                "05b · MI vs. Pearson Volcano Demo",
                '''import numpy as np
from sklearn.feature_selection import mutual_info_regression

rng = np.random.default_rng(42)
x_volcano = rng.uniform(-2.0, 2.0, size=500)
y_volcano = -(x_volcano ** 2) + rng.normal(0, 0.2, size=500)

r_lin = np.corrcoef(x_volcano, y_volcano)[0, 1]
mi = mutual_info_regression(
    x_volcano.reshape(-1, 1), y_volcano, random_state=42
)[0]
print(f"Pearson r = {r_lin:+.3f} (blind!) | MI = {mi:.3f}")''',
                '''Pearson r = +0.049 (blind!) | MI = 1.531''',
                badge="§2.1 · CELL 12", accent=CORAL, font_size=11.5
            ),
            "BEYOND LINEARITY",
            "Symmetric volcano curves (like Sabatier catalysis) yield Pearson r ≈ 0; Mutual Information detects any linear or nonlinear statistical dependence.",
            "催化材料中经典的萨巴蒂尔火山曲线呈现倒 U 型对称结构——吸附太弱反应不发生，太强产物脱不下来。如果只用皮尔逊相关系数做特征初筛，左右两翼正负斜率互相抵消，算出 r 只有 +0.049，会误把这个核心描述符直接删掉！而互信息通过联合概率密度测度非线性依赖，稳稳给出 1.531 的高分。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "Feature Selection & Zero-Leakage Pipelines",
            "Filter, Embedded & Wrapper methods inside strict cross-validation",
            "mutual_info_regression · LassoCV (15/34) · 4-Stage RFE (34 -> 10) · n=80, p=500 Leakage",
            PARTS,
            "第三部分解决两个最关键的工程实战问题：如何在不降精度的前提下用 4 阶段 Pipeline 把 34 维特征大刀阔斧精简到 10 维，以及为什么监督筛选绝不能写在交叉验证外部。",
            9, total
        ),
        split_slide(
            "Three Selection Families: 34 → 10 Features Without Loss",
            fig_10_selection_rfe(),
            code_panel(
                "05b · 4-Stage Pipeline + RFE (34 -> 10)",
                '''pipe_rfe = Pipeline([
    ("var", VarianceThreshold(threshold=1e-4)),
    ("sc",  StandardScaler()),
    ("rfe", RFE(RandomForestRegressor(50, max_depth=10,
                random_state=42),
                n_features_to_select=10, step=3)),
    ("xgb", XGBRegressor(n_estimators=120, max_depth=6,
                         learning_rate=0.08, random_state=42)),
]).fit(X_tr_b, y_tr_b)
# Kept 10: MolWt, MolLogP, MolMR, BalabanJ, BertzCT,
#   HallKierAlpha, Kappa1, MaxPartialCharge,
#   PolarSurfaceFrac, HBondDensity''',
                '''34D All XGBoost Test RMSE = 1.026
10D RFE XGBoost Test RMSE = 1.099  (-71% features!)
LassoCV (15/34 non-zero) Test RMSE = 1.258''',
                badge="§2.3–2.4 · CELL 16–17", accent=NAVY, font_size=11.0
            ),
            "PARSIMONY WINS",
            "Wrapping VarianceThreshold, Scaler, and RFE inside a 4-stage Pipeline trims 34 features to 10 essentials (-71% dims, RMSE 1.026 vs. 1.099).",
            "特征选择分三大家族：过滤法 Filter、把 34 维中冗余列压零保留 15 维的嵌入法 LassoCV（RMSE 1.258），以及包装法 RFE。通过四阶段无泄漏 Pipeline（方差阈值→标准化→随机森林 RFE→XGBoost）将 34 维狂砍 71% 只留 10 维核心物理特征（含 PolarSurfaceFrac 与 HBondDensity），测试集 RMSE 仅从 1.026 变为 1.099。",
            10, total
        ),
        split_slide(
            "The Leakage Trap: Scaling & Selection Inside Pipeline",
            fig_11_pipeline_leakage(),
            code_panel(
                "05b · Leakage Trap Proof (n=80, p=500)",
                '''rng_leak = np.random.default_rng(42)
X_noise = rng_leak.standard_normal((80, 500))  # pure noise!
y_noise = rng_leak.standard_normal(80)

# WRONG (Pre-CV): pick top-10 Pearson cols on full data
idx_leaky = np.argsort(np.abs([
    np.corrcoef(X_noise[:, j], y_noise)[0, 1]
    for j in range(500)
]))[-10:]
cv_leaky = cross_val_score(
    Ridge(1.0), X_noise[:, idx_leaky], y_noise, cv=cv5)

# RIGHT: lock SelectKBest inside Pipeline per CV fold
pipe_ok = Pipeline([
    ("sel", SelectKBest(mutual_info_regression, k=10)),
    ("reg", Ridge(alpha=1.0)),
])
cv_clean = cross_val_score(pipe_ok, X_noise, y_noise, cv=cv5)''',
                '''Pure noise n=80, p=500:
  Leaky Pre-CV Selection CV R2 = +0.433  (false mirage!)
  Leak-Free Pipeline     CV R2 = -0.184  (honest rejection ✓)''',
                badge="§2.2 · CELL 14", accent=CORAL, font_size=11.0
            ),
            "ZERO LEAKAGE",
            "Never run StandardScaler or SelectKBest on the full dataset before CV—wrap every supervised step inside Pipeline and validate with Scaffold Splits.",
            "看右侧这段震撼的反例实验：我们构造了 80 行、500 列的纯高斯白噪声，X 和 y 没有任何真实关系。如果你在交叉验证前偷懒先跑了一遍相关性筛选挑出前 10 列，5 折交叉验证竟然会骗你写出正的 R 方 +0.433！把 SelectKBest 严密锁进 Pipeline 内部只在训练折拟合后，R 方立刻原形毕露跌回负 0.184。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "Game Theory & SHAP Explainability",
            "Fair marginal attribution from Shapley axioms to fast TreeSHAP",
            "4 Axioms · Exact 16-Subset Check · Beeswarm · Waterfall · MolLogP_noisy Audit",
            PARTS,
            "第四部分用诺贝尔奖合作博弈论打开树模型黑箱：理解 Shapley 值为什么是唯一公平的归因解，并用 TreeSHAP 在毫秒级完成单分子拆账与共线性诊断。",
            12, total
        ),
        split_slide(
            "Shapley Values: 4 Axioms & Exact 16-Subset Coalitions",
            fig_13_shapley_axioms(),
            code_panel(
                "05b · Exact 4-Feature Shapley (2^4 = 16)",
                '''# toy_feats = ["MolLogP", "TPSA", "MolWt", "RingDensity"]
# v_empty = float(y_tr_b.mean()); x_star = X_toy_te[[0]]
for S in all_subsets_of(range(4)):
    reg_S = Ridge(alpha=1.0).fit(X_toy_tr[:, S], y_tr_b)
    subset_pred[S] = float(reg_S.predict(x_star[:, S])[0])

for j in range(4):
    for r in range(4):
        w = factorial(r) * factorial(3 - r) / factorial(4)
        for S in combinations([k for k in range(4) if k != j], r):
            S_j = tuple(sorted(S + (j,)))
            phi[j] += w * (subset_pred[S_j] - subset_pred[S])
assert abs(v_empty + sum(phi) - v_full) < 1e-12''',
                '''Exact Shapley on X_te_b[0] (Ridge alpha=1.0):
  v_empty = -2.9856 | v_full = -1.482479
  MolLogP=+0.1914 | TPSA=+0.1662 | MolWt=+0.7168 | RingDens=+0.4286
  Symmetry: phi_A=+0.4846 == phi_B | Dummy: +7.40e-17 ✓''',
                badge="§3.1 · CELL 19", accent=NAVY, font_size=11.0
            ),
            "EXACT FAIRNESS",
            "Shapley values are the unique attribution satisfying Efficiency, Symmetry, Dummy, and Additivity—every molecule's contributions sum exactly to f(x) - E[f].",
            "在合作博弈论中，Shapley 值是唯一同时满足效率性、对称性、哑元性和可加性四条公理的归因解。以 Ridge(alpha=1.0) 在测试集第 0 号样本上的 4 特征、16 子集精确枚举为例：从基准均值 -2.9856 出发，加上四个特征的精确 Shapley 值，严丝合缝加回完整预测值 -1.482479；孪生对称特征严格相等（+0.4846），哑元噪声列贡献仅 7.40e-17。",
            13, total
        ),
        split_slide(
            "TreeSHAP: Global Beeswarm, Waterfall & Collinearity Audit",
            fig_14_treeshap_audit(),
            code_panel(
                "05b · TreeExplainer & Collinearity Audit",
                '''exp_10 = shap.TreeExplainer(xgb_10)
sv_10 = exp_10(X_te_b[cols_10])  # shape (600, 10)
# Top mean(|SHAP|): MolLogP 1.311, BertzCT 0.250,
#   HallKierAlpha 0.168, PolarSurfaceFrac 0.145, MolWt 0.141

# Worst test molecule #423 (true=-10.10, pred=-10.624):
#   MolLogP=-5.198, BertzCT=-0.957, PolarSurfaceFrac=-0.816

# Counterexample 3: MolLogP_noisy = MolLogP + N(0, 0.01)
#   MolLogP/noisy: MDI 21.3/49.3%
#   Perm 17.1/60.8% | SHAP 18.1/43.9%''',
                '''E[f] = -2.985 | #423: E[f] + sum(SHAP) = -10.624 == pred ✓
Collinearity Warning (MolLogP + MolLogP_noisy):
  Noisy twin steals 43.9% TreeSHAP & 60.8% Perm; BalabanJ Perm=0.0%!''',
                badge="§3.2–3.5 · CELL 21–26", accent=CORAL, font_size=11.0
            ),
            "XAI DISCIPLINE",
            "TreeSHAP reveals local waterfalls and global beeswarm directionality in polynomial time, yet even TreeSHAP splits credit across collinear twins (MolLogP_noisy).",
            "在 xgb_10 模型上，TreeSHAP 算出的全局平均贡献前三名是 MolLogP（1.311）、BertzCT（0.250）和 HallKierAlpha（0.168）；最难溶样本 #423（真值 -10.10，预测 -10.624）的瀑布图条带严格向左推进，其中 MolLogP 独扛 -5.198。反例 3 更警示我们：一旦注入共线孪生列 MolLogP_noisy，无论 MDI、置换还是 TreeSHAP 都会被它抢走四到六成份额，解读前务必先去冗余！",
            14, total
        ),
        summary_slide(
            "Summary: Feature Engineering & Explainable AI (05b)",
            [
                ("01 · CURATION", "Audit & Filters", ["MolLogP, Fsp3, Lipinski Ro5", "QED & SA continuous scores", "PAINS/Brenk & r>0.9 twins"], NAVY),
                ("02 · PHYSICS", "Ratios & MI", ["ChemRatioTransformer 29->34", "PolarSurfaceFrac & HBondDensity", "MI catches Sabatier volcanos"], CORAL),
                ("03 · PIPELINES", "Parsimony & CV", ["Filter / LassoCV / RFE", "34 -> 10 RFE (1.026 vs 1.099)", "n=80, p=500 inside Pipeline"], NAVY),
                ("04 · XAI", "Shapley & TreeSHAP", ["4 axioms & exact Ridge check", "Waterfall #423 (-10.624)", "Guard against collinear twins"], CORAL),
            ],
            "NEXT LECTURE · 05c",
            "05c_3d_conformers_geometry_and_databases.ipynb — ETKDGv3 Conformers, SE(3) Invariance & Yalkowsky Melting Point",
            "BRIDGE",
            "Even perfect 2D features hit an accuracy ceiling on aqueous solubility because crystal packing energy is invisible in 2D—next we enter 3D!",
            "05b 节完成了“体检过滤 → ChemRatioTransformer 构造物理比值 → 4 阶段 Pipeline 34 到 10 维防泄漏精简 → 博弈论归因与共线性审计”的完整闭环。但哪怕 2D 描述符做得再完美，水溶解度误差仍卡在约 1.0 左右，因为二维图看不见分子在三维晶格里的堆积能——下一节 05c，让我们正式跨入 3D 构象与物理对称性！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "05b · Feature Engineering, Selection & SHAP — AI for Materials Science",
        "Slide Overview · 05b Feature Engineering & SHAP",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
