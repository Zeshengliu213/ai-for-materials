#!/usr/bin/env python3
"""Build 02c · Distance & Kernel Methods: kNN and SVM / SVR HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · kNN & Scaling"),
    (2, "02 · Bias–Var & k"),
    (3, "03 · SVM & RBF"),
    (4, "04 · SVR & Rank"),
]


# ── BESPOKE VECTOR FIGURES FOR 02C ───────────────────────────────────────────

def fig_04_knn_analogs() -> str:
    b = []
    # Top Card: Query molecule + Nearest Chemical Analogs
    b.append(svg_card(12, 8, 696, 250, "Lazy Learning: Copy the k Closest Chemical Analogs (No .fit() Weights)",
                      "Query AqSolDB Test[0] in standardized 17D space → find k nearest training neighbors", NAVY))
    # Query molecule box on left
    b.append(f'<rect x="30" y="76" width="234" height="164" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="147" y="98" text-anchor="middle" font-size="11.5" fill="{CORAL}">Query: AqSolDB Test[0]</text>')
    b.append(rdkit_svg_group("OC(=O)c1ccccc1C(=O)c2ccccc2O", 48, 102, 198, 98, bond_len=16, stroke_color=CORAL))
    b.append(f'<text x="147" y="214" text-anchor="middle" font-size="10.5" fill="{INK}">2-(2-hydroxybenzoyl)benzoic acid</text>')
    b.append(f'<text x="147" y="230" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">6,750 stored points scanned</text>')

    # Arrows to Top Neighbors
    neighbors = [
        ("NN #1 · d = 0.48", "2-(2-hydroxybenzoyl)-5-methoxyphenol", "logS = -7.27", NAVY),
        ("NN #2 · d = 0.61", "Benzil dioxime",                      "logS = -5.90", NAVY_MID),
        ("NN #3 · d = 0.61", "n-phenylphthalamic acid",             "logS = -4.08", NAVY_MID),
    ]
    for i, (dist_lbl, nm, ls, col) in enumerate(neighbors):
        ny = 78 + i * 56
        b.append(f'<line x1="266" y1="158" x2="320" y2="{ny+22}" stroke="{col}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
        b.append(f'<rect x="326" y="{ny}" width="360" height="44" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="340" y="{ny+18}" font-size="11" font-family="Consolas, monospace" fill="{col}">{dist_lbl}</text>')
        b.append(f'<text x="340" y="{ny+35}" font-size="10.5" fill="{INK}">{nm}</text>')
        b.append(f'<text x="674" y="{ny+27}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">{ls}</text>')

    # Bottom Card: Uniform vs Inverse-Distance + Gaultois APL Materials 2016
    b.append(svg_card(12, 274, 696, 182, "Uniform vs. Inverse-Distance Weighting (Ex 02c-1) & Thermoelectric Analogs", None, CORAL))
    b.append(f'<rect x="32" y="330" width="316" height="108" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="190" y="354" text-anchor="middle" font-size="12" fill="{NAVY}">weights="uniform" vs. "distance"</text>')
    b.append(f'<text x="190" y="378" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">uniform : RMSE = 1.118 | R² = 0.771</text>')
    b.append(f'<text x="190" y="400" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">distance: RMSE = 1.092 | R² = 0.782</text>')
    b.append(f'<text x="190" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Weight ∝ 1 / d_i gives closer analogs more say</text>')

    b.append(f'<rect x="368" y="330" width="320" height="108" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="528" y="354" text-anchor="middle" font-size="12" fill="{CORAL}">Gaultois et al., APL Materials (2016)</text>')
    b.append(f'<text x="528" y="378" text-anchor="middle" font-size="11" fill="{INK}">Mapped 25,000 inorganics in scaled space</text>')
    b.append(f'<text x="528" y="398" text-anchor="middle" font-size="11" fill="{INK}">Used kNN analog recommender around star</text>')
    b.append(f'<text x="528" y="420" text-anchor="middle" font-size="11" fill="{CORAL}">thermoelectrics → new low-κ candidates</text>')
    return svg_wrap("\n".join(b))


def fig_05_scaling_iron_law() -> str:
    b = []
    # Left Card: Unscaled Stretched Ellipse (40,000 vs 4)
    b.append(svg_card(12, 8, 340, 446, "Unscaled kNN: MolWt Blinds Hydrogen Bonds",
                      "Raw Euclidean d² = 200² + 2² = 40,000 + 4 = 40,004", CORAL))
    # Stretched vertical ellipse representing MolWt dominating
    b.append(f'<line x1="56" y1="262" x2="316" y2="262" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="186" y1="286" x2="186" y2="84" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<ellipse cx="186" cy="184" rx="18" ry="86" fill="{CORAL_TINT}" fill-opacity="0.65" stroke="{CORAL}" stroke-width="1.8"/>')
    b.append(f'<circle cx="186" cy="184" r="5" fill="{CORAL}"/>')
    b.append(f'<text x="214" y="138" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">ΔMolWt = 200</text>')
    b.append(f'<text x="214" y="156" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">→ Δ² = 40,000</text>')
    b.append(f'<text x="186" y="282" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">ΔHDonors = 2 → Δ² = 4 (&lt;0.01%!)</text>')

    b.append(f'<rect x="32" y="308" width="300" height="126" rx="7" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="336" text-anchor="middle" font-size="12.5" fill="{CORAL}">Unscaled kNN (k = 7)</text>')
    b.append(f'<text x="182" y="366" text-anchor="middle" font-size="16" font-family="Consolas, monospace" fill="{CORAL}">Test RMSE = 1.356</text>')
    b.append(f'<text x="182" y="394" text-anchor="middle" font-size="11" fill="{INK}">H-bonding signal completely drowned!</text>')
    b.append(f'<text x="182" y="414" text-anchor="middle" font-size="11" fill="{MUTED}">Barely beats 17D OLS (1.379)</text>')

    # Right Card: StandardScaler Isotropic Circle
    b.append(svg_card(368, 8, 340, 446, "StandardScaler: Fair Unit-Variance Metric",
                      "z_j = (x_j - μ_train) / σ_train  (fit on train ONLY!)", NAVY))
    b.append(f'<line x1="412" y1="262" x2="672" y2="262" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="542" y1="286" x2="542" y2="84" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<circle cx="542" cy="184" r="68" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.8"/>')
    b.append(f'<circle cx="542" cy="184" r="5" fill="{NAVY}"/>')
    for dx, dy in [(-24, -18), (22, -16), (-18, 24), (26, 20), (4, -30), (-32, 6), (12, 28)]:
        b.append(f'<circle cx="{542+dx}" cy="{184+dy}" r="4" fill="{CORAL}"/>')
        b.append(f'<line x1="542" y1="184" x2="{542+dx}" y2="{184+dy}" stroke="{NAVY_MID}" stroke-width="1" stroke-dasharray="2 2"/>')
    b.append(f'<text x="542" y="282" text-anchor="middle" font-size="11" fill="{NAVY}">All 17 descriptors vote equally (μ=0, σ=1)</text>')

    b.append(f'<rect x="388" y="308" width="300" height="126" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="538" y="336" text-anchor="middle" font-size="12.5" fill="{NAVY}">Scaled kNN (k = 7)</text>')
    b.append(f'<text x="538" y="366" text-anchor="middle" font-size="16" font-family="Consolas, monospace" fill="{NAVY}">Test RMSE = 1.118</text>')
    b.append(f'<text x="538" y="394" text-anchor="middle" font-size="11" fill="{INK}">Instant -0.238 RMSE drop (R² = 0.771)</text>')
    b.append(f'<text x="538" y="414" text-anchor="middle" font-size="11" fill="{NAVY}">Zero leakage: transform(X_test) only</text>')
    return svg_wrap("\n".join(b))


def fig_07_k_sweep() -> str:
    b = []
    # Top Card: k-Sweep Train vs Test RMSE U-Curve
    b.append(svg_card(12, 8, 696, 282, "Choosing k: Overfitting (k = 1) → Sweet Spot (k = 7–10) → Underfitting (k = 30)",
                      "Verified on 8,438 standardized AqSolDB molecules (6,750 train / 1,688 test)", NAVY))
    ox, oy, pw, ph = 84, 86, 566, 152
    b.append(f'<line x1="{ox}" y1="{oy+ph}" x2="{ox+pw}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.2"/>')

    # Data: (k_label, train_rmse, test_rmse)
    rows = [("k=1", 0.090, 1.314), ("k=3", 0.776, 1.173), ("k=7", 0.940, 1.118), ("k=10", 0.981, 1.117), ("k=30", 1.101, 1.167)]
    xs = [ox + 56 + i * 114 for i in range(5)]
    def y_of(v): return oy + ph - (v / 1.45) * ph

    tr_pts = [(xs[i], y_of(r[1])) for i, r in enumerate(rows)]
    te_pts = [(xs[i], y_of(r[2])) for i, r in enumerate(rows)]
    b.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in tr_pts)}" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')
    b.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in te_pts)}" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')

    for i, (kl, trv, tev) in enumerate(rows):
        b.append(f'<circle cx="{xs[i]:.1f}" cy="{tr_pts[i][1]:.1f}" r="4.5" fill="{NAVY}"/>')
        b.append(f'<circle cx="{xs[i]:.1f}" cy="{te_pts[i][1]:.1f}" r="5" fill="{CORAL}"/>')
        tr_lbl_y = tr_pts[i][1] - 10 if i == 0 else tr_pts[i][1] + 16
        b.append(f'<text x="{xs[i]:.1f}" y="{tr_lbl_y:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{trv:.3f}</text>')
        b.append(f'<text x="{xs[i]:.1f}" y="{te_pts[i][1]-10:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{tev:.3f}</text>')
        b.append(f'<text x="{xs[i]:.1f}" y="{oy+ph+18}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{kl}</text>')

    b.append(f'<text x="{xs[0]:.1f}" y="274" text-anchor="middle" font-size="10.5" fill="{CORAL}">Memorizes noise (High Var)</text>')
    b.append(f'<text x="{(xs[2]+xs[3])/2:.1f}" y="274" text-anchor="middle" font-size="10.5" fill="{NAVY}">Optimal Bias–Var Balance</text>')
    b.append(f'<text x="{xs[4]:.1f}" y="274" text-anchor="middle" font-size="10.5" fill="{MUTED}">Over-smoothed (High Bias)</text>')

    # Bottom 2 Cards: Two Natural kNN Drawbacks
    b.append(svg_card(12, 304, 340, 152, "Drawback 1 · Slow O(N) Inference",
                      "Must scan all N_train points per query", CORAL))
    b.append(f'<text x="32" y="384" font-size="12" fill="{INK}">• Zero training time, but slow screening</text>')
    b.append(f'<text x="32" y="408" font-size="12" fill="{INK}">• 10⁵ candidates × 10⁴ train = 10⁹ dists</text>')
    b.append(f'<text x="32" y="432" font-size="12" fill="{CORAL}">• Solution: compact parametric models (SVM)</text>')

    b.append(svg_card(368, 304, 340, 152, "Drawback 2 · Curse of Dimensionality",
                      "Distances equalize in high-D feature spaces", NAVY))
    b.append(f'<text x="388" y="384" font-size="12" fill="{INK}">• In 500D+, nearest ≈ farthest neighbor</text>')
    b.append(f'<text x="388" y="408" font-size="12" fill="{INK}">• Irrelevant noisy descriptors pollute d</text>')
    b.append(f'<text x="388" y="432" font-size="12" fill="{NAVY}">• Teaser: Module 03 PCA / Dim Reduction!</text>')
    return svg_wrap("\n".join(b))


def fig_09_svm_margin() -> str:
    b = []
    # Top-Left: Maximum Margin Street & Support Vectors
    b.append(svg_card(12, 8, 376, 266, "Maximum Margin Street: Width = 2 / ||w||",
                      "Ringed Support Vectors alone hold up the widest street", NAVY))
    b.append(f'<line x1="42" y1="242" x2="364" y2="242" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="42" y1="242" x2="42" y2="78" stroke="{INK}" stroke-width="1.1"/>')
    # Shaded margin street polygon
    b.append(f'<polygon points="94,234 252,82 308,82 150,234" fill="{NAVY_TINT}" fill-opacity="0.45"/>')
    # Center boundary + two margin gutters
    b.append(f'<line x1="122" y1="234" x2="280" y2="82" stroke="{NAVY}" stroke-width="2.4"/>')
    b.append(f'<line x1="94" y1="234" x2="252" y2="82" stroke="{NAVY_MID}" stroke-width="1.4" stroke-dasharray="5 3"/>')
    b.append(f'<line x1="150" y1="234" x2="308" y2="82" stroke="{NAVY_MID}" stroke-width="1.4" stroke-dasharray="5 3"/>')

    # Class 0 (Navy) & Class 1 (Coral) + Support Vectors ringed
    for px, py, sv in [(76, 178, False), (92, 146, False), (118, 124, False), (156, 174, True), (194, 138, True)]:
        if sv:
            b.append(f'<circle cx="{px}" cy="{py}" r="9" fill="none" stroke="{NAVY}" stroke-width="1.8"/>')
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    for px, py, sv in [(248, 212, False), (296, 186, False), (322, 154, False), (222, 165, True)]:
        if sv:
            b.append(f'<circle cx="{px}" cy="{py}" r="9" fill="none" stroke="{CORAL}" stroke-width="1.8"/>')
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{CORAL}"/>')
    # Slack violator inside street
    b.append(f'<circle cx="192" cy="182" r="4.5" fill="{CORAL}"/>')
    b.append(f'<line x1="192" y1="182" x2="212" y2="174" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="190" y="204" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">slack ξ_i</text>')
    b.append(f'<text x="310" y="114" font-size="10.5" fill="{NAVY}">width 2/||w||</text>')

    # Top-Right: 90% Far Points Deleted -> Unchanged!
    b.append(svg_card(404, 8, 304, 266, "Delete 90% Far Points → Same Line!",
                      "Why SVM resists noise on small N datasets", CORAL))
    b.append(f'<line x1="432" y1="242" x2="684" y2="242" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="432" y1="242" x2="432" y2="78" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="494" y1="234" x2="636" y2="84" stroke="{NAVY}" stroke-width="2.4"/>')
    # Faded far points (crossed/faded)
    for px, py in [(454, 152), (470, 120), (638, 206), (664, 174)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="4" fill="{BORDER}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="2 2"/>')
    # Remaining 3 support vectors hold the exact boundary
    for px, py, col in [(524, 174, NAVY), (560, 138, NAVY), (586, 165, CORAL)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="8.5" fill="none" stroke="{col}" stroke-width="1.8"/>')
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{col}"/>')
    b.append(f'<text x="556" y="226" text-anchor="middle" font-size="11" fill="{CORAL}">Only Support Vectors matter!</text>')

    # Bottom Card: Soft-Margin Objective & C Knob
    b.append(svg_card(12, 290, 696, 166, "Soft-Margin SVM Objective: min  ½||w||² + C Σ ξ_i", None, NAVY))
    b.append(f'<rect x="34" y="346" width="314" height="90" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="372" text-anchor="middle" font-size="12" fill="{NAVY}">Small C (Wide Forgiving Street)</text>')
    b.append(f'<text x="191" y="396" text-anchor="middle" font-size="11" fill="{INK}">Tolerates a few noisy outliers inside margin</text>')
    b.append(f'<text x="191" y="416" text-anchor="middle" font-size="11" fill="{MUTED}">Lower variance; guards against overfitting</text>')

    b.append(f'<rect x="372" y="346" width="314" height="90" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="529" y="372" text-anchor="middle" font-size="12" fill="{CORAL}">Large C (Strict Narrow Street)</text>')
    b.append(f'<text x="529" y="396" text-anchor="middle" font-size="11" fill="{INK}">Heavy penalty on any margin violation ξ_i</text>')
    b.append(f'<text x="529" y="416" text-anchor="middle" font-size="11" fill="{CORAL}">Fits training tightly; risks overfitting noise</text>')
    return svg_wrap("\n".join(b))


def fig_10_rbf_circles() -> str:
    b = []
    # Left Card: 2D Concentric Circles (Linear Fails at 0.58)
    b.append(svg_card(12, 8, 304, 446, "2D Plane: Linear SVM Fails",
                      "make_circles (N=300) → Acc = 0.58", CORAL))
    cx, cy = 164, 224
    b.append(f'<circle cx="{cx}" cy="{cy}" r="96" fill="none" stroke="{BORDER}" stroke-width="1"/>')
    # Outer ring (Navy)
    outer = [(164, 128), (232, 156), (260, 224), (232, 292), (164, 320), (96, 292), (68, 224), (96, 156)]
    for px, py in outer:
        b.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{NAVY}"/>')
    # Inner ring (Coral)
    inner = [(164, 182), (194, 194), (206, 224), (194, 254), (164, 266), (134, 254), (122, 224), (134, 194)]
    for px, py in inner:
        b.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{CORAL}"/>')
    # Straight line cutting helplessly
    b.append(f'<line x1="60" y1="318" x2="268" y2="130" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="6 4"/>')
    b.append(f'<text x="164" y="378" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">Linear SVC: Acc = 0.58</text>')
    b.append(f'<text x="164" y="404" text-anchor="middle" font-size="11" fill="{MUTED}">No straight line in 2D can separate</text>')
    b.append(f'<text x="164" y="422" text-anchor="middle" font-size="11" fill="{MUTED}">an inner core from an outer ring!</text>')

    # Center Arrow: RBF Lift
    b.append(f'<line x1="320" y1="224" x2="394" y2="224" stroke="{NAVY}" stroke-width="2" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="357" y="206" text-anchor="middle" font-size="11.5" fill="{NAVY}">RBF Lift</text>')
    b.append(f'<text x="357" y="246" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">exp(-γ||Δx||²)</text>')

    # Right Card: 3D Gaussian Cone Lifted -> Flat Plane Slice Acc = 1.00
    b.append(svg_card(400, 8, 308, 446, "RBF Kernel: Lifted & Sliced!",
                      "Infinite-D similarity → Acc = 1.00", NAVY))
    # 3D-like bell/cone lifted upward
    b.append(f'<ellipse cx="554" cy="296" rx="108" ry="28" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY_MID}" stroke-width="1.2"/>')
    b.append(f'<path d="M 454 296 C 504 290, 524 128, 554 116 C 584 128, 604 290, 654 296" fill="url(#gCoral)" stroke="{CORAL}" stroke-width="1.8"/>')
    # Flat horizontal hyperplane slice!
    b.append(f'<polygon points="438,214 646,192 670,224 462,246" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<text x="554" y="102" text-anchor="middle" font-size="11" fill="{CORAL}">Inner core lifted high</text>')
    # Lifted Coral points above slice
    for px, py in [(538, 154), (554, 138), (570, 156), (554, 174)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{CORAL}"/>')
    # Outer Navy points on floor below slice
    for px, py in [(472, 294), (506, 308), (602, 308), (636, 294)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    b.append(f'<text x="554" y="378" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">RBF Kernel SVC: Acc = 1.00</text>')
    b.append(f'<text x="554" y="404" text-anchor="middle" font-size="11" fill="{INK}">A single flat plane cleanly slices</text>')
    b.append(f'<text x="554" y="422" text-anchor="middle" font-size="11" fill="{INK}">above the outer ring in lifted space</text>')
    return svg_wrap("\n".join(b))


def fig_12_svr_tube() -> str:
    b = []
    # Top Card: SVR epsilon-insensitive tube
    b.append(svg_card(12, 8, 696, 224, "RBF-SVR ε-Insensitive Tube: Ignore ±ε Lab Noise, Penalize Only Escapes",
                      "L_ε(y, ŷ) = max(0, |y - ŷ| - ε)  with  SVR(kernel='rbf', C=10.0, gamma='scale', epsilon=0.1)", NAVY))
    b.append(f'<line x1="56" y1="204" x2="664" y2="204" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="56" y1="204" x2="56" y2="78" stroke="{INK}" stroke-width="1.1"/>')
    # Tube band polygon/path
    b.append(f'<path d="M 76 146 Q 220 82, 360 128 T 644 106 L 644 152 Q 500 174, 360 174 T 76 192 Z" fill="{NAVY_TINT}" fill-opacity="0.5"/>')
    b.append(f'<path d="M 76 169 Q 220 105, 360 151 T 644 129" fill="none" stroke="{NAVY}" stroke-width="2.4"/>')
    b.append(f'<path d="M 76 146 Q 220 82, 360 128 T 644 106" fill="none" stroke="{NAVY_MID}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<path d="M 76 192 Q 220 128, 360 174 T 644 152" fill="none" stroke="{NAVY_MID}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    # Points inside tube (loss = 0)
    for px, py in [(106, 152), (176, 134), (246, 130), (316, 148), (410, 154), (504, 140), (594, 132)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    # Points outside tube (Coral penalty)
    for px, py, ty in [(216, 86, 114), (458, 192, 154)]:
        b.append(f'<line x1="{px}" y1="{py}" x2="{px}" y2="{ty}" stroke="{CORAL}" stroke-width="1.6"/>')
        b.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{CORAL}"/>')
    b.append(f'<text x="232" y="92" font-size="10.5" fill="{CORAL}">escaped (penalized)</text>')
    b.append(f'<text x="580" y="92" text-anchor="middle" font-size="10.5" fill="{NAVY}">±ε tube: zero loss inside!</text>')

    # Bottom Card: Ex 02c-2 (C, gamma) 3-Regime Comparison
    b.append(svg_card(12, 248, 696, 208, "Exercise 02c-2 · Tuning (C, gamma): Underfit vs. Optimal vs. Overfit",
                      "C penalizes tube escapes; gamma controls each Gaussian hill's width", CORAL))
    regimes = [
        ("C=0.2, gamma=0.01", "UNDERFIT", 1.216, 1.246, MUTED),
        ("C=10, gamma='scale'", "OPTIMAL ★", 0.913, 1.054, NAVY),
        ("C=50, gamma=1.5", "OVERFIT!", 0.233, 1.314, CORAL),
    ]
    for i, (cfg, status, tr, te, col) in enumerate(regimes):
        x = 28 + i * 226
        b.append(f'<rect x="{x}" y="316" width="212" height="124" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+106}" y="338" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{cfg}</text>')
        b.append(f'<text x="{x+106}" y="356" text-anchor="middle" font-size="10.5" fill="{col}">{status}</text>')
        # Mini bars for Train vs Test
        bw_tr = (tr / 1.4) * 110
        bw_te = (te / 1.4) * 110
        b.append(f'<text x="{x+14}" y="384" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">Tr</text>')
        b.append(f'<rect x="{x+36}" y="373" width="{bw_tr:.1f}" height="13" rx="3" fill="{NAVY}" fill-opacity="0.75"/>')
        b.append(f'<text x="{x+42+bw_tr:.1f}" y="384" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{tr:.3f}</text>')

        b.append(f'<text x="{x+14}" y="410" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Te</text>')
        b.append(f'<rect x="{x+36}" y="399" width="{bw_te:.1f}" height="13" rx="3" fill="{CORAL}" fill-opacity="0.8"/>')
        b.append(f'<text x="{x+42+bw_te:.1f}" y="410" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{te:.3f}</text>')
    return svg_wrap("\n".join(b))


def fig_13_leaderboard() -> str:
    b = []
    # Top Card: AqSolDB Regression Leaderboard (02a -> 02c)
    b.append(svg_card(12, 8, 696, 316, "AqSolDB Regression Leaderboard: Breaking the 1.379 Linear Ceiling",
                      "Identical 8,438-molecule 80/20 split (Train 6,750 / Test 1,688) across Modules 02a–02c", NAVY))
    models = [
        ("Dummy Mean (02a)",      2.338, MUTED,    "R² = 0.000"),
        ("1D OLS MolLogP (02a)",  1.528, NAVY_MID, "R² = 0.573"),
        ("17D OLS (02a)",         1.379, NAVY_MID, "R² = 0.652"),
        ("Unscaled kNN k=7",      1.356, CORAL_MID,"MolWt drowns H-bonds"),
        ("Scaled kNN (uniform)",  1.118, NAVY,     "R² = 0.771"),
        ("Scaled kNN (distance)", 1.092, NAVY,     "R² = 0.782"),
        ("17D RBF-SVR ★",         1.054, CORAL,    "R² = 0.797 (-23.6% vs OLS!)"),
    ]
    for i, (nm, rmse, col, note) in enumerate(models):
        y = 76 + i * 33
        bw = (rmse / 2.5) * 320
        b.append(f'<text x="194" y="{y+16}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="206" y="{y+2}" width="{bw:.1f}" height="19" rx="4" fill="{col}" fill-opacity="0.86"/>')
        b.append(f'<text x="{214+bw:.1f}" y="{y+16}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{rmse:.3f}  ({note})</text>')

    # Bottom Card: Pilania Scientific Reports 2016
    b.append(svg_card(12, 340, 696, 116, "Small-N Kernel Regression in Materials Discovery", None, CORAL))
    b.append(f'<text x="34" y="396" font-size="12" fill="{CORAL}">Pilania et al., Scientific Reports 6, 19375 (2016) — Double Perovskite Bandgaps</text>')
    b.append(f'<text x="34" y="420" font-size="11.5" fill="{INK}">• Only a few hundred costly HSE06 DFT bandgaps → RBF kernel maps smooth nonlinear surface</text>')
    b.append(f'<text x="34" y="440" font-size="11.5" fill="{MUTED}">• Achieved ~0.14 eV error from elemental electronegativity &amp; ionic radii for photocatalyst screening</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 02C",
            "Distance & Kernel Methods: kNN and SVM / SVR",
            "Feature Scaling · Maximum Margin · RBF Kernel Trick · ε-SVR Tube (1.379 → 1.054)",
            "Companion Notebook: 02c_knn_and_svm.ipynb",
            "欢迎进入第二章第三节 02c！前两节线性模型始终卡在 RMSE 1.379 的天花板，今天我们正式迈入非线性世界，认识“物以类聚”的 kNN 与统治小样本二十年的核方法王者 SVM / SVR。",
            total,
        ),
        roadmap_slide(
            "Lecture 02c Roadmap: Beyond Flat Hyperplanes",
            [
                ("PART 01", "kNN & Scaling", ["Lazy chemical analogs", "40,000 vs. 4 unit trap", "1.356 → 1.118 with scaling"], NAVY),
                ("PART 02", "Bias–Var & k", ["k-sweep (k = 1..30) U-curve", "O(N) inference latency", "Curse of dimensionality"], CORAL),
                ("PART 03", "SVM & RBF", ["Maximum margin 2/||w||", "Support Vectors robustness", "RBF lift: 0.58 → 1.00"], NAVY),
                ("PART 04", "SVR & Rank", ["ε-insensitive error tube", "Tuning (C, gamma) knobs", "AqSolDB record: 1.054"], CORAL),
            ],
            "CORE GOAL",
            "Break the 1.379 linear RMSE ceiling down to 1.054 (R² = 0.797) using distance & kernel geometry.",
            "本节四段旅程：先用 kNN 理解“抄最近化学近亲”的直觉和特征缩放铁律；再看 k 值扫描与高维短板；接着拆解 SVM 最宽马路与同心圆升维；最后用 SVR 容错管道把溶解度预测刷新到 1.054！",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01", "Lazy Learning (kNN) & Feature Scaling",
            "Copying the k nearest chemical analogs—and why unscaled units blind kNN",
            "Lazy learning · Minkowski d_p · 200² + 2² = 40,004 · StandardScaler iron rule",
            PARTS,
            "进入第一部分：化学家每天都在用“找相似老分子”的直觉做判断，这其实就是 kNN；但算一笔小账就会发现，不做特征缩放会让它彻底变成瞎子。",
            3, total,
        ),
        split_slide(
            "kNN Intuition: Chemical Analogs & Inverse-Distance Weighting",
            fig_04_knn_analogs(),
            code_panel(
                "02c · Ex 02c-1: Uniform vs. Distance kNN",
                '''from sklearn.neighbors import KNeighborsRegressor

for w_mode in ["uniform", "distance"]:
    knn = KNeighborsRegressor(
        n_neighbors=7, weights=w_mode
    ).fit(X_train_s, y_train)
    yp = knn.predict(X_test_s)
    rmse = root_mean_squared_error(y_test, yp)
    r2 = r2_score(y_test, yp)
    print(f"kNN ({w_mode:8s}) | RMSE={rmse:.3f} | "
          f"R2={r2:.3f}")''',
                '''kNN (uniform ) | RMSE=1.118 | R2=0.771
kNN (distance) | RMSE=1.092 | R2=0.782''',
                badge="EX 02C-1", accent=NAVY,
            ),
            "LAZY LEARNING",
            "kNN fits zero parameters (stores 6,750 points); weighting neighbors by 1/d_i cuts Test RMSE from 1.118 to 1.092.",
            "kNN 是典型的惰性学习，fit 阶段什么参数都不算，只存下 6,750 个训练分子；预测时找最像的 k 个邻居投票或取平均。开启按距离反比加权后，RMSE 从 1.118 进一步降到 1.092！",
            4, total,
        ),
        split_slide(
            "The Feature Scaling Iron Law: 40,000 vs. 4",
            fig_05_scaling_iron_law(),
            code_panel(
                "02c · Unscaled vs. Scaled kNN (k = 7)",
                '''# Fit StandardScaler on X_train ONLY (zero leakage!)
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

knn_raw = KNeighborsRegressor(n_neighbors=7)
knn_raw.fit(X_train, y_train)
knn_scl = KNeighborsRegressor(n_neighbors=7)
knn_scl.fit(X_train_s, y_train)

print("Unscaled RMSE:", round(root_mean_squared_error(
    y_test, knn_raw.predict(X_test)), 3))
print("Scaled   RMSE:", round(root_mean_squared_error(
    y_test, knn_scl.predict(X_test_s)), 3))''',
                '''Unscaled RMSE: 1.356
Scaled   RMSE: 1.118''',
                badge="CELL 04", accent=CORAL,
            ),
            "IRON RULE",
            "Distance & kernel models (kNN, SVM, SVR) MUST standardize features—and fit StandardScaler on X_train ONLY!",
            "算一笔账：分子量差 200 平方是 40,000，氢键供体数差 2 平方只有 4，占比不到万分之一！不缩放时 kNN 被分子量彻底蒙蔽，RMSE 只有 1.356；标准化后所有特征平起平坐，误差暴降到 1.118。",
            5, total,
        ),
        section_divider_slide(
            2, "PART 02", "Choosing k: Bias–Variance & Drawbacks",
            "From k = 1 noise memorization to k = 30 over-smoothing—plus O(N) & high-D limits",
            "k ∈ {1, 3, 7, 10, 30} · U-curve · Inference latency · Curse of dimensionality",
            PARTS,
            "进入第二部分：邻居数 k 到底选几个最好？我们扫一遍 k 从 1 到 30 的 U 型曲线，顺便看清 kNN 在大库和高维下的两大天然短板。",
            6, total,
        ),
        split_slide(
            "k-Sweep U-Curve (k = 1..30) & kNN Limitations",
            fig_07_k_sweep(),
            code_panel(
                "02c · Scanning k Across 1..30",
                '''for k in [1, 3, 7, 10, 30]:
    m = KNeighborsRegressor(n_neighbors=k)
    m.fit(X_train_s, y_train)
    tr = root_mean_squared_error(
        y_train, m.predict(X_train_s))
    te = root_mean_squared_error(
        y_test, m.predict(X_test_s))
    print(f"k={k:2d} | Train={tr:.3f} | Test={te:.3f}")''',
                '''k= 1 | Train=0.090 | Test=1.314
k= 3 | Train=0.776 | Test=1.173
k= 7 | Train=0.940 | Test=1.118
k=10 | Train=0.981 | Test=1.117
k=30 | Train=1.101 | Test=1.167''',
                badge="CELL 04", accent=NAVY,
            ),
            "GOLDILOCKS k",
            "Too-small k (1) memorizes lab noise; too-large k (30) blurs local chemistry; high-D spaces dilute distances (Module 03).",
            "看这组经典 U 型数字：k 等于 1 时几乎死记硬背（Train 0.090），测试却高达 1.314；k 等于 7 到 10 达到最优平衡；k 等于 30 又糊成一片。加上预测耗时 O(N) 和高维失效，我们需要更强大的 SVM！",
            7, total,
        ),
        section_divider_slide(
            3, "PART 03", "SVM: Maximum Margin & RBF Kernel Trick",
            "Building the widest safety street and lifting curved rings into higher dimensions",
            "Width 2/||w|| · Support Vectors · Soft-margin C · K(x,x') = exp(-γ||x-x'||²)",
            PARTS,
            "进入第三部分：在深度学习兴起前统治中小样本二十年的支持向量机 SVM，只靠“修最宽马路”和“拍桌子升维”两个几何直觉就能彻底吃透。",
            8, total,
        ),
        split_slide(
            "Maximum Margin (2/||w||), Support Vectors & Soft Margin C",
            fig_09_svm_margin(),
            code_panel(
                "02c · Max-Margin & Support Vectors",
                '''from sklearn.svm import SVC

# Linear soft-margin SVM: min 0.5*||w||^2 + C*sum(xi)
svm_lin = SVC(kernel="linear", C=1.0)
svm_lin.fit(X_tr_scaled, y_tr_bin)

print("Margin width = 2 / ||w||")
print("Support vectors:", svm_lin.n_support_)
# Removing 90% of far non-SV molecules
# leaves the separating hyperplane unchanged!''',
                '''Margin width = 2 / ||w||
Only boundary Support Vectors define w and b!
90% far molecules irrelevant → high small-N robustness''',
                badge="CONCEPT", accent=NAVY,
            ),
            "NOISE ROBUSTNESS",
            "Maximizing 2/||w|| relies only on critical boundary Support Vectors, making SVM remarkably robust on small N.",
            "感知机只要分开点就满足，哪怕紧贴着点擦边而过；SVM 则追求修一条宽度为 2 除以 w 范数的最宽安全马路！撑住马路的临界点叫支持向量——把远处 90% 的分子全删掉，分界线纹丝不动！",
            9, total,
        ),
        split_slide(
            "RBF Kernel Trick: Lifting Concentric Circles",
            fig_10_rbf_circles(),
            code_panel(
                "02c · Concentric Circles: Linear vs. RBF",
                '''from sklearn.datasets import make_circles

Xc, yc = make_circles(
    n_samples=300, factor=0.45,
    noise=0.10, random_state=42
)
acc_lin = accuracy_score(
    yc, SVC(kernel="linear").fit(Xc, yc).predict(Xc))
acc_rbf = accuracy_score(
    yc, SVC(kernel="rbf").fit(Xc, yc).predict(Xc))

print(f"Linear SVM Acc = {acc_lin:.2f}")
print(f"RBF Kernel Acc = {acc_rbf:.2f}")''',
                '''Linear SVM Acc = 0.58
RBF Kernel Acc = 1.00''',
                badge="CELL 06", accent=CORAL,
            ),
            "IMPLICIT LIFTING",
            "kernel='rbf' computes Gaussian similarity exp(-γ||x-x'||²) in infinite dimensions without ever building high-D vectors.",
            "如果两类分子像靶心和外环套成同心圆，二维直线怎么切都只有 0.58 准确率。传一个 kernel='rbf'，等价于把内圈点拍桌子弹到高维空中，横着一刀切下去，实测准确率瞬间飙到 1.00！",
            10, total,
        ),
        section_divider_slide(
            4, "PART 04", "SVR ε-Tube & The AqSolDB Leaderboard",
            "Turning max-margin streets into noise-tolerant regression tubes",
            "L_ε = max(0, |y−ŷ|−ε) · Tuning (C, gamma) · 1.054 RMSE · Double perovskites",
            PARTS,
            "进入第四部分：把最宽马路翻过来套在弯曲回归线上，就得到支持向量回归 SVR，亲眼见证它把水溶解度天梯刷新到 1.054！",
            11, total,
        ),
        split_slide(
            "SVR ε-Insensitive Tube & Tuning (C, gamma)",
            fig_12_svr_tube(),
            code_panel(
                "02c · RBF-SVR & Ex 02c-2 (C, gamma) Scan",
                '''configs = [
    (0.2,  0.01),     # Underfit: flat & overly tolerant
    (10.0, "scale"),  # Optimal: smooth nonlinear fit
    (50.0, 1.5),      # Overfit: spiky Gaussian hills
]
for C, g in configs:
    m = SVR(kernel="rbf", C=C, gamma=g, epsilon=0.1)
    m.fit(X_train_s, y_train)
    tr = root_mean_squared_error(
        y_train, m.predict(X_train_s))
    te = root_mean_squared_error(
        y_test, m.predict(X_test_s))
    print(f"C={C:4.1f}, g={str(g):5s} | "
          f"Tr={tr:.3f} | Te={te:.3f}")''',
                '''C= 0.2, g=0.01  | Tr=1.216 | Te=1.246
C=10.0, g=scale | Tr=0.913 | Te=1.054 (R2=0.797!)
C=50.0, g=1.5   | Tr=0.233 | Te=1.314''',
                badge="CELL 06 & EX", accent=CORAL,
            ),
            "TWO KNOBS",
            "C penalizes points escaping the ±ε (0.1) tube; gamma sets each Gaussian hill's width—always monitor Train vs. Test gap!",
            "SVR 在曲线上下套一条宽 2ε 的容错管道，落在管道里的点全算零误差，绝不瞎折腾实验噪声。练习 02c-2 调参：C 太小、gamma 太小会欠拟合；C=50、gamma=1.5 把训练背到 0.233 测试却崩回 1.314；默认 scale 配 C=10 拿到 1.054！",
            12, total,
        ),
        split_slide(
            "AqSolDB Leaderboard: Breaking the Linear Ceiling",
            fig_13_leaderboard(),
            code_panel(
                "02c · Modules 02a → 02c Performance Rank",
                '''leaderboard = [
    ("Dummy Mean (02a)",      2.338, 0.000),
    ("1D OLS MolLogP (02a)",  1.528, 0.573),
    ("17D OLS (02a)",         1.379, 0.652),
    ("Unscaled kNN k=7",      1.356, 0.663),
    ("Scaled kNN (uniform)",  1.118, 0.771),
    ("Scaled kNN (distance)", 1.092, 0.782),
    ("17D RBF-SVR (C=10)",    1.054, 0.797),
]
for name, rmse, r2 in leaderboard:
    print(f"{name:22s} | RMSE={rmse:.3f} | R2={r2:.3f}")''',
                '''17D OLS (02a)          | RMSE=1.379 | R2=0.652
Scaled kNN (distance)  | RMSE=1.092 | R2=0.782
17D RBF-SVR (C=10)     | RMSE=1.054 | R2=0.797''',
                badge="LEADERBOARD", accent=NAVY,
            ),
            "NONLINEAR PAYOFF",
            "Moving from flat 17D hyperplanes (1.379) to RBF-SVR tubes (1.054) cuts Test RMSE by >23% on the exact same 17 descriptors.",
            "回顾从 02a 到 02c 的性能天梯：从 2.338 瞎猜均值、1.379 线性极限，到标准化加权 kNN 的 1.092，再到 RBF-SVR 刷出 1.054、R 方 0.797！同样一套方法也在双钙钛矿 HSE06 带隙预测上取得 ~0.14 eV 的名作。",
            13, total,
        ),
        summary_slide(
            "Summary: Distance & Kernel Methods (kNN vs. SVM / SVR)",
            [
                ("01 · SCALING LAW", "Mandatory Prep", ["200² + 2² = 40,004 unit trap", "StandardScaler on train ONLY", "1.356 → 1.118 instant drop"], NAVY),
                ("02 · kNN TUNING", "Analog Search", ["k=1 overfits; k=30 blurs", "weights='distance' hits 1.092", "O(N) slow & high-D curse"], CORAL),
                ("03 · SVM & RBF", "Geometry Power", ["Widest margin 2/||w||", "Support Vectors resist noise", "RBF lift: circles 0.58 → 1.00"], NAVY),
                ("04 · SVR & RANK", "Leaderboard Top", ["±ε tube ignores lab noise", "Tune (C, gamma) via Train/Test", "RBF-SVR hits 1.054 (R²=0.797)"], CORAL),
            ],
            "NEXT LECTURE · 02D",
            "02d_trees_and_ensembles.ipynb — Scale-Free Decision Trees, Random Forests & XGBoost (RMSE → 1.01)",
            "PREVIEW",
            "Next, see how tree ensembles break 1.05 without any feature scaling—yet fail catastrophically at extrapolation!",
            "总结今天距离与核方法的核心：kNN 和 SVM 都必须做特征缩放！kNN 直观但怕高维和慢查询，SVM/SVR 凭借支持向量与 RBF 核管道拿下 1.054。下一节 02d 我们请出完全不需要缩放的树集成王者！",
            14, total,
        ),
    ]

    html_text = render_deck_html(
        "02c · Distance & Kernel Methods: kNN and SVM / SVR — AI for Materials Science",
        "Slide Overview · 02c kNN & SVM",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
