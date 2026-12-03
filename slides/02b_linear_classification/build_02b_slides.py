#!/usr/bin/env python3
"""Build 02b · Linear Classification: Perceptron, Logistic & Softmax HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · Metrics & Trap"),
    (2, "02 · Perceptron"),
    (3, "03 · Logistic & ROC"),
    (4, "04 · Softmax & Reg C"),
]


# ── BESPOKE VECTOR FIGURES FOR 02B ───────────────────────────────────────────

def fig_04_accuracy_trap() -> str:
    b = []
    # Top Card: Class Imbalance Bar in AqSolDB
    b.append(svg_card(12, 8, 696, 178, "AqSolDB Binary Screening Target (y_bin = 1 if logS < -4.0)",
                      "N = 8,438 single-component molecules: 70.5% Soluble (0) vs. 29.5% Insoluble Failures (1)", NAVY))
    # Stacked horizontal bar
    bx, by, bw, bh = 38, 86, 644, 42
    w0 = bw * (5952 / 8438)
    w1 = bw - w0
    b.append(f'<rect x="{bx}" y="{by}" width="{w0:.1f}" height="{bh}" rx="6" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="{bx+w0/2:.1f}" y="{by+26}" text-anchor="middle" font-size="12.5" fill="{NAVY}">Class 0 · Soluble: 5,952 (70.54%)</text>')
    b.append(f'<rect x="{bx+w0+4:.1f}" y="{by}" width="{w1-4:.1f}" height="{bh}" rx="6" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="{bx+w0+2+w1/2:.1f}" y="{by+25}" text-anchor="middle" font-size="11.5" fill="{CORAL}">1 · Insoluble: 2,486 (29.5%)</text>')

    b.append(f'<text x="360" y="156" text-anchor="middle" font-size="11.5" fill="{INK}">Always pass stratify=y_bin in train_test_split() → keeps identical 70.5% / 29.5% ratio in Train (6,750) &amp; Test (1,688)</text>')

    # Bottom Card: DummyClassifier Failure Funnel
    b.append(svg_card(12, 202, 696, 254, "The 70.6% Accuracy Trap: DummyClassifier('most_frequent')",
                      "Guessing 'Soluble (0)' for every test molecule scores 70.6% Accuracy—yet catches 0 / 497 failures!", CORAL))
    boxes = [
        (34,  "Test Set (N = 1,688)", "1,191 Soluble + 497 Insoluble", NAVY),
        (262, "Lazy Dummy Rule",      "Always predict y_hat = 0",      MUTED),
        (490, "Lab Consequence",      "0 / 497 failures flagged!",     CORAL),
    ]
    for i, (x, t1, t2, col) in enumerate(boxes):
        b.append(f'<rect x="{x}" y="276" width="196" height="74" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+98}" y="305" text-anchor="middle" font-size="12.5" fill="{col}">{t1}</text>')
        b.append(f'<text x="{x+98}" y="328" text-anchor="middle" font-size="11" fill="{INK}">{t2}</text>')
        if i < 2:
            b.append(f'<line x1="{x+196}" y1="313" x2="{x+224}" y2="313" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    # Metrics strip at bottom
    metrics = [
        ("Accuracy = 0.706", "Misleadingly high!", NAVY_MID),
        ("Precision = 0.000", "Zero positive calls", CORAL),
        ("Recall = 0.000", "100% failures missed!", CORAL),
    ]
    for i, (m1, m2, col) in enumerate(metrics):
        mx = 34 + i * 228
        b.append(f'<rect x="{mx}" y="370" width="196" height="66" rx="7" fill="{CORAL_TINT if col==CORAL else WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{mx+98}" y="398" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{m1}</text>')
        b.append(f'<text x="{mx+98}" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">{m2}</text>')
    return svg_wrap("\n".join(b))


def fig_05_confusion_matrix() -> str:
    b = []
    # Left Card: 2x2 Confusion Matrix (LogReg th=0.50)
    b.append(svg_card(12, 8, 368, 446, "2×2 Confusion Matrix (LogReg @ th=0.50)",
                      "Rows = True label  |  Cols = Predicted label", NAVY))
    b.append(f'<text x="172" y="96" text-anchor="middle" font-size="11.5" fill="{NAVY}">Pred 0 (Soluble)</text>')
    b.append(f'<text x="296" y="96" text-anchor="middle" font-size="11.5" fill="{CORAL}">Pred 1 (Insol.)</text>')
    b.append(f'<text x="56" y="168" text-anchor="middle" font-size="11.5" fill="{NAVY}">True 0</text>')
    b.append(f'<text x="56" y="294" text-anchor="middle" font-size="11.5" fill="{CORAL}">True 1</text>')

    cells = [
        (114, 110, "TN = 1,119", "Correct pass",   NAVY_TINT,  NAVY),
        (238, 110, "FP = 72",    "False alarm",    CORAL_TINT, CORAL),
        (114, 236, "FN = 132",   "Missed failure", CORAL_TINT, CORAL),
        (238, 236, "TP = 365",   "Caught failure", NAVY_TINT,  NAVY),
    ]
    for cx, cy, val, sub, fill, col in cells:
        b.append(f'<rect x="{cx}" y="{cy}" width="116" height="114" rx="8" fill="{fill}" fill-opacity="0.7" stroke="{col}" stroke-width="1.4"/>')
        b.append(f'<text x="{cx+58}" y="{cy+54}" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{col}">{val}</text>')
        b.append(f'<text x="{cx+58}" y="{cy+78}" text-anchor="middle" font-size="11" fill="{INK}">{sub}</text>')

    b.append(f'<rect x="32" y="374" width="328" height="60" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="196" y="399" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">F1 = 2·P·R / (P + R) = 0.782</text>')
    b.append(f'<text x="196" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">Harmonic mean: collapses if either P or R is 0</text>')

    # Top-Right Card: Precision
    b.append(svg_card(396, 8, 312, 216, "Precision (查准率) = 0.835",
                      "Of all flagged failures, how many are real?", NAVY))
    b.append(f'<rect x="416" y="82" width="272" height="44" rx="6" fill="{NAVY_TINT}" fill-opacity="0.5" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="552" y="109" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">TP / (TP + FP) = 365 / 437 = 0.835</text>')
    b.append(f'<text x="420" y="154" font-size="12" fill="{INK}">• Guard against false alarms (FP)</text>')
    b.append(f'<text x="420" y="178" font-size="12" fill="{INK}">• Critical when candidate libraries</text>')
    b.append(f'<text x="430" y="198" font-size="12" fill="{MUTED}">are scarce &amp; discarding hurts</text>')

    # Bottom-Right Card: Recall
    b.append(svg_card(396, 238, 312, 216, "Recall (查全率) = 0.734",
                      "Of all true failures, how many did we catch?", CORAL))
    b.append(f'<rect x="416" y="312" width="272" height="44" rx="6" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="552" y="339" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">TP / (TP + FN) = 365 / 497 = 0.734</text>')
    b.append(f'<text x="420" y="384" font-size="12" fill="{INK}">• Guard against missed failures (FN)</text>')
    b.append(f'<text x="420" y="408" font-size="12" fill="{INK}">• Critical when wet-lab synthesis is</text>')
    b.append(f'<text x="430" y="428" font-size="12" fill="{MUTED}">expensive ($1k+ per failed batch)</text>')
    return svg_wrap("\n".join(b))


def fig_07_perceptron() -> str:
    b = []
    # Top-Left: Hard Step Function + Update Rule
    b.append(svg_card(12, 8, 340, 266, "1957 Perceptron: Hard Step Gate",
                      "z = w·x + b → 1 if z ≥ 0 else 0", NAVY))
    # Axes
    b.append(f'<line x1="48" y1="168" x2="322" y2="168" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="185" y1="188" x2="185" y2="82" stroke="{INK}" stroke-width="1.1"/>')
    # Step line
    b.append(f'<polyline points="62,168 185,168 185,96 308,96" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    b.append(f'<text x="185" y="186" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">z = 0</text>')
    b.append(f'<text x="298" y="88" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">ŷ = 1 (Insol.)</text>')
    b.append(f'<text x="72" y="156" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">ŷ = 0 (Sol.)</text>')
    b.append(f'<rect x="30" y="202" width="304" height="56" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="182" y="224" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">w ← w + η (y - ŷ) x</text>')
    b.append(f'<text x="182" y="244" text-anchor="middle" font-size="10.5" fill="{MUTED}">Updates ONLY on mistakes (Novikoff theorem)</text>')

    # Top-Right: 2D Non-Separable Oscillation
    b.append(svg_card(368, 8, 340, 266, "Non-Separable Chemical Space",
                      "Overlapping [MolLogP, MolWt] causes jitter", CORAL))
    b.append(f'<line x1="404" y1="224" x2="678" y2="224" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="404" y1="224" x2="404" y2="84" stroke="{INK}" stroke-width="1.1"/>')
    # Overlapping blue & coral points
    sol_pts = [(432, 188), (458, 170), (476, 198), (506, 162), (534, 174), (558, 152)]
    ins_pts = [(518, 146), (546, 168), (582, 130), (610, 116), (640, 142), (654, 108)]
    for px, py in sol_pts:
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    for px, py in ins_pts:
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{CORAL}"/>')
    # Jittering dashed boundaries
    b.append(f'<line x1="468" y1="216" x2="606" y2="96" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 3"/>')
    b.append(f'<line x1="498" y1="220" x2="576" y2="92" stroke="{NAVY_MID}" stroke-width="1.6" stroke-dasharray="3 3"/>')
    b.append(f'<text x="541" y="246" text-anchor="middle" font-size="11" fill="{CORAL}">Boundary oscillates → Recall = 0.155!</text>')

    # Bottom Card: Two Fatal Flaws
    b.append(svg_card(12, 290, 696, 166, "Two Fatal Flaws Driving Evolution to Logistic Regression", None, CORAL))
    b.append(f'<rect x="34" y="346" width="314" height="90" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="374" text-anchor="middle" font-size="12.5" fill="{CORAL}">1 · No Confidence Probabilities</text>')
    b.append(f'<text x="191" y="398" text-anchor="middle" font-size="11" fill="{INK}">z = +10 and z = +0.001 both output hard 1</text>')
    b.append(f'<text x="191" y="418" text-anchor="middle" font-size="11" fill="{MUTED}">Cannot rank borderline vs. certain hits</text>')

    b.append(f'<rect x="372" y="346" width="314" height="90" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="529" y="374" text-anchor="middle" font-size="12.5" fill="{NAVY}">2 · Non-Differentiable &amp; Oscillatory</text>')
    b.append(f'<text x="529" y="398" text-anchor="middle" font-size="11" fill="{INK}">Step function has 0 derivative almost everywhere</text>')
    b.append(f'<text x="529" y="418" text-anchor="middle" font-size="11" fill="{MUTED}">Never converges when classes overlap</text>')
    return svg_wrap("\n".join(b))


def fig_09_sigmoid_bce() -> str:
    b = []
    # Top-Left: Smooth Sigmoid Curve
    b.append(svg_card(12, 8, 340, 232, "Smooth Sigmoid: σ(z) = 1 / (1 + e⁻ᶻ)",
                      "Maps any score z ∈ (-∞, +∞) into probability (0, 1)", NAVY))
    b.append(f'<line x1="48" y1="202" x2="324" y2="202" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="186" y1="210" x2="186" y2="78" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<line x1="48" y1="86" x2="324" y2="86" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 3"/>')
    # Sigmoid path from (54, 198) through (186, 144) to (318, 90)
    b.append(f'<path d="M 54 198 C 122 197, 152 178, 186 144 C 220 110, 250 91, 318 90" fill="none" stroke="{NAVY}" stroke-width="2.5"/>')
    b.append(f'<circle cx="186" cy="144" r="4.5" fill="{CORAL}"/>')
    b.append(f'<text x="196" y="148" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">z=0 → 0.50</text>')
    b.append(f'<circle cx="256" cy="99" r="4.5" fill="{NAVY}"/>')
    b.append(f'<text x="256" y="118" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">z=+2 → 0.88</text>')
    b.append(f'<text x="186" y="224" text-anchor="middle" font-size="10.5" fill="{MUTED}">Linear score z = w·x + b</text>')

    # Top-Right: Log-Odds Interpretability
    b.append(svg_card(368, 8, 340, 232, "Log-Odds: ln(p / (1 - p)) = w·x + b",
                      "+1 SD in feature j multiplies failure odds by exp(w_j)", CORAL))
    top_w = [
        ("MolLogP",  +3.236, CORAL),
        ("BertzCT",  +2.091, CORAL),
        ("MolMR",    -1.761, NAVY),
        ("ValenceE", -1.385, NAVY),
    ]
    cx0 = 572
    b.append(f'<line x1="{cx0}" y1="78" x2="{cx0}" y2="206" stroke="{INK}" stroke-width="1.1"/>')
    for i, (nm, wv, col) in enumerate(top_w):
        y = 90 + i * 28
        bw = (abs(wv) / 3.5) * 82
        b.append(f'<text x="472" y="{y+13}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        if wv > 0:
            b.append(f'<rect x="{cx0}" y="{y+2}" width="{bw:.1f}" height="15" rx="3" fill="{col}" fill-opacity="0.82"/>')
            b.append(f'<text x="{cx0+bw+6:.1f}" y="{y+13}" font-size="10.5" font-family="Consolas, monospace" fill="{col}">+{wv:.2f}</text>')
        else:
            b.append(f'<rect x="{cx0-bw:.1f}" y="{y+2}" width="{bw:.1f}" height="15" rx="3" fill="{col}" fill-opacity="0.82"/>')
            b.append(f'<text x="{cx0-bw-6:.1f}" y="{y+13}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{wv:.2f}</text>')
    b.append(f'<text x="538" y="224" text-anchor="middle" font-size="10.5" fill="{CORAL}">+1 SD MolLogP → exp(3.24) ≈ 25× higher odds</text>')

    # Bottom Card: Cross-Entropy Loss + Nature 2016
    b.append(svg_card(12, 256, 696, 200, "Binary Cross-Entropy Loss & Nature 2016 Case Study",
                      "L = -1/n Σ [y ln(p̂) + (1-y) ln(1-p̂)] → smooth convex bowl with gradient (p̂ - y)x", NAVY))
    b.append(f'<rect x="34" y="324" width="316" height="114" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="192" y="350" text-anchor="middle" font-size="12" fill="{NAVY}">Why Cross-Entropy Beats MSE Here</text>')
    b.append(f'<text x="192" y="376" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">y=1, p̂=0.99 → -ln(0.99) = 0.01</text>')
    b.append(f'<text x="192" y="398" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">y=1, p̂=0.01 → -ln(0.01) = 4.61!</text>')
    b.append(f'<text x="192" y="422" text-anchor="middle" font-size="10.5" fill="{MUTED}">Severe penalty for confident wrong predictions</text>')

    b.append(f'<rect x="370" y="324" width="316" height="114" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="528" y="350" text-anchor="middle" font-size="12" fill="{CORAL}">Raccuglia et al., Nature 533 (2016)</text>')
    b.append(f'<text x="528" y="376" text-anchor="middle" font-size="11" fill="{INK}">Trained binary classifier on failed</text>')
    b.append(f'<text x="528" y="396" text-anchor="middle" font-size="11" fill="{INK}">synthesis lab notebooks (dark reactions)</text>')
    b.append(f'<text x="528" y="422" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">89% crystallization hit vs. 78% human</text>')
    return svg_wrap("\n".join(b))


def fig_10_threshold_roc() -> str:
    b = []
    # Left Card: Precision & Recall vs Threshold
    b.append(svg_card(12, 8, 360, 446, "Precision–Recall Trade-Off vs. Threshold",
                      "Same frozen model—slide threshold th post-hoc!", NAVY))
    ox, oy, pw, ph = 64, 96, 280, 232
    b.append(f'<line x1="{ox}" y1="{oy+ph}" x2="{ox+pw}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')
    # Grid line at 0.90 Recall target (Ex 02b-1)
    y90 = oy + (1.0 - 0.90) * ph
    b.append(f'<line x1="{ox}" y1="{y90:.1f}" x2="{ox+pw}" y2="{y90:.1f}" stroke="{CORAL}" stroke-width="1" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{ox+pw}" y="{y90-5:.1f}" text-anchor="end" font-size="10" fill="{CORAL}">Target Recall = 0.90 (Ex 02b-1)</text>')

    # Verified points at th = 0.10, 0.20, 0.30, 0.50, 0.70
    ths = [(0.10, 0.524, 0.962), (0.20, 0.646, 0.924), (0.30, 0.728, 0.865), (0.50, 0.835, 0.734), (0.70, 0.901, 0.602)]
    p_pts, r_pts = [], []
    for th, p, r in ths:
        px = ox + ((th - 0.05) / 0.70) * pw
        py_p = oy + (1.0 - p) * ph
        py_r = oy + (1.0 - r) * ph
        p_pts.append((px, py_p, th, p))
        r_pts.append((px, py_r, th, r))
    b.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in p_pts)}" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')
    b.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in r_pts)}" fill="none" stroke="{CORAL}" stroke-width="2.3"/>')
    for (px, py_p, th, pv), (_, py_r, _, rv) in zip(p_pts, r_pts):
        b.append(f'<circle cx="{px:.1f}" cy="{py_p:.1f}" r="4" fill="{NAVY}"/>')
        b.append(f'<circle cx="{px:.1f}" cy="{py_r:.1f}" r="4" fill="{CORAL}"/>')
        b.append(f'<text x="{px:.1f}" y="{oy+ph+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{th:.2f}</text>')

    # Highlight th=0.20 (Ex 02b-1 winner)
    x20 = p_pts[1][0]
    b.append(f'<line x1="{x20:.1f}" y1="{oy}" x2="{x20:.1f}" y2="{oy+ph}" stroke="{NAVY_MID}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    b.append(f'<text x="{x20+4:.1f}" y="{oy+ph-12}" font-size="10" fill="{NAVY}">th=0.20 best</text>')
    b.append(f'<text x="192" y="370" text-anchor="middle" font-size="11.5" fill="{NAVY}">Blue: Precision (0.524 → 0.901)</text>')
    b.append(f'<text x="192" y="392" text-anchor="middle" font-size="11.5" fill="{CORAL}">Coral: Recall (0.962 → 0.602)</text>')
    b.append(f'<text x="192" y="422" text-anchor="middle" font-size="11" fill="{MUTED}">Ex 02b-1: th=0.20 maxes Precision at R≥0.90</text>')

    # Right Card: ROC Curve (AUC = 0.936)
    b.append(svg_card(388, 8, 320, 446, "ROC Curve & AUC = 0.936",
                      "Threshold-free ranking quality across all thresholds", CORAL))
    rx, ry, rsz = 432, 96, 240
    b.append(f'<line x1="{rx}" y1="{ry+rsz}" x2="{rx+rsz}" y2="{ry+rsz}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry+rsz}" stroke="{INK}" stroke-width="1.2"/>')
    # Random diagonal
    b.append(f'<line x1="{rx}" y1="{ry+rsz}" x2="{rx+rsz}" y2="{ry}" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    b.append(f'<text x="{rx+116}" y="{ry+168}" font-size="10.5" fill="{MUTED}" transform="rotate(-45 {rx+116} {ry+168})">Random (AUC = 0.50)</text>')
    # ROC curve (AUC 0.936) + shaded fill
    b.append(f'<path d="M {rx} {ry+rsz} C {rx+6} {ry+44}, {rx+44} {ry+10}, {rx+rsz} {ry} L {rx+rsz} {ry+rsz} Z" fill="url(#gNavy)"/>')
    b.append(f'<path d="M {rx} {ry+rsz} C {rx+6} {ry+44}, {rx+44} {ry+10}, {rx+rsz} {ry}" fill="none" stroke="{NAVY}" stroke-width="2.6"/>')
    b.append(f'<text x="{rx+90}" y="{ry+66}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">AUC = 0.936</text>')
    b.append(f'<text x="{rx+rsz/2}" y="{ry+rsz+20}" text-anchor="middle" font-size="11" fill="{MUTED}">False Positive Rate (FPR)</text>')
    b.append(f'<text x="548" y="394" text-anchor="middle" font-size="11.5" fill="{INK}">93.6% chance a random insoluble</text>')
    b.append(f'<text x="548" y="414" text-anchor="middle" font-size="11.5" fill="{INK}">molecule outranks a soluble one</text>')
    return svg_wrap("\n".join(b))


def fig_12_softmax_mols() -> str:
    b = []
    # Top Card: Hand-Calculation Pipeline + Ward npj 2016
    b.append(svg_card(12, 8, 696, 170, "Softmax Normalization: exp(z_k) / Σ exp(z_m) → 100% Distribution",
                      "Turns K raw class logits into probabilities (used in Module 07 MLPs & Module 08 LLMs!)", NAVY))
    b.append(f'<rect x="30" y="74" width="188" height="58" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="124" y="98" text-anchor="middle" font-size="11.5" fill="{MUTED}">3 Raw Scores z</text>')
    b.append(f'<text x="124" y="118" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">[-2.1, +0.4, +2.5]</text>')

    b.append(f'<line x1="218" y1="103" x2="256" y2="103" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    b.append(f'<rect x="262" y="74" width="186" height="58" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="355" y="98" text-anchor="middle" font-size="11.5" fill="{NAVY}">Exponentiate exp(z)</text>')
    b.append(f'<text x="355" y="118" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">[0.12, 1.49, 12.18]</text>')

    b.append(f'<line x1="448" y1="103" x2="486" y2="103" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    b.append(f'<rect x="492" y="74" width="196" height="58" rx="7" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="590" y="98" text-anchor="middle" font-size="11.5" fill="{CORAL}">÷ Sum (13.79) → Argmax 2</text>')
    b.append(f'<text x="590" y="118" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">[0.9%, 10.8%, 88.3%]</text>')

    b.append(f'<text x="360" y="160" text-anchor="middle" font-size="11" fill="{MUTED}">Ward et al., npj Comput. Mater. (2016): Multiclass screening of Metal / Semiconductor / Insulator &amp; metallic glass</text>')

    # Bottom Card: 3 Real AqSolDB Test Molecules with RDKit structures
    b.append(svg_card(12, 192, 696, 264, "Real AqSolDB Test Predictions: Softmax [Soluble, Moderate, Insoluble]", None, CORAL))
    mols = [
        ("Test[0] · Soluble (0)", "4-methoxyphenylurea", "COc1ccc(NC(N)=O)cc1", "logS = -1.59", "[62.1%, 36.6%, 1.4%]", NAVY),
        ("Test[1] · Moderate (1)", "isocarboxazid", "CC1=CC(=NO1)C(=O)NNCC2=CC=CC=C2", "logS = -2.46", "[32.1%, 61.3%, 6.6%]", NAVY_MID),
        ("Test[2] · Insoluble (2)", "Perthane", "CCC1=CC=C(C(C2=CC=C(CC)C=C2)C(Cl)Cl)C=C1", "logS = -7.04", "[0.1%, 11.3%, 88.6%]", CORAL),
    ]
    for i, (cls_lbl, name, smi, ls, probs, col) in enumerate(mols):
        x = 28 + i * 226
        b.append(f'<rect x="{x}" y="246" width="212" height="194" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+106}" y="268" text-anchor="middle" font-size="11.5" fill="{col}">{cls_lbl}</text>')
        b.append(rdkit_svg_group(smi, x + 16, 274, 180, 96, bond_len=16, stroke_color=col))
        b.append(f'<text x="{x+106}" y="388" text-anchor="middle" font-size="11" fill="{INK}">{name}</text>')
        b.append(f'<text x="{x+106}" y="406" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{ls}</text>')
        b.append(f'<text x="{x+106}" y="426" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{probs}</text>')
    return svg_wrap("\n".join(b))


def fig_13_3x3_regc() -> str:
    b = []
    # Left Card: 3x3 Confusion Matrix
    b.append(svg_card(12, 8, 360, 446, "3×3 Confusion Matrix (Acc=0.722 | Macro-F1=0.725)",
                      "Errors stay near adjacent Moderate (1) boundary!", NAVY))
    cols_lbl = ["Pred 0", "Pred 1", "Pred 2"]
    rows_lbl = ["True 0", "True 1", "True 2"]
    cm = [[479, 121, 11], [142, 367, 71], [16, 108, 373]]
    x0, y0, sz = 92, 114, 82
    for j, cl in enumerate(cols_lbl):
        b.append(f'<text x="{x0 + j*sz + sz/2:.0f}" y="{y0-12}" text-anchor="middle" font-size="11.5" fill="{INK}">{cl}</text>')
    for i, rl in enumerate(rows_lbl):
        b.append(f'<text x="{x0-10}" y="{y0 + i*sz + sz/2 + 4:.0f}" text-anchor="end" font-size="11.5" fill="{INK}">{rl}</text>')
        for j in range(3):
            v = cm[i][j]
            cx, cy = x0 + j * sz, y0 + i * sz
            if i == j:
                fill, stroke, tcol = NAVY_TINT, NAVY, NAVY
            elif abs(i - j) == 2:
                fill, stroke, tcol = CORAL_TINT, CORAL, CORAL
            else:
                fill, stroke, tcol = WHITE, BORDER, MUTED
            b.append(f'<rect x="{cx+3}" y="{cy+3}" width="{sz-6}" height="{sz-6}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
            b.append(f'<text x="{cx+sz/2:.0f}" y="{cy+sz/2+5:.0f}" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{tcol}">{v}</text>')

    b.append(f'<text x="192" y="392" text-anchor="middle" font-size="11.5" fill="{CORAL}">Extreme flips (0 ↔ 2): only 11 + 16 = 27 / 1,688!</text>')
    b.append(f'<text x="192" y="418" text-anchor="middle" font-size="11" fill="{MUTED}">Macro-F1 averages class F1 equally across all 3 tiers</text>')

    # Right Card: Exercise 02b-2 Regularization C Sweep
    b.append(svg_card(388, 8, 320, 446, "Ex 02b-2: L2 Regularization Knob C",
                      "Smaller C = stronger L2 penalty (C ∝ 1/α)", CORAL))
    ox, oy, pw, ph = 434, 98, 250, 210
    b.append(f'<line x1="{ox}" y1="{oy+ph}" x2="{ox+pw}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')

    # Verified C sweep: C=0.001..10.0
    cs = [("1e-3", 0.681, 0.445), ("0.01", 0.710, 1.218), ("0.1", 0.730, 2.256), ("1.0", 0.725, 2.693), ("10", 0.721, 4.366)]
    f_pts = []
    for i, (clbl, mf1, maxw) in enumerate(cs):
        px = ox + 22 + i * 52
        py = oy + ph - ((mf1 - 0.66) / 0.09) * ph
        f_pts.append((px, py, clbl, mf1, maxw))
    b.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _, _ in f_pts)}" fill="none" stroke="{NAVY}" stroke-width="2.4"/>')
    for i, (px, py, clbl, mf1, maxw) in enumerate(f_pts):
        col = CORAL if i == 2 else NAVY
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{5.5 if i==2 else 4}" fill="{col}"/>')
        b.append(f'<text x="{px:.1f}" y="{py-10:.1f}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{col}">{mf1:.3f}</text>')
        b.append(f'<text x="{px:.1f}" y="{oy+ph+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{clbl}</text>')

    b.append(f'<text x="548" y="354" text-anchor="middle" font-size="11.5" fill="{CORAL}">Peak Macro-F1 = 0.730 at C = 0.1</text>')
    b.append(f'<text x="548" y="382" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">max|w| grows: 0.45 → 2.26 → 4.37</text>')
    b.append(f'<text x="548" y="408" text-anchor="middle" font-size="11" fill="{MUTED}">Too small C underfits; huge C relaxes L2</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 02B",
            "Linear Classification: Perceptron, Logistic & Softmax",
            "Accuracy Trap · Threshold Tuning · Multiclass Probabilities (AqSolDB, N = 8,438)",
            "Companion Notebook: 02b_linear_classification.ipynb",
            "欢迎来到第二章第二节 02b：线性分类家族！这一讲我们把预测目标从连续数值变成高通量筛选里的是非题与单选题，沿着“痛点驱动算法进化”的故事线，看懂感知机、逻辑回归与 Softmax。",
            total,
        ),
        roadmap_slide(
            "Lecture 02b Roadmap: Evolution of Linear Classifiers",
            [
                ("PART 01", "Metrics & Trap", ["70.6% Accuracy trap", "stratify=y_bin splitting", "Precision, Recall & F1"], NAVY),
                ("PART 02", "Perceptron", ["1957 single-neuron gate", "Error-driven updates", "Non-separable oscillation"], CORAL),
                ("PART 03", "Logistic & ROC", ["Sigmoid probabilities", "Cross-Entropy & Log-Odds", "Thresholds & AUC 0.936"], NAVY),
                ("PART 04", "Softmax & Reg C", ["3-tier solubility classes", "3×3 Matrix & Macro-F1", "L2 regularization knob C"], CORAL),
            ],
            "CORE GOAL",
            "Trace how each linear classifier cures the previous model's flaw on 8,438 clean AqSolDB molecules.",
            "本节路线图分四步：先踩一次 70.6% 准确率陷阱并读懂混淆矩阵；再看 1957 年感知机如何震荡；接着用 Sigmoid 逻辑回归输出概率并拧动阈值旋钮；最后推广到 Softmax 三档分类和正则化 C。",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01", "Classification Metrics & The Accuracy Trap",
            "Why 70.6% accuracy can still catch zero insoluble failures",
            "stratify=y_bin · DummyClassifier · Confusion Matrix · Precision / Recall / F1",
            PARTS,
            "进入第一部分：做材料分类绝对不能只盯着准确率看！我们先用一个懒汉基线踩一次“70.6% 准确率陷阱”，建立正确的评估标尺。",
            3, total,
        ),
        split_slide(
            "The 70.6% Accuracy Trap & Stratified Splitting",
            fig_04_accuracy_trap(),
            code_panel(
                "02b · Binary Split & Dummy Trap",
                '''y_bin = (y_reg < -4.0).astype(int)  # 29.5% insoluble
Xb_tr, Xb_te, yb_tr, yb_te = train_test_split(
    X, y_bin, test_size=0.2,
    stratify=y_bin, random_state=42
)
sc = StandardScaler()
Xb_tr_s = sc.fit_transform(Xb_tr)
Xb_te_s = sc.transform(Xb_te)

dummy = DummyClassifier(strategy="most_frequent")
dummy.fit(Xb_tr_s, yb_tr)
yp_d = dummy.predict(Xb_te_s)
print(f"Acc={accuracy_score(yb_te, yp_d):.3f} | "
      f"R={recall_score(yb_te, yp_d):.3f}")''',
                '''Acc=0.706 | R=0.000 (0 / 497 failures caught!)''',
                badge="CELL 04", accent=CORAL,
            ),
            "IMBALANCE TRAP",
            "Never evaluate imbalanced materials screening by Accuracy alone; always pass stratify=y_bin when splitting classes.",
            "8,438 个纯净分子里 70.5% 可溶、29.5% 难溶。懒汉基线闭眼全猜可溶，准确率竟有 70.6%，但难溶废品检出率为零！划分数据集时也务必加上 stratify=y_bin 保持正负比例一致。",
            4, total,
        ),
        split_slide(
            "2×2 Confusion Matrix: Precision, Recall & F1",
            fig_05_confusion_matrix(),
            code_panel(
                "02b · Confusion Matrix & Metrics",
                '''from sklearn.metrics import (
    confusion_matrix, precision_score,
    recall_score, f1_score
)
cm = confusion_matrix(yb_te, yp_lr_50)
p  = precision_score(yb_te, yp_lr_50)
r  = recall_score(yb_te, yp_lr_50)
f1 = f1_score(yb_te, yp_lr_50)
print("CM:\\n", cm)
print(f"P={p:.3f} | R={r:.3f} | F1={f1:.3f}")''',
                '''CM:
 [[1119   72]
  [ 132  365]]
P=0.835 | R=0.734 | F1=0.782''',
                badge="METRICS", accent=NAVY,
            ),
            "LAB TRADE-OFF",
            "Optimize Recall for cheap pre-screening (catch every failure); optimize Precision when candidate synthesis or library loss is costly.",
            "把预测拆进 2×2 混淆矩阵的四个格子：Precision 查准率问的是“你报警说是废品的里面有几成是真的”；Recall 查全率问的是“所有真废品你抓住了几成”；F1 是两者的调和平均。",
            5, total,
        ),
        section_divider_slide(
            2, "PART 02", "Algorithm 1: The 1957 Perceptron",
            "The single-neuron ancestor that updates weights only on mistakes",
            "z = w·x + b · Step rule · w += η(y − ŷ)x · Non-separable oscillation",
            PARTS,
            "进入第二部分：认识 1957 年诞生的感知机——今天深度学习神经网络里每一个人工神经元的原型，看看它在真实化学数据上的两大硬伤。",
            6, total,
        ),
        split_slide(
            "Perceptron: Step Threshold, Updates & Oscillation",
            fig_07_perceptron(),
            code_panel(
                "02b · 6-Line 2D Perceptron",
                '''idx = [feature_cols.index("MolLogP"),
       feature_cols.index("MolWt")]
w, b, lr = np.zeros(2), 0.0, 0.05

for _ in range(5):
    for xi, yi in zip(Xb_tr_s[:, idx], yb_tr):
        err = yi - (1 if (np.dot(w, xi) + b) >= 0 else 0)
        if err != 0:
            w += lr * err * xi
            b += lr * err

yp = ((Xb_te_s[:, idx] @ w + b) >= 0).astype(int)
print(f"Acc={accuracy_score(yb_te, yp):.3f} | "
      f"Recall={recall_score(yb_te, yp):.3f}")''',
                '''Acc=0.751 | Recall=0.155 (oscillates on overlap!)''',
                badge="CELL 06", accent=CORAL,
            ),
            "LIMITATION",
            "Hard 0/1 step boundaries give no confidence probabilities and fail to converge when real chemical classes overlap.",
            "感知机只做三步：算线性得分、大于等于 0 判 1、猜错才拉一把权重。但在真实分子空间里可溶与难溶交错在一起（线性不可分），硬阶跃边界会来回震荡，Recall 跌到只有 0.155！",
            7, total,
        ),
        section_divider_slide(
            3, "PART 03", "Algorithm 2: Logistic Regression & Sigmoid",
            "Replacing the hard 0/1 step with a smooth probability switch",
            "σ(z) = 1/(1+e⁻ᶻ) · Log-Odds · Binary Cross-Entropy · ROC-AUC = 0.936",
            PARTS,
            "进入第三部分：逻辑回归只做了一个天才改动——把生硬的阶跃换成光滑 Sigmoid 曲线，一下子治好了感知机的两个致命痛点。",
            8, total,
        ),
        split_slide(
            "Sigmoid, Log-Odds & Binary Cross-Entropy Loss",
            fig_09_sigmoid_bce(),
            code_panel(
                "02b · 17D Logistic Regression",
                '''logreg = LogisticRegression(max_iter=1000)
logreg.fit(Xb_tr_s, yb_tr)

y_prob_lr = logreg.predict_proba(Xb_te_s)[:, 1]
auc = roc_auc_score(yb_te, y_prob_lr)
print(f"ROC-AUC = {auc:.3f}")

top_j = np.argmax(np.abs(logreg.coef_[0]))
print(f"Top coef: {feature_cols[top_j]} = "
      f"{logreg.coef_[0][top_j]:+.3f}")''',
                '''ROC-AUC = 0.936
Top coef: MolLogP = +3.236''',
                badge="CELL 06", accent=NAVY,
            ),
            "CONVEX & PROBABILISTIC",
            "Cross-entropy yields a smooth convex bowl with gradient (p̂ − y)x and calibrated 0–100% probabilities.",
            "Sigmoid 把任意得分压缩成 0 到 100% 的概率；对数几率说明 MolLogP 每增 1 个标准差，难溶赔率暴涨 25 倍！交叉熵损失则形成光滑凸碗并重罚自信错判，在 Nature 2016 失败实验本论文里大放异彩。",
            9, total,
        ),
        split_slide(
            "Tuning the Decision Threshold & ROC-AUC Trade-Off",
            fig_10_threshold_roc(),
            code_panel(
                "02b · Threshold Scan & Ex 02b-1",
                '''for th in [0.20, 0.30, 0.50, 0.70]:
    yp = (y_prob_lr >= th).astype(int)
    p = precision_score(yb_te, yp)
    r = recall_score(yb_te, yp)
    f1 = f1_score(yb_te, yp)
    print(f"th={th:.2f} | P={p:.3f} | "
          f"R={r:.3f} | F1={f1:.3f}")''',
                '''th=0.20 | P=0.646 | R=0.924 | F1=0.760 (Ex 02b-1!)
th=0.30 | P=0.728 | R=0.865 | F1=0.790
th=0.50 | P=0.835 | R=0.734 | F1=0.782
th=0.70 | P=0.901 | R=0.602 | F1=0.721''',
                badge="CELL 06 & EX", accent=CORAL,
            ),
            "NO RETRAINING NEEDED",
            "Moving the probability threshold trades Precision for Recall post-hoc in milliseconds; AUC = 0.936 measures ranking quality.",
            "有了精确概率，不用重训模型一秒钟，直接拧动报警阈值旋钮：降到 0.30 让 Recall 飙到 86.5%，升到 0.70 让 Precision 达到 90.1%。在练习 02b-1 里，满足 Recall>=0.90 的最佳阈值正是 0.20！",
            10, total,
        ),
        section_divider_slide(
            4, "PART 04", "Algorithm 3: Softmax Multiclass & Reg C",
            "Extending yes/no classification to K-class probability distributions",
            "exp(z_k)/Σexp(z_m) · 3×3 Confusion Matrix · Macro-F1 · L2 knob C",
            PARTS,
            "进入第四部分：怎么把“是不是难溶”的是非题升级成“易溶 / 中等 / 难溶”的三档单选题？请出多分类大杀器 Softmax 回归。",
            11, total,
        ),
        split_slide(
            "Softmax 3-Class Probabilities & Real AqSolDB Molecules",
            fig_12_softmax_mols(),
            code_panel(
                "02b · Softmax 3-Tier Solubility",
                '''y_m = np.where(y_reg > -2.0, 0,
      np.where(y_reg >= -4.0, 1, 2))
Xm_tr, Xm_te, ym_tr, ym_te = train_test_split(
    X, y_m, test_size=0.2, stratify=y_m, random_state=42
)
sc_m = StandardScaler()
Xm_tr_s = sc_m.fit_transform(Xm_tr)
Xm_te_s = sc_m.transform(Xm_te)

softmax = LogisticRegression(max_iter=1000)
softmax.fit(Xm_tr_s, ym_tr)
print(np.round(softmax.predict_proba(Xm_te_s[:3]), 3))''',
                '''[[0.621 0.366 0.014]
 [0.321 0.613 0.066]
 [0.001 0.113 0.886]]''',
                badge="CELL 08", accent=NAVY,
            ),
            "SOFTMAX NORMALIZATION",
            "Exponentiating class logits and dividing by their sum yields a 100% probability vector—the exact final layer of neural nets & LLMs.",
            "Softmax 给三个类别各算一个原始打分，全部取指数再除以总和，保证加起来刚好 100%。看左下角三个真实测试分子的预测概率，从易溶脲类到中等药物再到高度疏水 Perthane，预测非常精准！",
            12, total,
        ),
        split_slide(
            "3×3 Confusion Matrix, Macro-F1 & Regularization C",
            fig_13_3x3_regc(),
            code_panel(
                "02b · 3×3 Matrix & Ex 02b-2 C Sweep",
                '''ym_pred = softmax.predict(Xm_te_s)
mf = f1_score(ym_te, ym_pred, average="macro")
print(f"Acc={accuracy_score(ym_te, ym_pred):.3f} | "
      f"Macro-F1={mf:.3f}")

# Exercise 02b-2: L2 regularization sweep C
for C in [0.001, 0.01, 0.1, 1.0, 10.0]:
    m = LogisticRegression(C=C, max_iter=1000)
    m.fit(Xm_tr_s, ym_tr)
    mf1 = f1_score(ym_te, m.predict(Xm_te_s), average="macro")
    mw = np.max(np.abs(m.coef_))
    print(f"C={C:5.3f} | Macro-F1={mf1:.3f} | max|w|={mw:.3f}")''',
                '''Acc=0.722 | Macro-F1=0.725
C=0.001 | Macro-F1=0.681 | max|w|=0.445
C=0.010 | Macro-F1=0.710 | max|w|=1.218
C=0.100 | Macro-F1=0.730 | max|w|=2.256
C=1.000 | Macro-F1=0.725 | max|w|=2.693
C=10.00 | Macro-F1=0.721 | max|w|=4.366''',
                badge="CELL 08 & EX", accent=CORAL, font_size=11.5,
            ),
            "DIAGNOSIS & REGULARIZATION",
            "Macro-F1 weights every class equally; smaller C tightens L2 regularization (C ∝ 1/α), peaking at C = 0.1 (0.730).",
            "看 3×3 混淆矩阵：易溶和难溶之间的极端错判只有 27 例，错误几乎都在相邻边界！练习 02b-2 里调节正则化旋钮 C（等价于 1/alpha），C=0.1 时既压住了权重又把 Macro-F1 推到最高 0.730。",
            13, total,
        ),
        summary_slide(
            "Summary: Linear Classification Family",
            [
                ("01 · METRICS", "Evaluate Right", ["Beat 70.6% Dummy Acc trap", "Use stratify=y_bin on split", "Precision vs. Recall & F1"], NAVY),
                ("02 · PERCEPTRON", "1957 Ancestor", ["Hard 0/1 step threshold", "Updates only on mistakes", "Oscillates on overlap (R=0.155)"], CORAL),
                ("03 · LOGISTIC", "Smooth Switch", ["Sigmoid probability & Log-Odds", "Convex Cross-Entropy bowl", "Tune threshold (AUC 0.936)"], NAVY),
                ("04 · SOFTMAX", "Multiclass & C", ["K-class exp normalization", "3×3 Matrix & Macro-F1=0.725", "Smaller C = tighter L2"], CORAL),
            ],
            "NEXT LECTURE · 02C",
            "02c_knn_and_svm.ipynb — Breaking the Linear Ceiling with kNN & RBF-Kernel SVM/SVR",
            "LIMITATION",
            "Linear classifiers still draw flat hyperplanes—next in 02c we bend decision boundaries using distances & kernels!",
            "总结线性分类三兄弟：感知机奠基但会震荡、逻辑回归用 Sigmoid 给出概率和阈值自由度、Softmax 解决多分类。但它们共同的局限是边界依然是平直超平面——下一节 02c 我们正式迈入非线性世界！",
            14, total,
        ),
    ]

    html_text = render_deck_html(
        "02b · Linear Classification: Perceptron, Logistic & Softmax — AI for Materials Science",
        "Slide Overview · 02b Linear Classification",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
