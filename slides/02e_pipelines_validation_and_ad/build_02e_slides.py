#!/usr/bin/env python3
"""Build 02e · ML Pipelines, Validation & Applicability Domain HTML Slide Deck."""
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
    (1, "01 · Pipeline & Leakage"),
    (2, "02 · CV & Tuning"),
    (3, "03 · Group & Size Splits"),
    (4, "04 · AD & Deployment"),
]


# ── BESPOKE VECTOR FIGURES FOR 02E ───────────────────────────────────────────

def fig_04_leakage_vs_pipeline() -> str:
    b = []
    # Top Card: Leaky Pre-CV Selection
    b.append(svg_card(12, 8, 696, 214,
                      "✗ Pre-CV / Pre-Split Leakage (Exam Cheating)",
                      "Fitting SelectKBest, Imputer, or Scaler before CV leaks validation targets", CORAL))

    steps_bad = [
        (28,  150, "Pure Noise",     "80 × 2000",   BORDER, INK),
        (212, 168, "SelectKBest",    "on ALL data", CORAL,  CORAL),
        (414, 128, "5-Fold CV",      "Ridge(1.0)",  BORDER, INK),
        (574, 118, "Fake R²=+0.437", "Illusion!",   CORAL,  CORAL),
    ]
    for i, (x, w, t1, t2, sc, tc) in enumerate(steps_bad):
        fill = CORAL_TINT if sc == CORAL else WHITE
        b.append(f'<rect x="{x}" y="86" width="{w}" height="68" rx="7" fill="{fill}" fill-opacity="0.55" stroke="{sc}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+w/2}" y="114" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{tc}">{t1}</text>')
        b.append(f'<text x="{x+w/2}" y="136" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
        if i < len(steps_bad) - 1:
            nx = steps_bad[i+1][0]
            b.append(f'<line x1="{x+w+2}" y1="120" x2="{nx-4}" y2="120" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="360" y="190" text-anchor="middle" font-size="11.5" fill="{CORAL}">SelectKBest saw validation y before folds were split → bogus positive R² on white noise!</text>')

    # Bottom Card: Leak-Free Pipeline
    b.append(svg_card(12, 238, 696, 220,
                      "✓ Zero-Leakage Pipeline (Strict Fold Isolation)",
                      "Every .fit() learns μ_train, σ_train & top-k solely inside each training fold", NAVY))

    steps_ok = [
        (28,  136, "Pure Noise",    "80 × 2000",  BORDER, INK),
        (196, 126, "5-Fold Split",  "4 Tr / 1 Val", NAVY, NAVY),
        (354, 186, "make_pipeline", "(SelectK, Ridge)", NAVY, NAVY),
        (572, 120, "True R²=−0.372", "Honest!",   NAVY,   NAVY),
    ]
    for i, (x, w, t1, t2, sc, tc) in enumerate(steps_ok):
        fill = NAVY_TINT if sc == NAVY and i == 3 else WHITE
        b.append(f'<rect x="{x}" y="314" width="{w}" height="68" rx="7" fill="{fill}" fill-opacity="0.5" stroke="{sc}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+w/2}" y="342" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{tc}">{t1}</text>')
        b.append(f'<text x="{x+w/2}" y="364" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
        if i < len(steps_ok) - 1:
            nx = steps_ok[i+1][0]
            b.append(f'<line x1="{x+w+2}" y1="348" x2="{nx-4}" y2="348" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="180" y="402" width="360" height="36" rx="6" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="360" y="425" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">x̃_test = (x_test − μ_train) / σ_train</text>')
    return svg_wrap("\n".join(b))


def fig_05_column_transformer() -> str:
    b = []
    # Top Card: ColumnTransformer + Pipeline Diagram
    b.append(svg_card(12, 8, 696, 306,
                      "ColumnTransformer + Pipeline Architecture",
                      "Routes 8% NaN numeric descriptors & text categories cleanly inside one .fit()", NAVY))

    # Input Dirty Table
    b.append(f'<rect x="28" y="128" width="144" height="122" rx="8" fill="{WHITE}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<text x="100" y="154" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">df_dirty</text>')
    b.append(f'<text x="100" y="174" text-anchor="middle" font-size="11" fill="{MUTED}">8,438 × 18 cols</text>')
    b.append(f'<line x1="42" y1="184" x2="158" y2="184" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="100" y="206" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">17 num (8% NaN)</text>')
    b.append(f'<text x="100" y="228" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">RingType (str)</text>')

    # Upper numeric branch
    b.append(f'<line x1="172" y1="164" x2="218" y2="128" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="224" y="84" width="256" height="88" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="352" y="106" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">"num" · 17 numeric cols</text>')
    b.append(f'<text x="352" y="128" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">SimpleImputer("median")</text>')
    b.append(f'<text x="352" y="150" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">→ StandardScaler()</text>')

    # Lower categorical branch
    b.append(f'<line x1="172" y1="214" x2="218" y2="242" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="224" y="198" width="256" height="88" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="352" y="220" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">"cat" · ["RingType"]</text>')
    b.append(f'<text x="352" y="242" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">OneHotEncoder(</text>')
    b.append(f'<text x="352" y="262" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">  handle_unknown="ignore")</text>')

    # Merge to Estimator
    b.append(f'<line x1="480" y1="128" x2="522" y2="164" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="480" y1="242" x2="522" y2="214" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="528" y="128" width="164" height="122" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.5"/>')
    b.append(f'<text x="610" y="154" text-anchor="middle" font-size="12.5" fill="{NAVY}">Pipeline Model</text>')
    b.append(f'<line x1="544" y1="166" x2="676" y2="166" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="610" y="192" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Ridge(50): 1.427</text>')
    b.append(f'<text x="610" y="216" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">RF (120) : 1.052</text>')
    b.append(f'<text x="610" y="238" text-anchor="middle" font-size="10.5" fill="{MUTED}">Test RMSE (0 leaks)</text>')

    # Bottom Card: Best-Practice Guardrails
    b.append(svg_card(12, 328, 696, 128, "Two Real-Lab Engineering Guardrails", None, CORAL))
    b.append(f'<rect x="30" y="380" width="322" height="58" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="403" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">SimpleImputer(strategy="median")</text>')
    b.append(f'<text x="191" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Resists skewed lab outliers · fit on train only</text>')

    b.append(f'<rect x="368" y="380" width="322" height="58" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="529" y="403" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">handle_unknown="ignore"</text>')
    b.append(f'<text x="529" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Novel solvent in test → all-zero vector, no crash</text>')
    return svg_wrap("\n".join(b))


def fig_07_kfold_isolation() -> str:
    b = []
    # Top Card: Stage 1 Split
    b.append(svg_card(12, 8, 696, 108, "Stage 1: Seal X_test Before Any Tuning", None, NAVY))
    b.append(f'<rect x="30" y="60" width="516" height="38" rx="6" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="288" y="84" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">80% X_train (6,750 mols) → 5-Fold Mock Exams</text>')
    b.append(f'<rect x="556" y="60" width="134" height="38" rx="6" fill="{CORAL_TINT}" fill-opacity="0.7" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="623" y="84" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">20% SEALED (1,688)</text>')

    # Middle Card: 5-Fold Matrix
    b.append(svg_card(12, 128, 696, 212,
                      "Stage 2: 5-Fold Cross-Validation Inside X_train",
                      "Each fold fits Pipeline strictly on 4 Train blocks and scores 1 Val block", NAVY))
    for f_idx in range(5):
        ry = 194 + f_idx * 26
        b.append(f'<text x="40" y="{ry+15}" font-size="11" font-family="Consolas, monospace" fill="{INK}">Fold {f_idx+1}</text>')
        for col in range(5):
            bx = 104 + col * 86
            is_val = (col == f_idx)
            fc = CORAL if is_val else NAVY_TINT
            sc = CORAL if is_val else NAVY
            tc = WHITE if is_val else NAVY
            lbl = "Val" if is_val else "Train"
            b.append(f'<rect x="{bx}" y="{ry}" width="80" height="20" rx="4" fill="{fc}" fill-opacity="{0.85 if is_val else 0.45}" stroke="{sc}" stroke-width="1"/>')
            b.append(f'<text x="{bx+40}" y="{ry+14}" text-anchor="middle" font-size="10.5" fill="{tc}">{lbl}</text>')
        b.append(f'<text x="552" y="{ry+14}" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">→ RMSE_{f_idx+1}</text>')
    b.append(f'<rect x="614" y="218" width="76" height="84" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="652" y="246" text-anchor="middle" font-size="11" fill="{NAVY}">Mean±Std</text>')
    b.append(f'<text x="652" y="272" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">1.111</text>')
    b.append(f'<text x="652" y="290" text-anchor="middle" font-size="10" fill="{MUTED}">(Test 1.118)</text>')

    # Bottom Card: Splitter Choice
    b.append(svg_card(12, 352, 696, 104, "Pick the Right Splitter for Your Task", None, CORAL))
    splitters = [
        ("KFold(shuffle=True)", "Continuous regression (logS)", NAVY),
        ("StratifiedKFold",     "02b class imbalance ratio",    CORAL),
        ("GroupKFold(groups)",  "Unseen chemical families",     NAVY),
    ]
    for i, (nm, desc, col) in enumerate(splitters):
        sx = 28 + i * 224
        b.append(f'<rect x="{sx}" y="400" width="214" height="44" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{sx+107}" y="418" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{nm}</text>')
        b.append(f'<text x="{sx+107}" y="435" text-anchor="middle" font-size="10.5" fill="{MUTED}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_08_grid_vs_random() -> str:
    b = []
    # Top-Left Card: GridSearchCV 4x4
    b.append(svg_card(12, 8, 340, 272, "GridSearchCV (4 × 4 Lattice)",
                      "16 evals · exact on small discrete grids", NAVY))
    gx, gy, gw, gh = 68, 92, 228, 152
    b.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    # Narrow optimum ellipse between grid columns
    b.append(f'<ellipse cx="{gx+150}" cy="{gy+76}" rx="18" ry="44" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{gx+150}" y="{gy+79}" text-anchor="middle" font-size="10" fill="{CORAL}">Sweet spot</text>')
    for i in range(4):
        for j in range(4):
            px = gx + 28 + i * 56
            py = gy + 22 + j * 36
            b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    b.append(f'<text x="{gx+gw/2}" y="{gy+gh+18}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Param A (rigid 4 values)</text>')

    # Top-Right Card: RandomizedSearchCV 16 samples
    b.append(svg_card(368, 8, 340, 272, "RandomizedSearchCV (16 Samples)",
                      "Covers continuous ranges · finds narrow optima", CORAL))
    rx, ry, rw, rh = 424, 92, 228, 152
    b.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<ellipse cx="{rx+150}" cy="{ry+76}" rx="18" ry="44" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    pts = [(24,32),(48,118),(72,62),(96,24),(112,98),(128,136),(148,54),(152,86),
           (162,112),(184,38),(206,72),(194,126),(38,78),(84,132),(144,22),(210,104)]
    for dx, dy in pts:
        in_sweet = (135 <= dx <= 165 and 40 <= dy <= 115)
        col = CORAL if in_sweet else NAVY_MID
        b.append(f'<circle cx="{rx+dx}" cy="{ry+dy}" r="{5.5 if in_sweet else 4.2}" fill="{col}"/>')
    b.append(f'<text x="{rx+rw/2}" y="{ry+rh+18}" text-anchor="middle" font-size="10.5" fill="{CORAL}">Hits sweet spot in 16 draws!</text>')

    # Bottom Card: Double-underscore syntax & Ex 02e-1 result
    b.append(svg_card(12, 294, 696, 162,
                      "Pipeline step__param Syntax & Exercise 02e-1 Gain", None, NAVY))
    b.append(f'<rect x="30" y="348" width="318" height="90" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="189" y="372" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">"knn__n_neighbors": [3, 5, 10, 20]</text>')
    b.append(f'<text x="189" y="396" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">"knn__weights": ["uniform","distance"]</text>')
    b.append(f'<text x="189" y="422" text-anchor="middle" font-size="10.5" fill="{MUTED}">Double underscore routes param to step "knn"</text>')

    b.append(f'<rect x="366" y="348" width="324" height="90" rx="7" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="528" y="374" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Cell 06 (k=7, uniform) : CV 1.111 | Test 1.118</text>')
    b.append(f'<text x="528" y="400" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">Ex 02e-1 (k=10, dist)  : CV 1.070 | Test 1.084</text>')
    b.append(f'<text x="528" y="424" text-anchor="middle" font-size="10.5" fill="{NAVY}">Distance weighting rewards closer chemical neighbors</text>')
    return svg_wrap("\n".join(b))


def fig_10_group_extrap() -> str:
    b = []
    # Top Card: Homologous Sibling Leak + RDKit Naphthalene vs 2-Methylnaphthalene
    b.append(svg_card(12, 8, 696, 206,
                      "Why Random Split Overestimates: Homologous Sibling Leak",
                      "Meredig et al., Mol. Syst. Des. Eng. 2018 (LOCO-CV): group entire families", CORAL))

    b.append(rdkit_svg_group("c1ccc2ccccc2c1", 28, 68, 130, 82, bond_len=19, stroke_color=NAVY))
    b.append(f'<text x="93" y="164" text-anchor="middle" font-size="11" fill="{NAVY}">Naphthalene</text>')
    b.append(f'<text x="93" y="182" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">Random → Train</text>')

    b.append(f'<text x="184" y="114" text-anchor="middle" font-size="13" fill="{CORAL}">↔</text>')

    b.append(rdkit_svg_group("Cc1ccc2ccccc2c1", 206, 68, 144, 82, bond_len=19, stroke_color=CORAL))
    b.append(f'<text x="278" y="164" text-anchor="middle" font-size="11" fill="{CORAL}">2-Methylnaphthalene</text>')
    b.append(f'<text x="278" y="182" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Random → Test (Leak!)</text>')

    b.append(f'<line x1="364" y1="126" x2="404" y2="126" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="412" y="76" width="276" height="118" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="550" y="102" text-anchor="middle" font-size="12.5" fill="{NAVY}">GroupKFold / LOCO-CV Fix</text>')
    b.append(f'<text x="550" y="126" text-anchor="middle" font-size="11.5" fill="{INK}">Same ring-family ID → packed</text>')
    b.append(f'<text x="550" y="146" text-anchor="middle" font-size="11.5" fill="{INK}">into ONE fold (all Train or all Test)</text>')
    b.append(f'<text x="550" y="174" text-anchor="middle" font-size="10.5" fill="{MUTED}">Mod 05: Bemis–Murcko scaffolds</text>')

    # Bottom Card: Quantitative Validation Ladder
    b.append(svg_card(12, 228, 696, 228,
                      "AqSolDB Random Forest Validation Ladder (Cell 08)",
                      "Extrapolating to large molecules (> 22 heavy atoms) spikes error by +57%", NAVY))

    bars = [
        ("1. Random 5-Fold CV",       0.999, "0.999 ± 0.038", NAVY_MID, "Optimistic (siblings split)"),
        ("2. GroupKFold (5-Fold)",    1.154, "1.154 ± 0.098", NAVY,     "Unseen ring/hetero family"),
        ("3. Size Extrap (>22 atoms)",1.568, "1.568 (+57%!)", CORAL,    "Train ≤22 → Test >22 atoms"),
    ]
    ox, max_w = 216, 286
    for i, (lbl, val, vtxt, col, note) in enumerate(bars):
        y = 298 + i * 48
        bw = (val / 1.75) * max_w
        b.append(f'<text x="{ox-10}" y="{y+18}" text-anchor="end" font-size="11.5" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="{ox}" y="{y}" width="{bw:.1f}" height="24" rx="4" fill="{col}" opacity="0.84"/>')
        b.append(f'<text x="{ox+bw+8:.1f}" y="{y+16}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{vtxt}</text>')
        b.append(f'<text x="{ox+8}" y="{y+36}" font-size="10" fill="{MUTED}">{note}</text>')
    return svg_wrap("\n".join(b))


def fig_12_ad_radar() -> str:
    b = []
    # Left Card: 17D Standardized AD Circle
    b.append(svg_card(12, 8, 286, 448, "17D Standardized Space",
                      "95% Q_95 threshold: d <= 1.77", NAVY))

    cx, cy, rad = 152, 240, 86
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="{NAVY_TINT}" fill-opacity="0.38" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{cx}" y="{cy-rad-12}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">AD Boundary d = 1.77</text>')

    # Training cloud points
    cloud = [(-38,-22),(-18,-44),(12,-35),(36,-14),(-48,14),(-22,32),(18,42),(44,24),(-10,-8),(28,8),(-32,48),(4,-52)]
    for dx, dy in cloud:
        b.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3.2" fill="{NAVY_MID}" opacity="0.65"/>')

    # Probe points
    b.append(f'<circle cx="{cx-10}" cy="{cy+12}" r="5.5" fill="{NAVY}"/>')
    b.append(f'<text x="{cx-10}" y="{cy+28}" text-anchor="middle" font-size="10.5" fill="{NAVY}">Aspirin (0.27)</text>')
    b.append(f'<circle cx="{cx+46}" cy="{cy-42}" r="5.5" fill="{NAVY}"/>')
    b.append(f'<text x="{cx+46}" y="{cy-52}" text-anchor="middle" font-size="10.5" fill="{NAVY}">BTBT (1.39)</text>')
    b.append(f'<circle cx="{cx+82}" cy="{cy+68}" r="5.5" fill="{CORAL}"/>')
    b.append(f'<text x="{cx+54}" y="{cy+86}" text-anchor="middle" font-size="10.5" fill="{CORAL}">C8-BTBT (2.70)</text>')
    b.append(f'<circle cx="{cx-86}" cy="{cy+106}" r="5.5" fill="{CORAL}"/>')
    b.append(f'<text x="{cx-50}" y="{cy+124}" text-anchor="middle" font-size="10.5" fill="{CORAL}">Rubrene (4.23)</text>')

    b.append(f'<rect x="28" y="388" width="254" height="54" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="155" y="409" text-anchor="middle" font-size="10.5" fill="{INK}">Complementary AD metrics:</text>')
    b.append(f'<text x="155" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">Tanimoto FP (Mod 05) · Hat leverage h_ii</text>')

    # Right Card: 4 Probe Molecules with RDKit Structures
    b.append(svg_card(314, 8, 394, 448, "Four Probe Molecules (5-NN Distance)",
                      "Refuse blind extrapolation when d > 1.77", CORAL))

    probes = [
        ("Aspirin", "CC(=O)Oc1ccccc1C(=O)O", 0.27, True,  19),
        ("BTBT",    "c1ccc2c(c1)sc1c2sc2ccccc12", 1.39, True, 18),
        ("C8-BTBT", "CCCCCCCCc1ccc2c(c1)sc1c2sc2ccc(CCCCCCCC)cc12", 2.70, False, 15),
        ("Rubrene", "c1ccc2c(c1)c(-c1ccccc1)c1c(-c3ccccc3)c3ccccc3c(-c3ccccc3)c1c2-c1ccccc1", 4.23, False, 14),
    ]
    for i, (nm, smi, dist, ok, blen) in enumerate(probes):
        py = 72 + i * 94
        col = NAVY if ok else CORAL
        fill = WHITE if ok else CORAL_TINT
        status = "✓ IN-DOMAIN" if ok else "⚠ BLOCKED"
        b.append(f'<rect x="330" y="{py}" width="362" height="84" rx="7" fill="{fill}" fill-opacity="{0.45 if not ok else 1.0}" stroke="{col}" stroke-width="1.2"/>')
        b.append(rdkit_svg_group(smi, 336, py + 4, 156, 76, bond_len=blen, stroke_color=col))
        b.append(f'<text x="504" y="{py+26}" font-size="12.5" fill="{col}">{nm}</text>')
        b.append(f'<text x="504" y="{py+46}" font-size="12" font-family="Consolas, monospace" fill="{INK}">d = {dist:.2f}  |  {status}</text>')
        # Mini distance bar
        bw = min(168.0, (dist / 4.5) * 168.0)
        tx = (1.77 / 4.5) * 168.0
        b.append(f'<rect x="504" y="{py+58}" width="168" height="10" rx="3" fill="{WHITE}" stroke="{BORDER}" stroke-width="0.9"/>')
        b.append(f'<rect x="504" y="{py+58}" width="{bw:.1f}" height="10" rx="3" fill="{col}" opacity="0.82"/>')
        b.append(f'<line x1="{504+tx:.1f}" y1="{py+55}" x2="{504+tx:.1f}" y2="{py+71}" stroke="{INK}" stroke-width="1.4"/>')
    return svg_wrap("\n".join(b))


def fig_13_deployment_trap() -> str:
    b = []
    # Top Card: Bare Estimator Trap
    b.append(svg_card(12, 8, 696, 206,
                      "✗ Bare Estimator Trap: joblib.dump(rf) Alone",
                      "Shipping a naked model breaks silently on unscaled or reordered lab tables", CORAL))
    bad_nodes = [
        (28,  132, "New Lab CSV",     "NaN / swapped cols", BORDER, INK),
        (206, 158, "Unscaled Input",  "No ColumnTransform", CORAL,  CORAL),
        (410, 128, "rf.predict()",    "No AD check!",       CORAL,  CORAL),
        (580, 112, "Silent Garbage",  "Wrong logS!",        CORAL,  CORAL),
    ]
    for i, (x, w, t1, t2, sc, tc) in enumerate(bad_nodes):
        fill = CORAL_TINT if sc == CORAL else WHITE
        b.append(f'<rect x="{x}" y="84" width="{w}" height="68" rx="7" fill="{fill}" fill-opacity="0.5" stroke="{sc}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+w/2}" y="112" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{tc}">{t1}</text>')
        b.append(f'<text x="{x+w/2}" y="134" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
        if i < len(bad_nodes) - 1:
            nx = bad_nodes[i+1][0]
            b.append(f'<line x1="{x+w+2}" y1="118" x2="{nx-4}" y2="118" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="360" y="186" text-anchor="middle" font-size="11.5" fill="{CORAL}">Warning: sklearn pickles can also break across major scikit-learn versions!</text>')

    # Bottom Card: Production Bundle
    b.append(svg_card(12, 230, 696, 226,
                      "✓ Production Bundle: Pipeline + AD + Schema + Version",
                      "Serialize one self-checking bundle with joblib.dump(bundle, 'sol_v1.joblib')", NAVY))

    b.append(f'<rect x="28" y="302" width="290" height="134" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="173" y="324" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">bundle = dict(...)</text>')
    b.append(f'<line x1="42" y1="334" x2="304" y2="334" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="44" y="356" font-size="11" font-family="Consolas, monospace" fill="{INK}">"pipe": pipe_deploy (prep + model)</text>')
    b.append(f'<text x="44" y="378" font-size="11" font-family="Consolas, monospace" fill="{INK}">"sc_ad": sc_ad, "ad_nn": nn</text>')
    b.append(f'<text x="44" y="400" font-size="11" font-family="Consolas, monospace" fill="{INK}">"thresh": 1.77, "cols": feature_cols</text>')
    b.append(f'<text x="44" y="422" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">"sklearn": sklearn.__version__</text>')

    b.append(f'<line x1="318" y1="369" x2="366" y2="369" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="372" y="326" width="132" height="86" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="438" y="356" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">predict_with_ad</text>')
    b.append(f'<text x="438" y="378" text-anchor="middle" font-size="10.5" fill="{MUTED}">1. Enforce df[cols]</text>')
    b.append(f'<text x="438" y="396" text-anchor="middle" font-size="10.5" fill="{MUTED}">2. Check d_5NN ≤ 1.77</text>')

    b.append(f'<line x1="504" y1="348" x2="544" y2="328" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="550" y="302" width="142" height="56" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="621" y="324" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Aspirin (d=0.27)</text>')
    b.append(f'<text x="621" y="344" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">logS = −1.94 ✓</text>')

    b.append(f'<line x1="504" y1="390" x2="544" y2="408" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="550" y="380" width="142" height="56" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="621" y="402" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Rubrene (d=4.23)</text>')
    b.append(f'<text x="621" y="422" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">BLOCKED ⚠</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 02E",
            "ML Pipelines, Validation & Applicability Domain",
            "Leak-Free Preprocessing, Rigorous CV Splits & Out-of-Domain Guardrails (AqSolDB, N = 8,438)",
            "Companion Notebook: 02e_pipelines_validation_and_ad.ipynb",
            "欢迎进入第二章收官课 02e《科研防坑工程：流水线、交叉验证与适用域》。记住一句话：在真实材料 AI 科研和顶刊审稿里，把模型跑通只占百分之三十，另外百分之七十的成败取决于你的验证是否严谨、有没有不小心作弊、以及会不会对越界分子一本正经胡说八道。",
            total
        ),
        roadmap_slide(
            "Lecture 02e Roadmap: Four Research Pitfalls & Fixes",
            [
                ("PART 01", "Pipeline & Leakage", ["Pre-split leakage trap", "Mixed numeric + text tables", "ColumnTransformer routing", "Zero-leakage Pipeline"], NAVY),
                ("PART 02", "CV & Tuning", ["Seal X_test early", "KFold vs. StratifiedKFold", "GridSearchCV tuning", "RandomizedSearchCV"], CORAL),
                ("PART 03", "Group & Size Splits", ["Homologous sibling leak", "GroupKFold (LOCO-CV)", "Size >22 extrap (+57%)", "Module 05 scaffold link"], NAVY),
                ("PART 04", "AD & Deployment", ["5-NN AD radar (Q95=1.77)", "Aspirin/BTBT vs Rubrene", "joblib bundle + schema", "Module 02 ladder recap"], CORAL),
            ],
            "GOAL",
            "Seal test sets early, wrap every .fit() inside Pipeline, test unseen chemical families, and block out-of-domain molecules.",
            "今天这节课专门帮你拆掉四个最容易导致审稿拒稿或实验翻车的大坑：第一部分用 ColumnTransformer 和 Pipeline 从代码机制上封死数据泄漏；第二部分建立训练集、五折模拟考、密封期末考的三段隔离与搜索调参规范；第三部分用结构家族 GroupKFold 和跨尺寸划分做真科研大考；第四部分给模型装上 5-NN 适用域越界报警雷达并规避部署陷阱。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Zero-Leakage Heterogeneous Pipelines",
            "Sealing test sets and handling mixed numeric + categorical lab tables",
            "Data Leakage · SimpleImputer · OneHotEncoder · ColumnTransformer · Pipeline",
            PARTS,
            "第一部分先揭穿最隐蔽也最致命的数据泄漏陷阱，并学习用 ColumnTransformer 和 Pipeline 管好带缺失值和文字类别的真实实验室脏表格。",
            3, total
        ),
        split_slide(
            "Data Leakage: The Silent Score Inflator",
            fig_04_leakage_vs_pipeline(),
            code_panel(
                "02e · Catching Leakage on Pure Noise",
                '''from sklearn.feature_selection import (
    SelectKBest, f_regression,
)
rng = np.random.default_rng(42)
X_n = rng.normal(size=(80, 2000))
y_n = rng.normal(size=80)
# BAD: Select features on ALL data before CV!
X_sel = SelectKBest(f_regression, k=20).fit_transform(
    X_n, y_n)
r2_leak = cross_val_score(
    Ridge(1.0), X_sel, y_n, cv=5).mean()
# GOOD: Fit selector strictly inside each CV fold
pipe = make_pipeline(
    SelectKBest(f_regression, k=20), Ridge(1.0))
r2_clean = cross_val_score(pipe, X_n, y_n, cv=5).mean()''',
                '''Leaky pre-CV R2   = +0.437  (pure white noise!)
Pipeline clean R2 = -0.372  (honest zero signal)''',
                badge="TRAP", accent=CORAL
            ),
            "ZERO LEAKAGE",
            "Any step with .fit() (imputation, scaling, feature selection) must learn parameters solely inside training folds—never on full data.",
            "来看这个令人警醒的实验：80 行乘 2,000 列的纯高斯白噪声，X 和 y 之间没有任何真实关系。如果你在交叉验证前先用全部数据做一次 SelectKBest 特征筛选，5 折交叉验证竟然能刷出虚假的 R² 正 0.437！一旦把特征选择塞进 make_pipeline 内部，让每一折只看训练集选特征，分数立刻恢复诚实的负 0.372。在小样本高维材料数据集上，预处理泄漏是审稿人一抓就拒的硬伤。",
            4, total
        ),
        split_slide(
            "Dirty Lab Tables: ColumnTransformer + Pipeline",
            fig_05_column_transformer(),
            code_panel(
                "02e · Heterogeneous Dirty-Table Pipeline",
                '''num_pipe = make_pipeline(
    SimpleImputer(strategy="median"), StandardScaler()
)
preprocess = ColumnTransformer([
    ("num", num_pipe, feature_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"),
     ["RingType"]),
])
pipe_clean = Pipeline([
    ("prep", preprocess),
    ("model", Ridge(alpha=50.0)),
]).fit(Xd_tr, yd_tr)''',
                '''Dirty Ridge Test RMSE = 1.427
Dirty RF    Test RMSE = 1.052  (Ex 02e-2)''',
                badge="CELL 04", accent=NAVY
            ),
            "MIXED TABLES",
            "ColumnTransformer routes numeric and categorical columns cleanly inside Pipeline—never leaking test stats or crashing on unseen categories.",
            "真实实验室表格常常既有漏测的 NaN 缺失值，又有像溶剂或环类型这样的文字类别列。ColumnTransformer 就像分流阀：数值列走中位数插补加标准化，文字类别列走独热编码并加上 handle_unknown 忽略未知类别防止线上报错；最后用 Pipeline 把预处理和模型焊成一根封闭水管，调用 fit 时只从训练集学习均值、标准差和中位数，从机制上实现零泄漏。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Cross-Validation & Hyperparameter Tuning",
            "Eliminating split luck and test-set overfitting",
            "3-Stage Isolation · KFold vs. StratifiedKFold · GridSearchCV · RandomizedSearchCV",
            PARTS,
            "第二部分解决验证中的另外两大毛病：单次切分靠运气，以及拿着测试集反复调参数导致“测试集过拟合”。",
            6, total
        ),
        split_slide(
            "Three-Stage Isolation & 5-Fold Cross-Validation",
            fig_07_kfold_isolation(),
            code_panel(
                "02e · Leak-Free 5-Fold CV + GridSearchCV",
                '''pipe_knn = Pipeline([
    ("scaler", StandardScaler()),
    ("knn", KNeighborsRegressor()),
])
grid = GridSearchCV(
    pipe_knn,
    param_grid={"knn__n_neighbors": [3, 5, 7, 10, 15]},
    cv=KFold(n_splits=5, shuffle=True, random_state=42),
    scoring="neg_root_mean_squared_error",
    n_jobs=-1,
).fit(X_train, y_train)''',
                '''Best params: {'knn__n_neighbors': 7}
5-Fold CV RMSE = 1.111 | Test RMSE = 1.118''',
                badge="CELL 06", accent=NAVY
            ),
            "SEALED EXAM",
            "Tune hyperparameters strictly inside 5-Fold CV on X_train; touch the sealed X_test exactly once at the very end.",
            "规范科研验证必须遵守三段式隔离：第一步把 20% 的 X_test 锁进保险箱；第二步在 80% 训练集上切出 5 折交叉验证做模拟考，把完整 Pipeline 放进 GridSearchCV 自动挑选最优参数，全程绝对不碰测试集；第三步最后拆封测试集，看到模拟考 1.111 与期末考 1.118 高度一致，说明模型毫无过拟合。如果是 02b 那样的分类任务，记得换成 StratifiedKFold 保持正负样本比例。",
            7, total
        ),
        split_slide(
            "GridSearchCV vs. RandomizedSearchCV",
            fig_08_grid_vs_random(),
            code_panel(
                "02e-1 · Joint Grid & Randomized Search",
                '''param_grid = {
    "knn__n_neighbors": [3, 5, 10, 20],
    "knn__weights": ["uniform", "distance"],
}
g2 = GridSearchCV(
    pipe_knn, param_grid=param_grid,
    cv=KFold(5, shuffle=True, random_state=42),
    scoring="neg_root_mean_squared_error", n_jobs=-1,
).fit(X_train, y_train)
# Larger spaces: RandomizedSearchCV(..., n_iter=20)''',
                '''Best: {'knn__n_neighbors': 10, 'knn__weights': 'distance'}
5-Fold CV RMSE = 1.070 | Test RMSE = 1.084''',
                badge="EX 02E-1", accent=CORAL
            ),
            "SEARCH SMART",
            "Use GridSearchCV for small discrete grids and RandomizedSearchCV for continuous tree/SVR budgets—always with step__param prefixes.",
            "调参传参数名时记住双下划线规则：Pipeline 里的步骤名加上两个下划线再接参数名，例如 knn__weights。同时注意练习 02e-1 的结果：加上距离加权后，kNN 的测试误差从 1.118 降到了 1.084。当超参数变成三四个连续维度（比如随机森林或 XGBoost）时，网格穷举会指数爆炸，这时请换用 RandomizedSearchCV 在相同算力预算内随机撒点，往往更容易命中窄甜区。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "Structure-Family & Size Extrapolation",
            "Why random splits overestimate generalization to novel materials",
            "Homologous Siblings · GroupKFold (LOCO-CV) · HeavyAtomCount > 22 · Scaffold Link",
            PARTS,
            "第三部分直击材料 AI 论文最常见的“审稿人灵魂拷问”：为什么你的模型在随机划分上误差只有 0.999，换一个新化学骨架一测就暴涨？",
            9, total
        ),
        split_slide(
            "GroupKFold & Size Extrapolation: Reality Check",
            fig_10_group_extrap(),
            code_panel(
                "02e · GroupKFold & Size Split (RF)",
                '''rf = RandomForestRegressor(
    n_estimators=100, max_features="sqrt", random_state=42
)
groups = (df["NumAromaticRings"].astype(str) + "_"
          + df["NumAliphaticRings"].astype(str) + "_"
          + (df["NumHeteroatoms"] > 2).astype(str))
s_grp = -cross_val_score(
    rf, X, y, cv=GroupKFold(5), groups=groups,
    scoring="neg_root_mean_squared_error"
)
small = df["HeavyAtomCount"] <= 22
rf.fit(X[small], y[small])''',
                '''1. Random 5-Fold: 0.999 ± 0.038
2. GroupKFold (5): 1.154 ± 0.098
3. Size (>22)    : 1.568  (+57% jump!)''',
                badge="CELL 08", accent=NAVY
            ),
            "HONEST SPLITS",
            "Random CV splits homologous siblings across train and test; GroupKFold (LOCO-CV) and size splits expose true out-of-family risk.",
            "看右侧这组触目惊心的真实验证阶梯：同一个随机森林，随机 5 折交叉验证误差只有 0.999，因为像萘和 2-甲基萘这样的同系物“亲兄弟”被拆散进了训练集和测试集，等于考前刷了原题变式；一旦改用按环结构家族分组的 GroupKFold（对应 Meredig 2018 著名的 LOCO-CV），误差立刻升到 1.154；如果只用重原子数小于等于 22 的小分子去外推预测大分子，误差直接暴涨超过百分之五十到 1.568！第 05 章我们还会用 Bemis-Murcko 分子骨架把家族分组做到原子级精准。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "Applicability Domain & Safe Deployment",
            'Teaching models when to say "I don\'t know" and shipping leak-free pipelines',
            "5-NN Distance Radar · 95% Threshold · Tanimoto / Leverage · joblib Persistence",
            PARTS,
            "第四部分教模型学会“不懂就亮红灯拒答”——给它装上适用域雷达，并打包好一套不翻车的模型持久化部署清单。",
            11, total
        ),
        split_slide(
            "Applicability Domain: 5-NN Out-of-Domain Radar",
            fig_12_ad_radar(),
            code_panel(
                "02e · 5-NN AD Radar on 4 Probe Mols",
                '''sc_ad = StandardScaler().fit(X_train)
X_tr_ad = sc_ad.transform(X_train)

nn = NearestNeighbors(n_neighbors=6).fit(X_tr_ad)
tr_d = nn.kneighbors(X_tr_ad)[0][:, 1:].mean(axis=1)
ad_thresh = np.quantile(tr_d, 0.95)

probe_d = nn.kneighbors(
    sc_ad.transform(X_probes), n_neighbors=5
)[0].mean(axis=1)''',
                '''95% AD threshold = 1.77
Aspirin : 0.27  | ✓ IN-DOMAIN
BTBT    : 1.39  | ✓ IN-DOMAIN
C8-BTBT : 2.70  | ⚠️ OUT-OF-DOMAIN
Rubrene : 4.23  | ⚠️ OUT-OF-DOMAIN''',
                badge="CELL 10", accent=CORAL
            ),
            "KNOW YOUR LIMITS",
            "Never report blind predictions outside training density—flag d_AD > Q95 (or low Tanimoto / high leverage) before wet-lab synthesis.",
            "任何机器学习模型遇到怪胎分子都会硬吐出一个数字，所以必须装上适用域雷达。我们在标准化后的 17 维训练空间里，计算每个训练分子到最近 5 个邻居的平均距离，取 95% 分位数 1.77 作为安全警戒线。测试四个探针分子：常见药物阿司匹林 0.27 和小核 BTBT 1.39 安全通过；而长烷基链有机半导体 C8-BTBT 达到 2.70，超大稠环并四苯衍生物 Rubrene 更是高达 4.23，雷达瞬间亮红灯拦截！实际项目中还可以配合第 05 章的 Tanimoto 指纹相似度或线性模型杠杆值共同把关。",
            12, total
        ),
        split_slide(
            "Model Persistence & Deployment Traps",
            fig_13_deployment_trap(),
            code_panel(
                "02e · Safe Pipeline + AD Serialization",
                '''import joblib, sklearn
pipe_deploy = make_pipeline(
    SimpleImputer(strategy="median"),
    RandomForestRegressor(150, max_features="sqrt",
                          random_state=42),
).fit(X_train, y_train)
bundle = {
    "pipe": pipe_deploy, "sc_ad": sc_ad, "ad_nn": nn,
    "thresh": float(ad_thresh), "cols": feature_cols,
    "sklearn": sklearn.__version__,
}
joblib.dump(bundle, "solubility_v1.joblib")
def predict_with_ad(df_new, b):
    X_in = df_new[b["cols"]].values  # enforce schema!
    d = b["ad_nn"].kneighbors(b["sc_ad"].transform(X_in), 5)[0]
    return b["pipe"].predict(X_in), d.mean(1) <= b["thresh"]''',
                '''Saved bundle (sklearn 1.8.0)
Aspirin: logS = -1.94 [IN-DOMAIN, d=0.27]
Rubrene: BLOCKED      [OUT-OF-DOMAIN, d=4.23 > 1.77]''',
                badge="DEPLOY", accent=NAVY, font_size=12.0
            ),
            "SHIP THE PIPELINE",
            "Never save a bare estimator without its imputer, scaler, column schema, and AD guardrail—and always record your scikit-learn version.",
            "把训练好的模型交给课题组同事或上线网页时，绝对不能只保存一个裸的 RandomForest 或 Ridge！工程部署有四大暗坑：第一，漏存插补器和缩放器导致新数据尺度全乱；第二，新 CSV 列顺序打乱后直接送入 numpy 数组造成特征错位；第三，没有绑定 AD 适用域校验；第四，scikit-learn 跨大版本加载 pickle 极易报错。最稳妥的做法是用 joblib 把完整 Pipeline、AD 检测器、精确列名表 cols 和当前版本号打包成同一个字典保存。",
            13, total
        ),
        summary_slide(
            "Summary: Module 02 Ladder & Anti-Pitfall Checklist",
            [
                ("01 · MODEL LADDER", "AqSolDB RMSE", ["Dummy 2.34 → Ridge 1.39", "kNN 1.12 → RBF-SVR 1.05", "RF 1.015 / XGBoost 1.029"], NAVY),
                ("02 · PIPELINE RULE", "Zero Leakage", ["Seal X_test at split 0", "ColumnTransformer + Pipe", "No pre-split .fit() calls"], CORAL),
                ("03 · HONEST CV", "Match Physics", ["Report 5-Fold Mean ± Std", "GroupKFold for families", "Test size extrapolation"], NAVY),
                ("04 · AD & DEPLOY", "Safe Guardrails", ["5-NN Q95 radar (d=1.77)", "Block C8-BTBT & Rubrene", "joblib bundle + ver pin"], CORAL),
            ],
            "NEXT · 02F & MODULE 03",
            "02f_exercises.ipynb (8 capstone problems) → Module 03: Unsupervised Learning (PCA, t-SNE, UMAP & Clustering)",
            "PRACTICE",
            "Complete Exercises 02e-1 & 02e-2 and 02f_exercises.ipynb to turn leak-free ML validation into muscle memory.",
            "到此，整个第二章监督学习圆满收官！我们一起从 2.34 的哑模型一路打榜到 1.015 的集成树，更重要的是刻下了四条防坑铁律：先封测试集、预处理焊进 Pipeline、按化学家族和尺寸做诚实验证、输出预测必带适用域雷达与完整部署包。请大家完成 02e 随堂练习与 02f 综合通关题，第三章我们将进入无监督学习，探索高维材料空间的降维与聚类！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "02e · ML Pipelines, Validation & Applicability Domain — AI for Materials Science",
        "Slide Overview · 02e Pipelines, Validation & AD",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
