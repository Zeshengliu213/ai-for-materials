#!/usr/bin/env python3
"""Build 02a · Linear Regression, Gradient Descent & Regularization HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · Baseline & OLS"),
    (2, "02 · Gradient Descent"),
    (3, "03 · Bias–Variance"),
    (4, "04 · Regularization"),
]


# ── BESPOKE VECTOR FIGURES FOR 02A ───────────────────────────────────────────

def fig_04_split_3lines() -> str:
    b = []
    # Top Card: Clean AqSolDB Filter & 80/20 Split
    b.append(svg_card(12, 8, 696, 206, "AqSolDB Single-Component Curation & 80/20 Train–Test Split",
                      "Exclude salts & mixtures (SMILES containing '.') before splitting into homework vs. closed-book exam", NAVY))
    # Pipeline boxes: Raw 9482 -> Clean 8438 -> Split 6750 / 1688
    b.append(f'<rect x="30" y="76" width="154" height="58" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="107" y="100" text-anchor="middle" font-size="12.5" fill="{INK}">Raw AqSolDB</text>')
    b.append(f'<text x="107" y="120" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">9,482 rows</text>')

    b.append(f'<line x1="184" y1="105" x2="236" y2="105" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="210" y="95" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">~salts</text>')

    b.append(f'<rect x="242" y="76" width="196" height="58" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="340" y="100" text-anchor="middle" font-size="12.5" fill="{NAVY}">Clean Single-Mol X</text>')
    b.append(f'<text x="340" y="120" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">8,438 × 17 descriptors</text>')

    b.append(f'<line x1="438" y1="105" x2="484" y2="105" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="461" y="95" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">80 / 20</text>')

    # Split stacked bar on right
    b.append(f'<rect x="490" y="76" width="198" height="27" rx="5" fill="{NAVY_TINT}" fill-opacity="0.7" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="589" y="94" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">X_train: 6,750 (80%)</text>')
    b.append(f'<rect x="490" y="107" width="198" height="27" rx="5" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="589" y="125" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">X_test : 1,688 (20%)</text>')

    b.append(f'<text x="360" y="166" text-anchor="middle" font-size="11.5" fill="{INK}">17 RDKit features: MolWt, MolLogP, MolMR, HeavyAtomCount, HDonors/Acceptors, TPSA, Rings...</text>')
    b.append(f'<text x="360" y="190" text-anchor="middle" font-size="11.5" fill="{CORAL}">Iron Rule: X_test stays locked in a vault until final evaluation (random_state=42)</text>')

    # Bottom Card: Universal 3-Line sklearn API
    b.append(svg_card(12, 232, 696, 224, "The Universal 3-Line scikit-learn Pattern (Modules 02–06)",
                      "LinearRegression, Ridge, Lasso, SVR, RandomForest & XGBoost all share this identical API", CORAL))
    steps = [
        (34,  "1 · INSTANTIATE", "model = Algo()",       "Pick blank recipe",   NAVY),
        (262, "2 · FIT (TRAIN)", "model.fit(X_tr, y_tr)", "Learn w &amp; b from data", CORAL),
        (490, "3 · PREDICT",     "y_hat = model.predict(X_te)", "Closed-book exam", NAVY_MID),
    ]
    for i, (x, tag, cmd, sub, col) in enumerate(steps):
        b.append(f'<rect x="{x}" y="306" width="196" height="122" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+98}" y="330" text-anchor="middle" font-size="11" fill="{col}">{tag}</text>')
        b.append(f'<line x1="{x+16}" y1="342" x2="{x+180}" y2="342" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="{x+98}" y="374" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{cmd}</text>')
        b.append(f'<text x="{x+98}" y="406" text-anchor="middle" font-size="11.5" fill="{MUTED}">{sub}</text>')
        if i < 2:
            b.append(f'<line x1="{x+196}" y1="367" x2="{x+224}" y2="367" stroke="{col}" stroke-width="1.6" marker-end="url(#aSlate)"/>')
    return svg_wrap("\n".join(b))


def fig_05_mean_vs_1d() -> str:
    b = []
    # Left Card: Dummy Baseline
    b.append(svg_card(12, 8, 340, 294, "Step 1 · Dummy Mean Baseline",
                      "Guess y_train.mean() = -3.013 for every molecule", CORAL))
    # Axes
    ox1, oy1, pw, ph = 56, 86, 272, 160
    b.append(f'<line x1="{ox1}" y1="{oy1+ph}" x2="{ox1+pw}" y2="{oy1+ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox1}" y1="{oy1}" x2="{ox1}" y2="{oy1+ph}" stroke="{INK}" stroke-width="1.2"/>')
    # Flat mean line
    ym = oy1 + 78
    b.append(f'<line x1="{ox1}" y1="{ym}" x2="{ox1+pw}" y2="{ym}" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="6 4"/>')
    b.append(f'<text x="{ox1+pw-4}" y="{ym-8}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">ŷ = -3.013</text>')
    # Sample points + long rubber-band residuals
    pts_left = [(78, 102), (114, 118), (150, 146), (186, 174), (222, 198), (260, 214), (298, 228)]
    for px, py in pts_left:
        b.append(f'<line x1="{px}" y1="{py}" x2="{px}" y2="{ym}" stroke="{CORAL}" stroke-width="1.3" opacity="0.7"/>')
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    b.append(f'<text x="192" y="266" text-anchor="middle" font-size="11" fill="{MUTED}">MolLogP (ignored!)</text>')
    b.append(f'<text x="192" y="286" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">RMSE = 2.338 (~218× error)</text>')

    # Right Card: 1D Linear Regression
    b.append(svg_card(368, 8, 340, 294, "Step 2 · 1D Linear (MolLogP)",
                      "logS = -0.702 × MolLogP - 1.323", NAVY))
    ox2 = 412
    b.append(f'<line x1="{ox2}" y1="{oy1+ph}" x2="{ox2+pw}" y2="{oy1+ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox2}" y1="{oy1}" x2="{ox2}" y2="{oy1+ph}" stroke="{INK}" stroke-width="1.2"/>')
    # Fitted line from (422, 100) to (672, 224)
    b.append(f'<line x1="422" y1="100" x2="672" y2="224" stroke="{NAVY}" stroke-width="2.4"/>')
    pts_right = [(434, 104, 106), (470, 118, 124), (506, 148, 142), (542, 168, 160), (578, 192, 178), (616, 206, 196), (654, 226, 215)]
    for px, py, py_hat in pts_right:
        b.append(f'<line x1="{px}" y1="{py}" x2="{px}" y2="{py_hat}" stroke="{CORAL}" stroke-width="1.4" opacity="0.8"/>')
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    b.append(f'<text x="548" y="266" text-anchor="middle" font-size="11" fill="{MUTED}">MolLogP (lipophilicity)</text>')
    b.append(f'<text x="548" y="286" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">RMSE = 1.528 | R² = 0.573</text>')

    # Bottom Card: Real AqSolDB Anchor Molecules (Ethanol vs Pyrene)
    b.append(svg_card(12, 316, 696, 140, "Physical Intuition on Real AqSolDB Molecules: ΔRMSE = 1.0 ≈ 10× Solubility", None, NAVY))
    b.append(f'<rect x="30" y="366" width="316" height="76" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("CCO", 38, 372, 94, 62, bond_len=19, stroke_color=NAVY))
    b.append(f'<text x="142" y="392" font-size="12.5" fill="{NAVY}">Ethanol (hydrophilic)</text>')
    b.append(f'<text x="142" y="413" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">MolLogP =  0.00</text>')
    b.append(f'<text x="142" y="431" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">logS    = +1.23</text>')

    b.append(f'<rect x="374" y="366" width="314" height="76" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("c1cc2ccc3cccc4ccc(c1)c2c34", 380, 368, 108, 70, bond_len=15, stroke_color=CORAL))
    b.append(f'<text x="498" y="392" font-size="12.5" fill="{CORAL}">Pyrene (lipophilic PAH)</text>')
    b.append(f'<text x="498" y="413" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">MolLogP = +4.58</text>')
    b.append(f'<text x="498" y="431" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">logS    = -6.18</text>')
    return svg_wrap("\n".join(b))


def fig_07_grad_descent() -> str:
    b = []
    # Left Card: Smooth MSE Loss Bowl with lr=0.15 Trajectory
    b.append(svg_card(12, 8, 434, 446, "MSE Loss Bowl L(w, b): Blindfolded Downhill Walk",
                      "Start (1.2, 1.5) → 30 steps @ lr=0.15 → (-1.727, -3.013)", NAVY))
    # Bowl curve (parabola)
    ox, oy = 46, 110
    b.append(f'<line x1="56" y1="364" x2="424" y2="364" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="56" y1="364" x2="56" y2="96" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<text x="240" y="388" text-anchor="middle" font-size="11.5" fill="{MUTED}">Weight w (standardized slope)</text>')
    b.append(f'<text x="40" y="230" text-anchor="middle" font-size="11.5" fill="{MUTED}" transform="rotate(-90 40 230)">MSE Loss L(w, b)</text>')

    # Parabola centered at x=220, y=336
    b.append(f'<path d="M 76 118 Q 220 554 396 118" fill="none" stroke="{NAVY_MID}" stroke-width="2.2"/>')
    # Minimum bowl bottom
    b.append(f'<circle cx="220" cy="336" r="6" fill="{NAVY}"/>')
    b.append(f'<text x="220" y="356" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">min: (-1.727, -3.013)</text>')

    # Smooth GD steps from right wall (372, 166) down to (220, 336)
    gd_pts = [(372, 166), (318, 258), (274, 308), (242, 329), (225, 335)]
    for i in range(len(gd_pts) - 1):
        x1, y1 = gd_pts[i]
        x2, y2 = gd_pts[i + 1]
        b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    for idx, (px, py) in enumerate(gd_pts):
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{CORAL if idx == 0 else WHITE}" stroke="{CORAL}" stroke-width="1.8"/>')
    b.append(f'<text x="342" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Start (1.2, 1.5)</text>')
    b.append(f'<text x="230" y="422" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">w &lt;- w - lr * (2/n) Σ (ŷ - y) x</text>')

    # Top-right Card: lr=0.01 too small
    b.append(svg_card(460, 8, 248, 214, "lr = 0.01 (Too Small)", "Crawls slowly; misses bottom", NAVY_MID))
    b.append(f'<path d="M 488 92 Q 584 268 680 92" fill="none" stroke="{BORDER}" stroke-width="1.8"/>')
    small_pts = [(662, 122), (652, 136), (642, 148), (634, 157)]
    for i in range(len(small_pts) - 1):
        b.append(f'<line x1="{small_pts[i][0]}" y1="{small_pts[i][1]}" x2="{small_pts[i+1][0]}" y2="{small_pts[i+1][1]}" stroke="{NAVY}" stroke-width="1.6"/>')
    for px, py in small_pts:
        b.append(f'<circle cx="{px}" cy="{py}" r="3.8" fill="{NAVY}"/>')
    b.append(f'<text x="584" y="204" text-anchor="middle" font-size="11" fill="{MUTED}">30 steps stop halfway down</text>')

    # Bottom-right Card: lr=0.98 too large
    b.append(svg_card(460, 238, 248, 216, "lr = 0.98 (Too Large!)", "Overshoots & bounces wildly", CORAL))
    b.append(f'<path d="M 488 322 Q 584 498 680 322" fill="none" stroke="{BORDER}" stroke-width="1.8"/>')
    zig = [(662, 352), (506, 352), (668, 340), (500, 338)]
    for i in range(len(zig) - 1):
        b.append(f'<line x1="{zig[i][0]}" y1="{zig[i][1]}" x2="{zig[i+1][0]}" y2="{zig[i+1][1]}" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="4 2" marker-end="url(#aCoral)"/>')
    for px, py in zig:
        b.append(f'<circle cx="{px}" cy="{py}" r="3.8" fill="{CORAL}"/>')
    b.append(f'<text x="584" y="436" text-anchor="middle" font-size="11" fill="{CORAL}">Bouncing across bowl walls!</text>')
    return svg_wrap("\n".join(b))


def fig_08_normal_vs_gd() -> str:
    b = []
    # Left Card: Normal Equation
    b.append(svg_card(12, 8, 340, 446, "Closed-Form Normal Equation",
                      "Solve gradient = 0 analytically in 1 matrix jump", CORAL))
    b.append(f'<rect x="32" y="80" width="300" height="58" rx="7" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="106" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">θ* = (X̃ᵀX̃)⁻¹ X̃ᵀ y</text>')
    b.append(f'<text x="182" y="126" text-anchor="middle" font-size="11" fill="{MUTED}">Augmented X̃ = [1, X]</text>')

    items_left = [
        ("Complexity:", "O(d³) matrix inversion", INK),
        ("d = 17:", "Instant (&lt; 1 ms)", NAVY),
        ("d = 50,000:", "10¹⁴ ops — RAM blowup!", CORAL),
        ("Collinearity:", "det(XᵀX) → 0 (singular)", CORAL),
        ("17D AqSolDB:", "cond = 6.75e15 (singular!)", CORAL),
    ]
    for i, (k, v, col) in enumerate(items_left):
        y = 172 + i * 44
        b.append(f'<rect x="32" y="{y-18}" width="300" height="34" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="42" y="{y+3}" font-size="11" fill="{MUTED}">{k}</text>')
        b.append(f'<text x="322" y="{y+3}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{v}</text>')
    b.append(f'<text x="182" y="424" text-anchor="middle" font-size="11.5" fill="{CORAL}">Fails on nonlinear &amp; deep nets (no closed form)</text>')

    # Right Card: Iterative Gradient Descent
    b.append(svg_card(368, 8, 340, 446, "Iterative Gradient Descent",
                      "Small cheap steps — scales to millions of weights", NAVY))
    b.append(f'<rect x="388" y="80" width="300" height="58" rx="7" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="106" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">θ ← θ - η ∇L(θ)</text>')
    b.append(f'<text x="538" y="126" text-anchor="middle" font-size="11" fill="{MUTED}">No matrix inverse required</text>')

    items_right = [
        ("Complexity:", "O(n·d) per step (linear)", NAVY),
        ("d = 50,000:", "Scales via mini-batch", NAVY),
        ("Collinearity:", "No inverse → stable", NAVY),
        ("Deep Learning:", "CNNs, Transformers, GNNs", NAVY),
        ("Trade-off:", "Pick learning rate η (lr)", INK),
    ]
    for i, (k, v, col) in enumerate(items_right):
        y = 172 + i * 44
        b.append(f'<rect x="388" y="{y-18}" width="300" height="34" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="398" y="{y+3}" font-size="11" fill="{MUTED}">{k}</text>')
        b.append(f'<text x="678" y="{y+3}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{v}</text>')
    b.append(f'<text x="538" y="424" text-anchor="middle" font-size="11.5" fill="{NAVY}">Universal engine of modern AI &amp; materials DL</text>')
    return svg_wrap("\n".join(b))


def fig_10_bias_variance() -> str:
    b = []
    # Top Left: d=1 Underfitting
    b.append(svg_card(12, 8, 340, 206, "d = 1 · Underfitting (High Bias)",
                      "Train 1.309 | Test 1.436 (too stiff)", NAVY_MID))
    b.append(f'<line x1="42" y1="184" x2="326" y2="184" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="42" y1="184" x2="42" y2="80" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="54" y1="98" x2="314" y2="168" stroke="{NAVY}" stroke-width="2.2"/>')
    for px, py in [(66, 118), (102, 102), (144, 112), (186, 128), (228, 152), (270, 166), (304, 154)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="4" fill="{CORAL}"/>')
    b.append(f'<text x="184" y="202" text-anchor="middle" font-size="11" fill="{MUTED}">Misses curvature; high error on both train &amp; test</text>')

    # Top Right: d=8 Overfitting
    b.append(svg_card(368, 8, 340, 206, "d = 8 · Overfitting (High Variance)",
                      "Train 1.098 | Test 2.387 (memorized noise!)", CORAL))
    b.append(f'<line x1="398" y1="184" x2="682" y2="184" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="398" y1="184" x2="398" y2="80" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<path d="M 412 138 C 434 74, 444 136, 458 102 C 478 66, 488 158, 504 112 C 522 172, 534 118, 550 128 C 572 176, 588 134, 608 152 C 626 184, 646 150, 668 166" fill="none" stroke="{CORAL}" stroke-width="2.1"/>')
    for px, py in [(422, 118), (458, 102), (504, 112), (550, 128), (596, 152), (636, 166), (666, 154)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="4" fill="{NAVY}"/>')
    b.append(f'<text x="540" y="202" text-anchor="middle" font-size="11" fill="{CORAL}">Wild roller-coaster explodes on unseen test points</text>')

    # Bottom Card: Bias-Variance U-Curve + Irreducible Noise Floor
    b.append(svg_card(12, 228, 696, 228, "Bias–Variance U-Curve (N = 45): E[(y - f̂)²] = Bias² + Var + σ²_noise", None, NAVY))
    ox, oy, pw, ph = 84, 290, 560, 128
    b.append(f'<line x1="{ox}" y1="{oy+ph}" x2="{ox+pw}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')

    # Noise floor dashed line (y = oy + ph - 22 = 396)
    yf = oy + ph - 22
    b.append(f'<line x1="{ox}" y1="{yf}" x2="{ox+pw}" y2="{yf}" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    b.append(f'<text x="{ox+8}" y="{yf+13}" text-anchor="start" font-size="10.5" fill="{MUTED}">Irreducible lab noise floor σ_noise ≈ 0.52 logS</text>')

    # Train curve (monotonically down)
    tr_pts = [(130, 354), (275, 356), (440, 368), (590, 374)]
    b.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in tr_pts)}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    # Test curve (U-turn up to d=8)
    te_pts = [(130, 344), (275, 347), (440, 343), (590, 286)]
    b.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in te_pts)}" fill="none" stroke="{CORAL}" stroke-width="2.4"/>')

    degs = [("d=1", 130, "1.309", "1.436"), ("d=2 (sweet spot)", 275, "1.291", "1.406"), ("d=5", 440, "1.148", "1.447"), ("d=8 (blowup!)", 590, "1.098", "2.387")]
    for i, (dlbl, dx, trv, tev) in enumerate(degs):
        b.append(f'<circle cx="{dx}" cy="{tr_pts[i][1]}" r="4.5" fill="{NAVY}"/>')
        b.append(f'<circle cx="{dx}" cy="{te_pts[i][1]}" r="5" fill="{CORAL}"/>')
        b.append(f'<text x="{dx}" y="{oy+ph+16}" text-anchor="middle" font-size="11.5" fill="{CORAL if i==3 else (NAVY if i==1 else INK)}">{dlbl}</text>')
        b.append(f'<text x="{dx}" y="{te_pts[i][1]-10}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{tev}</text>')
    b.append(f'<text x="130" y="372" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">Train 1.309</text>')
    b.append(f'<text x="590" y="362" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">Train 1.098</text>')
    return svg_wrap("\n".join(b))


def fig_12_collinearity() -> str:
    b = []
    # Top Card: 17D OLS Weight Tug-of-War
    b.append(svg_card(12, 8, 696, 268, "17D OLS Collinearity Tug-of-War (Test RMSE = 1.379 | R² = 0.652)",
                      "Correlated size descriptors (r = 0.94) cancel each other with wild ± weights", CORAL))
    # Correlation pills
    b.append(f'<rect x="34" y="72" width="302" height="26" rx="13" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="185" y="89" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">corr(MolWt, HeavyAtomCount) = 0.943</text>')
    b.append(f'<rect x="364" y="72" width="322" height="26" rx="13" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="525" y="89" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">corr(MolWt, NumValenceElectrons) = 0.940</text>')

    # Diverging bar chart centered at x=428
    cx0 = 428
    b.append(f'<line x1="{cx0}" y1="112" x2="{cx0}" y2="262" stroke="{INK}" stroke-width="1.3"/>')
    weights = [
        ("LabuteASA",           -2.888),
        ("NumValenceElectrons", +2.237),
        ("MolMR",               +1.795),
        ("MolLogP",             -1.671),
        ("HeavyAtomCount",      -1.508),
    ]
    for i, (nm, w) in enumerate(weights):
        y = 122 + i * 28
        bw = (abs(w) / 3.0) * 145
        col = NAVY if w > 0 else CORAL
        b.append(f'<text x="176" y="{y+14}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        if w > 0:
            b.append(f'<rect x="{cx0}" y="{y+1}" width="{bw:.1f}" height="17" rx="3" fill="{col}" fill-opacity="0.8"/>')
            b.append(f'<text x="{cx0+bw+8:.1f}" y="{y+14}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">+{w:.2f}</text>')
        else:
            b.append(f'<rect x="{cx0-bw:.1f}" y="{y+1}" width="{bw:.1f}" height="17" rx="3" fill="{col}" fill-opacity="0.8"/>')
            b.append(f'<text x="{cx0-bw-8:.1f}" y="{y+14}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{w:.2f}</text>')

    # Bottom Card: Anti-Leakage Firewall
    b.append(svg_card(12, 292, 696, 164, "Anti-Leakage Iron Rule: Fit StandardScaler on X_train ONLY!",
                      "Scaling before train_test_split leaks test mean & std into training", NAVY))
    b.append(f'<rect x="34" y="362" width="302" height="74" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="185" y="388" text-anchor="middle" font-size="12" fill="{NAVY}">✓ Correct (Zero Leakage)</text>')
    b.append(f'<text x="185" y="409" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">scaler.fit_transform(X_train)</text>')
    b.append(f'<text x="185" y="426" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">scaler.transform(X_test)</text>')

    b.append(f'<rect x="364" y="362" width="322" height="74" rx="7" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="525" y="388" text-anchor="middle" font-size="12" fill="{CORAL}">✗ Data Leakage Trap</text>')
    b.append(f'<text x="525" y="409" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">scaler.fit_transform(X_all)</text>')
    b.append(f'<text x="525" y="426" text-anchor="middle" font-size="11" fill="{CORAL}">Exam statistics leaked before split!</text>')
    return svg_wrap("\n".join(b))


def fig_13_ridge_lasso() -> str:
    b = []
    # Left Card: Ridge (L2)
    b.append(svg_card(12, 8, 340, 326, "Ridge (L2): Circular Penalty",
                      "Smoothly shrinks all weights; keeps all 17 features", NAVY))
    # Contours + Circle centered at (182, 164)
    cx, cy = 182, 174
    b.append(f'<line x1="62" y1="{cy}" x2="302" y2="{cy}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="{cx}" y1="84" x2="{cx}" y2="264" stroke="{BORDER}" stroke-width="1"/>')
    # L2 circle
    b.append(f'<circle cx="{cx}" cy="{cy}" r="50" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="2"/>')
    # Loss ellipse touching circle off-axis
    b.append(f'<ellipse cx="242" cy="112" rx="46" ry="26" transform="rotate(-25 242 112)" fill="none" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    b.append(f'<ellipse cx="242" cy="112" rx="28" ry="15" transform="rotate(-25 242 112)" fill="none" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<circle cx="218" cy="138" r="5" fill="{CORAL}"/>')
    b.append(f'<text x="228" y="156" font-size="10.5" fill="{CORAL}">non-zero (w₁, w₂)</text>')
    b.append(f'<text x="182" y="286" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">w* = (XᵀX + nαI)⁻¹ Xᵀy</text>')
    b.append(f'<text x="182" y="308" text-anchor="middle" font-size="11" fill="{MUTED}">+nαI anti-slip mat: max|w| 2.89 → 1.62</text>')

    # Right Card: Lasso (L1)
    b.append(svg_card(368, 8, 340, 326, "Lasso (L1): Diamond Penalty",
                      "Sharp corners hit axes → exact zeros (feature pruning)", CORAL))
    cx2, cy2 = 538, 174
    b.append(f'<line x1="418" y1="{cy2}" x2="658" y2="{cy2}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="{cx2}" y1="84" x2="{cx2}" y2="264" stroke="{BORDER}" stroke-width="1"/>')
    # L1 diamond
    b.append(f'<polygon points="{cx2},{cy2-54} {cx2+54},{cy2} {cx2},{cy2+54} {cx2-54},{cy2}" fill="{CORAL_TINT}" fill-opacity="0.7" stroke="{CORAL}" stroke-width="2"/>')
    b.append(f'<ellipse cx="598" cy="112" rx="44" ry="24" transform="rotate(-20 598 112)" fill="none" stroke="{NAVY}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    b.append(f'<ellipse cx="598" cy="112" rx="26" ry="14" transform="rotate(-20 598 112)" fill="none" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<circle cx="{cx2}" cy="{cy2-54}" r="5.5" fill="{NAVY}"/>')
    b.append(f'<text x="{cx2+10}" y="{cy2-58}" font-size="10.5" fill="{NAVY}">corner hit: w₁ = 0!</text>')
    b.append(f'<text x="538" y="286" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Lasso(0.05): 9/17 zeroed</text>')
    b.append(f'<text x="538" y="308" text-anchor="middle" font-size="11" fill="{MUTED}">ElasticNet blends L1 + L2 (8/17 zeroed)</text>')

    # Bottom Card: Literature Case Studies
    b.append(svg_card(12, 348, 696, 108, "Landmark Materials Papers Using Regularized Linear Models", None, NAVY))
    b.append(f'<rect x="32" y="396" width="318" height="46" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="191" y="415" text-anchor="middle" font-size="11.5" fill="{NAVY}">Severson et al., Nature Energy (2019)</text>')
    b.append(f'<text x="191" y="433" text-anchor="middle" font-size="10.5" fill="{MUTED}">ElasticNet predicts Li-ion cycle life (9.1% err)</text>')

    b.append(f'<rect x="370" y="396" width="318" height="46" rx="6" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="529" y="415" text-anchor="middle" font-size="11.5" fill="{CORAL}">Ghiringhelli et al., PRL (2015)</text>')
    b.append(f'<text x="529" y="433" text-anchor="middle" font-size="10.5" fill="{MUTED}">Lasso picks 2 descriptors → 100% RS/ZB split</text>')
    return svg_wrap("\n".join(b))


def fig_14_exercises() -> str:
    b = []
    # Top Card: Exercise 02a-1 Lasso Sparsity Sweep
    b.append(svg_card(12, 8, 696, 212, "Exercise 02a-1 · Chemical Feature Pruning via Lasso α",
                      "Increasing α from 0.05 to 0.20 drops redundant descriptors down to 4 core drivers", NAVY))
    b.append(f'<rect x="34" y="80" width="290" height="120" rx="8" fill="{WHITE}" stroke="{NAVY_MID}" stroke-width="1.2"/>')
    b.append(f'<text x="179" y="106" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">Lasso(alpha = 0.05)</text>')
    b.append(f'<text x="179" y="130" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Test RMSE = 1.399</text>')
    b.append(f'<text x="179" y="152" text-anchor="middle" font-size="11.5" fill="{MUTED}">9/17 zeroed · 8 survivors</text>')
    b.append(f'<text x="179" y="178" text-anchor="middle" font-size="10.5" fill="{MUTED}">Keeps HDonors, Heteroatoms, RotBonds...</text>')

    b.append(f'<line x1="328" y1="140" x2="386" y2="140" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="357" y="128" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">4× α</text>')

    b.append(f'<rect x="392" y="80" width="294" height="120" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="539" y="106" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">Lasso(alpha = 0.20)</text>')
    b.append(f'<text x="539" y="130" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Test RMSE = 1.451</text>')
    b.append(f'<text x="539" y="152" text-anchor="middle" font-size="11.5" fill="{CORAL}">13/17 zeroed · 4 survivors</text>')
    b.append(f'<text x="539" y="178" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">MolWt, MolLogP, AromRings, RingCount</text>')

    # Bottom Card: Exercise 02a-2 Small-N 170D Rescue
    b.append(svg_card(12, 236, 696, 220, "Exercise 02a-2 · Small-N (N = 250) × 170D Poly2: OLS Collapse vs. Ridge Rescue",
                      "When p = 170 approaches N = 250, unregularized OLS memorizes noise; Ridge restores generalization", CORAL))
    # Horizontal bars comparing Test RMSE
    b.append(f'<text x="196" y="328" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">170D OLS (N=250)</text>')
    b.append(f'<rect x="210" y="310" width="410" height="26" rx="4" fill="{CORAL}" fill-opacity="0.82"/>')
    b.append(f'<text x="630" y="328" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">5.352</text>')
    b.append(f'<text x="220" y="327" font-size="11" font-family="Consolas, monospace" fill="{WHITE}">Train = 0.590 (extreme overfit!)</text>')

    b.append(f'<text x="196" y="384" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">170D Ridge(120)</text>')
    b.append(f'<rect x="210" y="366" width="115" height="26" rx="4" fill="{NAVY}" fill-opacity="0.85"/>')
    b.append(f'<text x="335" y="384" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">Test RMSE = 1.498 (Train = 1.246)</text>')

    b.append(f'<text x="360" y="434" text-anchor="middle" font-size="11.5" fill="{MUTED}">Wrap StandardScaler → PolynomialFeatures(2) → Ridge(120) inside make_pipeline() for zero leakage</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 02A",
            "Linear Regression, Gradient Descent & Regularization",
            "Dummy Baseline · 1D/17D OLS · Gradient Descent · Bias–Variance · Ridge & Lasso (AqSolDB, N = 8,438)",
            "Companion Notebook: 02a_regression_and_regularization.ipynb",
            "欢迎进入第二章监督学习首节 02a！这一讲不搞公式轰炸，我们直接用 8,438 个纯净 AqSolDB 分子的水溶解度预测为主线，依次打通基线、线性回归、梯度下降、过拟合 U 型曲线以及 Ridge 与 Lasso 正则化。",
            total,
        ),
        roadmap_slide(
            "Lecture 02a Roadmap: From Mean Guess to Regularized Models",
            [
                ("PART 01", "Baseline & OLS", ["8,438 clean molecules", "Universal 3-line sklearn API", "Dummy 2.338 → 1D 1.528"], NAVY),
                ("PART 02", "Gradient Descent", ["MSE loss bowl L(w, b)", "6-line NumPy GD loop", "Normal Eq O(d³) limit"], CORAL),
                ("PART 03", "Bias–Variance", ["Poly d=1..8 on N=45", "Test blowup at d=8 (2.387)", "Irreducible lab noise σ²"], NAVY),
                ("PART 04", "Regularization", ["17D OLS collinearity trap", "Ridge L2 anti-slip mat", "Lasso L1 feature pruning"], CORAL),
            ],
            "CORE GOAL",
            "Predict aqueous solubility logS from molecular descriptors using sklearn's 3-line API while defeating overfitting and collinearity.",
            "本节路线图分四大块：先从闭眼猜均值的 2.338 及格线起步，用 MolLogP 直线把误差压到 1.528；接着揭秘核心引擎梯度下降；第三部分亲眼见证 8 次多项式过拟合；最后用 Ridge 和 Lasso 治好 17 维特征共线性拔河。",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01", "Baselines & Linear Regression",
            "Setting a honest mean baseline before fitting our first molecular descriptor line",
            "Clean AqSolDB (8,438) · 80/20 split · Universal 3-line sklearn API · Dummy vs. 1D OLS",
            PARTS,
            "进入第一部分：在训练任何复杂模型前，必须先划定“闭眼猜均值”的及格线，再用单个物理描述符看看直线模型能把溶解度误差压低多少。",
            3, total,
        ),
        split_slide(
            "AqSolDB Clean Split & The Universal 3-Line sklearn Pattern",
            fig_04_split_3lines(),
            code_panel(
                "02a · Data Clean, Split & 3-Line API",
                '''salts = df_raw["SMILES"].str.contains(r"\\.", na=False)
cols = feature_cols + ["Solubility"]
df = df_raw[~salts].dropna(subset=cols)
X, y = df[feature_cols].values, df["Solubility"].values

X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.2, random_state=42
)
# Universal 3-line scikit-learn pattern:
model = LinearRegression()
model.fit(X_tr, y_tr)
y_pred = model.predict(X_te)''',
                '''Clean: 8438 × 17 | Train: 6750 | Test: 1688
y_train.mean() = -3.013 (log mol/L)''',
                badge="CELL 04", accent=NAVY,
            ),
            "UNIVERSAL API",
            "Every scikit-learn estimator—from OLS to Random Forests—shares model = Algo() → .fit(train) → .predict(test); always lock X_test out.",
            "首先过滤掉含点号的盐类与混合物，留下 8,438 个纯净单组分分子按 8:2 拆成平时作业和闭卷考卷。记住贯穿全课的 sklearn 万能三行：选定算法、在训练集 fit、在测试集 predict。",
            4, total,
        ),
        split_slide(
            "Dummy Mean Baseline vs. 1D Linear Regression (MolLogP)",
            fig_05_mean_vs_1d(),
            code_panel(
                "02a · Baseline vs. 1D MolLogP",
                '''# Step 1: Dummy mean baseline
y_dum = np.full_like(y_te, fill_value=y_tr.mean())
rmse_d = root_mean_squared_error(y_te, y_dum)
r2_d = r2_score(y_te, y_dum)
print(f"Dummy | RMSE={rmse_d:.3f} | R2={r2_d:.3f}")

# Step 2: 1D Linear Regression (MolLogP only)
j = feature_cols.index("MolLogP")
m1 = LinearRegression().fit(X_tr[:, [j]], y_tr)
yp = m1.predict(X_te[:, [j]])
rmse_1 = root_mean_squared_error(y_te, yp)
r2_1 = r2_score(y_te, yp)
w, b = m1.coef_[0], m1.intercept_
print(f"1D    | RMSE={rmse_1:.3f} | R2={r2_1:.3f}")
print(f"logS = {w:.3f}*MolLogP + {b:.3f}")''',
                '''Dummy | RMSE=2.338 | R2=-0.000
1D    | RMSE=1.528 | R2=0.573
logS = -0.702*MolLogP + -1.323''',
                badge="CELL 04", accent=CORAL,
            ),
            "FIRST BASELINE",
            "RMSE = 1.0 corresponds to ~10× error in molar solubility; a single lipophilicity feature cuts RMSE from 2.338 (~218×) to 1.528.",
            "注意 RMSE 等于 1 约等于 10 倍浓度误差：闭眼猜均值负 3.013 的 RMSE 高达 2.338，相当于猜错 218 倍！而仅仅引入亲脂性描述符 MolLogP 画一条直线，就把误差直接砍到 1.528，R 方达到 0.573。",
            5, total,
        ),
        section_divider_slide(
            2, "PART 02", "Gradient Descent & Normal Equation",
            "How computers automatically walk downhill to the bottom of the MSE loss bowl",
            "MSE Loss L(w, b) · Learning rate lr · 6-line NumPy GD · Normal Equation O(d³) limit",
            PARTS,
            "进入第二部分：电脑到底是怎么自动找到误差最小的那条直线的？我们来拆解整个 AI 时代的核心引擎——梯度下降，并对比解析正规方程的局限。",
            6, total,
        ),
        split_slide(
            "MSE Loss Bowl & 6-Line NumPy Gradient Descent",
            fig_07_grad_descent(),
            code_panel(
                "02a · 6-Line Hand-Coded Gradient Descent",
                '''xj = X_tr[:, j]
x_std = (xj - xj.mean()) / xj.std()
w, b, lr = 1.2, 1.5, 0.15

for _ in range(30):
    err = (w * x_std + b) - y_tr
    w -= lr * (2.0 * np.mean(err * x_std))
    b -= lr * (2.0 * np.mean(err))

sk = LinearRegression().fit(x_std[:, None], y_tr)
ws, bs = sk.coef_[0], sk.intercept_
print(f"GD 30 steps  : w={w:.5f}, b={b:.5f}")
print(f"sklearn exact: w={ws:.5f}, b={bs:.5f}")''',
                '''GD 30 steps  : w=-1.72740, b=-3.01253
sklearn exact: w=-1.72746, b=-3.01263''',
                badge="CELL 06", accent=NAVY,
            ),
            "CORE OPTIMIZER",
            "Minimizing MSE slides down a smooth bowl via w -= lr * grad; 30 steps of 6-line NumPy match sklearn's exact solution to 4 decimals.",
            "把均方误差想象成一个光滑的大碗，每次沿负梯度方向迈出步长 lr。学习率太小（0.01）30 步走不到碗底，太大（0.98）会在碗壁来回乱飞；而取 0.15 时，6 行纯 NumPy 代码 30 步就精确收敛到 sklearn 碗底！",
            7, total,
        ),
        split_slide(
            "Normal Equation vs. Iterative Gradient Descent",
            fig_08_normal_vs_gd(),
            code_panel(
                "02a · Matrix Conditioning Check",
                '''# Compare condition numbers of X_aug.T @ X_aug
ones = np.ones(len(X_tr))
X_1d = np.column_stack([ones, X_tr_s[:, 1]])
X_17 = np.column_stack([ones, X_tr_s])

cond_1d = np.linalg.cond(X_1d.T @ X_1d)
cond_17 = np.linalg.cond(X_17.T @ X_17)
print(f"1D  cond(X^T X) = {cond_1d:.2f}")
print(f"17D cond(X^T X) = {cond_17:.2e} (singular!)")''',
                '''1D  cond(X^T X) = 1.00
17D cond(X^T X) = 6.75e+15  (singular!)''',
                badge="CELL 05", accent=CORAL,
            ),
            "SCALE & STABILITY",
            "Matrix inversion (XᵀX)⁻¹ costs O(d³) and explodes under collinearity—so high-dimensional ML and neural nets rely on Gradient Descent.",
            "既然正规方程能一步求逆算出解析解，为什么还要迭代梯度下降？实测一下 17 维特征矩阵的条件数高达 6.75 乘 10 的 15 次方，因为环数之和等共线性导致矩阵奇异，而且求逆代价 O(d³) 无法扩展到神经网络。",
            8, total,
        ),
        section_divider_slide(
            3, "PART 03", "Bias–Variance Tradeoff",
            "Why bending a polynomial curve too hard memorizes lab noise and fails the exam",
            "Underfitting (d=1) · Overfitting (d=8) · Bias² + Var + σ²_noise · Irreducible noise floor",
            PARTS,
            "进入第三部分：既然直线太死板，换成高次多项式曲线是不是越弯越准？我们在 45 个小样本分子上亲自测试一次，认识过拟合与不可约实验噪声天花板。",
            9, total,
        ),
        split_slide(
            "Underfitting vs. Overfitting & Bias–Variance U-Curve",
            fig_10_bias_variance(),
            code_panel(
                "02a · Polynomial Degree Scan (N = 45)",
                '''rng = np.random.default_rng(12)
sub = rng.choice(in_tr, 45, replace=False)
xtr = x_std[sub].reshape(-1, 1)
xte = x_te_std[in_te].reshape(-1, 1)
for d in [1, 2, 5, 8]:
    pipe = make_pipeline(
        PolynomialFeatures(d), LinearRegression()
    ).fit(xtr, y_tr[sub])
    tr_r = root_mean_squared_error(
        y_tr[sub], pipe.predict(xtr))
    te_r = root_mean_squared_error(
        y_te[in_te], pipe.predict(xte))
    print(f"d={d} | Train={tr_r:.3f} | Test={te_r:.3f}")''',
                '''d=1 | Train=1.309 | Test=1.436
d=2 | Train=1.291 | Test=1.406
d=5 | Train=1.148 | Test=1.447
d=8 | Train=1.098 | Test=2.387''',
                badge="CELL 08", accent=CORAL,
            ),
            "U-CURVE LAW",
            "On N = 45 molecules, d = 8 lowers Train RMSE to 1.098 but explodes Test RMSE to 2.387; total error = Bias² + Var + σ²_noise.",
            "在 45 个小样本上扫描多项式阶数：从 d=1 到 d=8，训练集误差一路降到 1.098，但测试集在 d=2 后掉头飙升到 2.387——模型把实验噪声死记硬背了下来！同时记住 0.5 到 0.6 的实验测量噪声是任何模型都突破不了的天花板。",
            10, total,
        ),
        section_divider_slide(
            4, "PART 04", "Collinearity & Regularization",
            "Taming 17-dimensional descriptor tug-of-war with L2 (Ridge) and L1 (Lasso) budgets",
            "Anti-leakage scaling · 17D OLS tug-of-war · Ridge (XᵀX+nαI)⁻¹ · Lasso sparsity · Exercises",
            PARTS,
            "进入第四部分：把全部 17 个分子描述符一起喂给线性回归会怎样？先看高相关特征如何互相拔河，再请出 Ridge 和 Lasso 给权重套上预算罚款。",
            11, total,
        ),
        split_slide(
            "17D OLS Collinearity Tug-of-War & Anti-Leakage Scaling",
            fig_12_collinearity(),
            code_panel(
                "02a · Fit Scaler on Train Only & 17D OLS",
                '''# Anti-leakage rule: fit scaler on X_train ONLY!
scaler = StandardScaler()
X_tr_s = scaler.fit_transform(X_tr)
X_te_s = scaler.transform(X_te)

ols = LinearRegression().fit(X_tr_s, y_tr)
yh = ols.predict(X_te_s)
rmse = root_mean_squared_error(y_te, yh)
r2 = r2_score(y_te, yh)
print(f"17D OLS | RMSE={rmse:.3f} | R2={r2:.3f}")
print(f"max |w| = {np.max(np.abs(ols.coef_)):.2f}")''',
                '''17D OLS | RMSE=1.379 | R2=0.652
max |w| = 2.89 (LabuteASA=-2.89, ValenceE=+2.24)''',
                badge="CELL 10", accent=NAVY,
            ),
            "NO LEAKAGE",
            "Always .fit_transform(X_train) and .transform(X_test); unconstrained 17D OLS hits RMSE = 1.379 but suffers wild ±2.89 canceling weights.",
            "17 维多元线性回归把测试误差进一步降到 1.379，但因为分子量、重原子数和价电子数相关性高达 0.94，无约束 OLS 给出正负 2.89 相互抵消的极端权重。同时牢记：标准化器只能在训练集上 fit，绝不能偷看测试集！",
            12, total,
        ),
        split_slide(
            "Ridge (L2), Lasso (L1) & ElasticNet Regularization",
            fig_13_ridge_lasso(),
            code_panel(
                "02a · Ridge, Lasso & ElasticNet",
                '''models = [
    ("OLS",        LinearRegression()),
    ("Ridge(50)",  Ridge(alpha=50.0)),
    ("Lasso(.05)", Lasso(alpha=0.05, max_iter=6000)),
    ("ElasticNet", ElasticNet(alpha=0.05, l1_ratio=0.5,
                              max_iter=6000)),
]
for name, m in models:
    m.fit(X_tr_s, y_tr)
    yh = m.predict(X_te_s)
    r = root_mean_squared_error(y_te, yh)
    mw = np.max(np.abs(m.coef_))
    z = int(np.sum(np.isclose(m.coef_, 0.0)))
    print(f"{name:10s}| {r:.3f} | "
          f"max|w|={mw:.2f} | {z}/17")''',
                '''OLS       | 1.379 | max|w|=2.89 | 0/17
Ridge(50) | 1.388 | max|w|=1.62 | 0/17
Lasso(.05)| 1.399 | max|w|=1.60 | 9/17
ElasticNet| 1.400 | max|w|=1.43 | 8/17''',
                badge="CELL 10", accent=CORAL, font_size=11.5,
            ),
            "BUDGET PENALTY",
            "Ridge (L2) smoothly tames collinear weights via (XᵀX+nαI)⁻¹; Lasso (L1) hits diamond corners to zero out 9/17 redundant descriptors.",
            "正则化就是给权重加上超标罚款：Ridge 的圆形 L2 罚款在矩阵对角线垫上 nαI 防滑垫，把最大权重从 2.89 压到 1.62；Lasso 的菱形 L1 罚款有尖角，直接把 9 个冗余特征精确清零！这正是锂电寿命与晶体分类顶刊的核心利器。",
            13, total,
        ),
        split_slide(
            "Lab Exercises: Lasso Pruning & Small-N 170D Rescue",
            fig_14_exercises(),
            code_panel(
                "02a · Exercises 02a-1 & 02a-2",
                '''# 02a-1: Lasso feature pruning
for a in [0.05, 0.20]:
    m = Lasso(alpha=a, max_iter=6000).fit(X_tr_s, y_tr)
    r = root_mean_squared_error(y_te, m.predict(X_te_s))
    z = int(np.sum(m.coef_ == 0))
    print(f"Lasso({a:.2f}) | RMSE={r:.3f} | zero={z}/17")

# 02a-2: N=250, 170D Poly2 OLS vs Ridge(120)
for nm, est in [("OLS", LinearRegression()),
                ("Ridge", Ridge(alpha=120.0))]:
    p = make_pipeline(StandardScaler(),
        PolynomialFeatures(2, include_bias=False), est
    ).fit(X_tr[:250], y_tr[:250])
    te = root_mean_squared_error(y_te, p.predict(X_te))
    print(f"170D {nm:5s} | Te={te:.3f}")''',
                '''Lasso(0.05) | RMSE=1.399 | zero=9/17
Lasso(0.20) | RMSE=1.451 | zero=13/17
170D OLS   | Te=5.352
170D Ridge | Te=1.498''',
                badge="EXERCISES", accent=NAVY, font_size=11.5,
            ),
            "SMALL-N RESCUE",
            "When features approach sample count (170 vs. 250), unregularized OLS explodes to 5.352; Ridge(120) inside a Pipeline restores 1.498.",
            "来看课内两道分层实战：02a-1 把 Lasso 的 alpha 调大到 0.20，直接做特征断舍离只留 4 个核心；02a-2 在 250 个分子、170 维二次多项式特征上，无约束 OLS 测试误差崩到 5.352，而 Ridge(120) 稳稳救回 1.498。",
            14, total,
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 02a",
            [
                ("01 · API & BASELINE", "Measure First", ["8,438 clean single-mol split", "model.fit() / .predict() API", "Dummy 2.338 → 1D OLS 1.528"], NAVY),
                ("02 · OPTIMIZATION", "Gradient Descent", ["MSE bowl L(w,b) downhill walk", "6-line NumPy matches sklearn", "Normal Eq O(d³) & singular"], CORAL),
                ("03 · BIAS–VARIANCE", "Generalization", ["Poly d=8 memorizes noise", "Error = Bias² + Var + σ²_noise", "Respect 0.52 logS noise floor"], NAVY),
                ("04 · REGULARIZATION", "Tame Weights", ["StandardScaler on train ONLY", "Ridge L2: (XᵀX+nαI)⁻¹ anti-slip", "Lasso L1: sparse 9/17 pruning"], CORAL),
            ],
            "NEXT LECTURE · 02B",
            "02b_linear_classification.ipynb — Perceptron, Sigmoid Logistic Regression, Cross-Entropy & Softmax",
            "PRACTICE",
            "Complete Exercises 02a-1 & 02a-2 in the notebook and explore bias–variance & regularization live in 02a_regression_guide.html.",
            "总结 02a 全课要点：永远先测均值基线、牢记 sklearn 万能三行与防泄漏原则、用梯度下降走向碗底、警惕过拟合 U 型曲线并用 Ridge/Lasso 治好共线性。下一节 02b 我们将进入线性分类家族！",
            15, total,
        ),
    ]

    html_text = render_deck_html(
        "02a · Linear Regression, Gradient Descent & Regularization — AI for Materials Science",
        "Slide Overview · 02a Regression & Regularization",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
