#!/usr/bin/env python3
"""Build 02d · Decision Trees & Ensemble Learning HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · CART Trees"),
    (2, "02 · Random Forest"),
    (3, "03 · Boosting & XGB"),
    (4, "04 · Limits & XAI"),
]


# ── BESPOKE VECTOR FIGURES FOR 02D ───────────────────────────────────────────

def fig_04_cart_splits() -> str:
    b = []
    # Top Card: Real AqSolDB depth-2 CART tree
    b.append(svg_card(12, 8, 696, 248,
                      "Real AqSolDB CART Tree (max_depth = 2, N = 6,750 train)",
                      "Greedy split minimizes weighted MSE: 5.36 → 2.83 at root", NAVY))

    # Root node
    b.append(f'<rect x="228" y="68" width="264" height="44" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.5"/>')
    b.append(f'<text x="360" y="86" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">MolLogP &lt;= 2.88</text>')
    b.append(f'<text x="360" y="103" text-anchor="middle" font-size="10.5" fill="{MUTED}">n = 6,750 · val = −3.01 · mse = 5.36</text>')

    # Arrows from root to depth-1
    b.append(f'<line x1="296" y1="112" x2="184" y2="134" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="224" y="124" text-anchor="end" font-size="10.5" fill="{NAVY}">True</text>')
    b.append(f'<line x1="424" y1="112" x2="536" y2="134" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="496" y="124" text-anchor="start" font-size="10.5" fill="{CORAL}">False</text>')

    # Depth-1 nodes
    b.append(f'<rect x="64" y="136" width="236" height="42" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="182" y="154" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">BertzCT &lt;= 248.32</text>')
    b.append(f'<text x="182" y="170" text-anchor="middle" font-size="10.5" fill="{MUTED}">n = 4,373 · val = −1.84 · mse = 2.41</text>')

    b.append(f'<rect x="420" y="136" width="236" height="42" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="538" y="154" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">MolLogP &lt;= 4.97</text>')
    b.append(f'<text x="538" y="170" text-anchor="middle" font-size="10.5" fill="{MUTED}">n = 2,377 · val = −5.17 · mse = 3.59</text>')

    # Arrows to 4 leaves
    leaf_specs = [
        (134, 178, 98,  198, NAVY,  26,  "Leaf: −1.12", "n = 2,016 · mse 2.33"),
        (230, 178, 262, 198, NAVY,  190, "Leaf: −2.45", "n = 2,357 · mse 1.67"),
        (488, 178, 456, 198, CORAL, 384, "Leaf: −4.32", "n = 1,608 · mse 1.90"),
        (586, 178, 620, 198, CORAL, 548, "Leaf: −6.96", "n = 769 · mse 2.41"),
    ]
    for x1, y1, x2, y2, col, lx, l1, l2 in leaf_specs:
        mk = "aNavy" if col == NAVY else "aCoral"
        fill = NAVY_TINT if col == NAVY else CORAL_TINT
        b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2-2}" stroke="{col}" stroke-width="1.3" marker-end="url(#{mk})"/>')
        b.append(f'<rect x="{lx}" y="{y2}" width="146" height="42" rx="7" fill="{fill}" fill-opacity="0.45" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{lx+73}" y="{y2+18}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{l1}</text>')
        b.append(f'<text x="{lx+73}" y="{y2+34}" text-anchor="middle" font-size="10" fill="{MUTED}">{l2}</text>')

    # Bottom-Left Card: 2D Axis-Aligned Partitioning
    b.append(svg_card(12, 270, 340, 188, "2D Axis-Aligned Partitions",
                      "Scale-invariant splits — zero StandardScaler!", NAVY))
    px, py, pw, ph = 64, 340, 260, 88
    b.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{WHITE}" stroke="{INK}" stroke-width="1.2"/>')
    # Split lines: MolLogP = 2.88 (~41% width), 4.97 (~71% width)
    sx1 = px + 0.42 * pw
    sx2 = px + 0.72 * pw
    sy1 = py + 0.48 * ph
    b.append(f'<rect x="{px}" y="{py}" width="{sx1-px:.1f}" height="{sy1-py:.1f}" fill="{NAVY_TINT}" fill-opacity="0.45"/>')
    b.append(f'<rect x="{sx2:.1f}" y="{py}" width="{px+pw-sx2:.1f}" height="{ph}" fill="{CORAL_TINT}" fill-opacity="0.65"/>')
    b.append(f'<line x1="{sx1:.1f}" y1="{py}" x2="{sx1:.1f}" y2="{py+ph}" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="4 3"/>')
    b.append(f'<line x1="{px}" y1="{sy1:.1f}" x2="{sx1:.1f}" y2="{sy1:.1f}" stroke="{NAVY_MID}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    b.append(f'<line x1="{sx2:.1f}" y1="{py}" x2="{sx2:.1f}" y2="{py+ph}" stroke="{CORAL}" stroke-width="1.6" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{(px+sx1)/2:.1f}" y="{(py+sy1)/2+4:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">−1.12</text>')
    b.append(f'<text x="{(px+sx1)/2:.1f}" y="{(sy1+py+ph)/2+4:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">−2.45</text>')
    b.append(f'<text x="{(sx1+sx2)/2:.1f}" y="{py+ph/2+4:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">−4.32</text>')
    b.append(f'<text x="{(sx2+px+pw)/2:.1f}" y="{py+ph/2+4:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">−6.96</text>')
    b.append(f'<text x="{px+pw/2}" y="{py+ph+16}" text-anchor="middle" font-size="11" fill="{MUTED}">MolLogP (2.88 · 4.97)</text>')
    b.append(f'<text x="38" y="{py+ph/2}" text-anchor="middle" font-size="10.5" fill="{MUTED}" transform="rotate(-90 38 {py+ph/2})">BertzCT</text>')

    # Bottom-Right Card: Gini Impurity
    b.append(svg_card(368, 270, 340, 188, "Classification: Gini Impurity",
                      "Gini = 1 − Σ p_k²  (0 = pure, 0.5 = 50/50)", CORAL))
    # Pure box
    b.append(f'<rect x="386" y="338" width="144" height="104" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="458" y="357" text-anchor="middle" font-size="11.5" fill="{NAVY}">100% Soluble</text>')
    for i in range(6):
        cx = 412 + (i % 3) * 44
        cy = 376 + (i // 3) * 24
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{NAVY}" opacity="0.8"/>')
    b.append(f'<text x="458" y="428" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">Gini = 0.00</text>')

    # Mixed box
    b.append(f'<rect x="546" y="338" width="144" height="104" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="618" y="357" text-anchor="middle" font-size="11.5" fill="{CORAL}">50 / 50 Mix</text>')
    for i in range(6):
        cx = 572 + (i % 3) * 44
        cy = 376 + (i // 3) * 24
        col = NAVY if i % 2 == 0 else CORAL
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{col}" opacity="0.82"/>')
    b.append(f'<text x="618" y="428" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">Gini = 0.50</text>')
    return svg_wrap("\n".join(b))


def fig_05_depth_overfit() -> str:
    b = []
    # Top Card: Grouped Bar Chart
    b.append(svg_card(12, 8, 696, 268,
                      "Single Tree Depth Trade-Off on AqSolDB (RMSE)",
                      "Unconstrained depth memorizes noise: Train 0.065 vs. Test 1.418", CORAL))

    ox, oy, pw, ph = 86, 240, 560, 156
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')

    def py(v): return oy - (v / 1.6) * ph

    for tick in [0.0, 0.4, 0.8, 1.2, 1.6]:
        yt = py(tick)
        if tick > 0:
            b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{yt+4:.1f}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{tick:.1f}</text>')

    groups = [
        ("max_depth = 4",    1.189, 1.229, 168),
        ("max_depth = 8",    0.927, 1.207, 356),
        ("max_depth = None", 0.065, 1.418, 544),
    ]
    bw = 44
    for lbl, tr_v, te_v, cx in groups:
        y_tr, y_te = py(tr_v), py(te_v)
        b.append(f'<rect x="{cx-bw-4}" y="{y_tr:.1f}" width="{bw}" height="{oy-y_tr:.1f}" rx="4" fill="{NAVY}" opacity="0.82"/>')
        b.append(f'<text x="{cx-bw/2-4}" y="{y_tr-6:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">{tr_v:.3f}</text>')
        b.append(f'<rect x="{cx+4}" y="{y_te:.1f}" width="{bw}" height="{oy-y_te:.1f}" rx="4" fill="{CORAL}" opacity="0.85"/>')
        b.append(f'<text x="{cx+bw/2+4}" y="{y_te-6:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">{te_v:.3f}</text>')
        b.append(f'<text x="{cx}" y="{oy+18}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')

    # Overfitting gap callout on None
    b.append(f'<rect x="596" y="138" width="96" height="44" rx="6" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="644" y="156" text-anchor="middle" font-size="10.5" fill="{CORAL}">Overfit Gap</text>')
    b.append(f'<text x="644" y="172" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Δ = 1.353</text>')

    # Legend inside top-right
    b.append(f'<rect x="98" y="76" width="176" height="32" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<rect x="110" y="86" width="12" height="12" rx="2" fill="{NAVY}" opacity="0.82"/>')
    b.append(f'<text x="128" y="96" font-size="11" fill="{NAVY}">Train</text>')
    b.append(f'<rect x="184" y="86" width="12" height="12" rx="2" fill="{CORAL}" opacity="0.85"/>')
    b.append(f'<text x="202" y="96" font-size="11" fill="{CORAL}">Test</text>')
    b.append(f'<text x="38" y="{oy-ph/2}" text-anchor="middle" font-size="11.5" fill="{INK}" transform="rotate(-90 38 {oy-ph/2})">RMSE (logS)</text>')

    # Bottom-Left Card: Pruned Step Curve
    b.append(svg_card(12, 290, 340, 166, "Pruned Tree (depth = 4–8)",
                      "Coarse regions capture smooth trend", NAVY))
    mx, my, mw, mh = 44, 434, 276, 74
    b.append(f'<line x1="{mx}" y1="{my}" x2="{mx+mw}" y2="{my}" stroke="{INK}" stroke-width="1"/>')
    b.append(f'<line x1="{mx}" y1="{my}" x2="{mx}" y2="{my-mh}" stroke="{INK}" stroke-width="1"/>')
    pts_d = [(25,58),(48,50),(72,56),(98,38),(125,44),(156,34),(184,26),(216,22),(248,14)]
    for dx, dy in pts_d:
        b.append(f'<circle cx="{mx+dx}" cy="{my-dy}" r="3" fill="{NAVY_MID}" opacity="0.7"/>')
    b.append(f'<path d="M {mx},{my-55} H {mx+84} V {my-39} H {mx+170} V {my-25} H {mx+268}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')

    # Bottom-Right Card: Unpruned Jagged Curve
    b.append(svg_card(368, 290, 340, 166, "Unpruned Tree (depth = None)",
                      "Tiny noisy boxes chase every outlier", CORAL))
    rx, ry, rw, rh = 400, 434, 276, 74
    b.append(f'<line x1="{rx}" y1="{ry}" x2="{rx+rw}" y2="{ry}" stroke="{INK}" stroke-width="1"/>')
    b.append(f'<line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry-rh}" stroke="{INK}" stroke-width="1"/>')
    for dx, dy in pts_d:
        b.append(f'<circle cx="{rx+dx}" cy="{ry-dy}" r="3" fill="{NAVY_MID}" opacity="0.7"/>')
    b.append(f'<path d="M {rx},{ry-58} H {rx+36} V {ry-50} H {rx+60} V {ry-56} H {rx+85} V {ry-38} H {rx+112} V {ry-44} H {rx+142} V {ry-34} H {rx+172} V {ry-26} H {rx+202} V {ry-22} H {rx+234} V {ry-14} H {rx+268}" fill="none" stroke="{CORAL}" stroke-width="2.0"/>')
    return svg_wrap("\n".join(b))


def fig_07_rf_bagging_oob() -> str:
    b = []
    # Top Card: Bootstrap + Feature Subsampling + OOB
    b.append(svg_card(12, 8, 696, 266,
                      "Double Randomness: Bootstrap Samples + Feature Subsets",
                      "150 parallel decorrelated trees + free 36.8% Out-of-Bag validation", NAVY))

    # Left: Train split box
    b.append(f'<rect x="28" y="76" width="142" height="94" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="99" y="102" text-anchor="middle" font-size="12" fill="{NAVY}">Train (6,750)</text>')
    b.append(f'<text x="99" y="124" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">63.2% In-Bag</text>')
    b.append(f'<text x="99" y="144" text-anchor="middle" font-size="10.5" fill="{MUTED}">Bootstrap draw</text>')

    b.append(f'<rect x="28" y="186" width="142" height="72" rx="7" fill="{CORAL_TINT}" fill-opacity="0.6" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="99" y="210" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">36.8% OOB</text>')
    b.append(f'<text x="99" y="230" text-anchor="middle" font-size="10.5" fill="{MUTED}">(1 − 1/n)^n → e⁻¹</text>')
    b.append(f'<text x="99" y="246" text-anchor="middle" font-size="10.5" fill="{CORAL}">Free held-out check</text>')

    # Middle: 3 decorrelated trees
    trees = [("Tree 1", 74), ("Tree 2", 126), ("Tree 150", 178)]
    for tname, ty in trees:
        b.append(f'<line x1="170" y1="122" x2="226" y2="{ty+21}" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
        b.append(f'<rect x="232" y="{ty}" width="208" height="42" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="336" y="{ty+18}" text-anchor="middle" font-size="12" fill="{NAVY}">{tname} (decorrelated)</text>')
        b.append(f'<text x="336" y="{ty+34}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">max_features="sqrt" (4/17)</text>')
        b.append(f'<line x1="440" y1="{ty+21}" x2="486" y2="128" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')

    # Right: Ensemble Mean + OOB box
    b.append(f'<rect x="492" y="78" width="196" height="98" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.5"/>')
    b.append(f'<text x="590" y="102" text-anchor="middle" font-size="12.5" fill="{NAVY}">Ensemble Mean (1/M)</text>')
    b.append(f'<line x1="508" y1="112" x2="672" y2="112" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="590" y="136" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">Test RMSE = 1.015</text>')
    b.append(f'<text x="590" y="158" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">Test R²   = 0.811</text>')

    # OOB dashed arrow to OOB score card
    b.append(f'<line x1="170" y1="234" x2="486" y2="234" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="5 3" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="492" y="204" width="196" height="54" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="590" y="226" text-anchor="middle" font-size="11.5" fill="{CORAL}">Free OOB Validation</text>')
    b.append(f'<text x="590" y="246" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">OOB R² = 0.817</text>')

    # Bottom-Left Card: Variance Reduction Math
    b.append(svg_card(12, 290, 340, 166, "Why Feature Subsampling Matters",
                      "Decorrelating trees cuts ensemble variance", NAVY))
    b.append(f'<rect x="30" y="358" width="304" height="40" rx="6" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="182" y="383" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">Var = ρ·σ² + ((1 − ρ)/M)·σ²</text>')
    b.append(f'<text x="182" y="420" text-anchor="middle" font-size="11.5" fill="{INK}">Large M alone cannot remove ρ·σ²;</text>')
    b.append(f'<text x="182" y="439" text-anchor="middle" font-size="11.5" fill="{CORAL}">max_features="sqrt" shrinks ρ!</text>')

    # Bottom-Right Card: Science 2018 Case
    b.append(svg_card(368, 290, 340, 166, "Landmark Case · Science 2018",
                      "Ahneman et al., Science 360, 186–190", CORAL))
    b.append(f'<text x="388" y="370" font-size="12" fill="{INK}">· 4,608 Pd-catalyzed C–N couplings</text>')
    b.append(f'<text x="388" y="396" font-size="12" fill="{INK}">· Benchmarked Linear, kNN, SVM, NN, RF</text>')
    b.append(f'<text x="388" y="424" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">· Random Forest won: R² = 0.92</text>')
    return svg_wrap("\n".join(b))


def fig_09_boosting_residuals() -> str:
    b = []
    # Top Card: Sequential Residual Relay
    b.append(svg_card(12, 8, 696, 248,
                      "Sequential Residual Relay (True Molecule logS = −3.30)",
                      "For MSE loss, negative gradient −∂ℓ/∂F equals exact residual y − F_{m−1}", CORAL))

    # 3 trees + sum box
    b.append(f'<rect x="28" y="76" width="132" height="78" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="94" y="98" text-anchor="middle" font-size="12" fill="{NAVY}">Tree 1 (Base)</text>')
    b.append(f'<text x="94" y="120" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">pred = −2.80</text>')
    b.append(f'<text x="94" y="140" text-anchor="middle" font-size="10.5" fill="{MUTED}">coarse estimate</text>')

    b.append(f'<line x1="160" y1="115" x2="216" y2="115" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="188" y="102" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">res −0.50</text>')

    b.append(f'<rect x="222" y="76" width="132" height="78" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="288" y="98" text-anchor="middle" font-size="12" fill="{CORAL}">Tree 2 (Fix 1)</text>')
    b.append(f'<text x="288" y="120" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">fit = −0.40</text>')
    b.append(f'<text x="288" y="140" text-anchor="middle" font-size="10.5" fill="{MUTED}">learns error</text>')

    b.append(f'<line x1="354" y1="115" x2="410" y2="115" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="382" y="102" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">res −0.10</text>')

    b.append(f'<rect x="416" y="76" width="132" height="78" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="482" y="98" text-anchor="middle" font-size="12" fill="{CORAL}">Tree 3 (Fix 2)</text>')
    b.append(f'<text x="482" y="120" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">fit = −0.08</text>')
    b.append(f'<text x="482" y="140" text-anchor="middle" font-size="10.5" fill="{MUTED}">fine correction</text>')

    b.append(f'<line x1="548" y1="115" x2="582" y2="115" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="588" y="76" width="104" height="78" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="640" y="98" text-anchor="middle" font-size="12" fill="{NAVY}">Sum F_3</text>')
    b.append(f'<text x="640" y="122" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">−3.28</text>')
    b.append(f'<text x="640" y="141" text-anchor="middle" font-size="10" fill="{MUTED}">err = 0.02</text>')

    # Formula banner
    b.append(f'<rect x="28" y="176" width="664" height="62" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="360" y="200" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">Additive Update:  F_m(x) = F_{{m−1}}(x) + η · h_m(x)</text>')
    b.append(f'<text x="360" y="223" text-anchor="middle" font-size="11.5" fill="{MUTED}">XGBoost adds 2nd-order Taylor acceleration + penalty Ω(h) = γT + ½λ Σ w_t²</text>')

    # Bottom-Left Card: 3 Implementations
    b.append(svg_card(12, 270, 428, 188, "GBDT vs. XGBoost vs. LightGBM / HistGBDT",
                      "Same residual math, faster split engineering", NAVY))
    rows = [
        ("sklearn GBDT",        "Exact greedy splits · great baseline", "RMSE 1.047", NAVY_MID),
        ("XGBoost",             "2nd-order + L1/L2 Ω(h) + subsample", "RMSE 1.029", CORAL),
        ("LightGBM / HistGBDT", "256-bin histogram + leaf-wise speed", "Fast >50k",  NAVY),
    ]
    for i, (nm, desc, tag, col) in enumerate(rows):
        ry = 334 + i * 38
        b.append(f'<rect x="28" y="{ry}" width="396" height="31" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="40" y="{ry+20}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{nm}</text>')
        b.append(f'<text x="176" y="{ry+20}" font-size="10.5" fill="{MUTED}">{desc}</text>')
        b.append(f'<text x="414" y="{ry+20}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{col}">{tag}</text>')

    # Bottom-Right Card: Nat. Commun. 2018
    b.append(svg_card(456, 270, 252, 188, "Nat. Commun. 2018",
                      "Lu et al., 9, 3405", CORAL))
    b.append(f'<text x="474" y="352" font-size="11.5" fill="{INK}">· GBRT + 14 physical descriptors</text>')
    b.append(f'<text x="474" y="378" font-size="11.5" fill="{INK}">· Screened 5,158 lead-free</text>')
    b.append(f'<text x="482" y="396" font-size="11.5" fill="{INK}">hybrid perovskites in mins</text>')
    b.append(f'<text x="474" y="424" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">· 6 DFT-verified (0.9–1.6 eV)</text>')
    return svg_wrap("\n".join(b))


def fig_10_boosting_hyperparams() -> str:
    b = []
    # Top Card: Aggressive vs Regularized XGBoost (Ex 02d-2)
    b.append(svg_card(12, 8, 696, 246,
                      "Exercise 02d-2: Aggressive vs. Regularized XGBoost",
                      "Fast learning rate + deep trees memorize noise; slow-cooking generalizes", NAVY))

    # Horizontal dumbbell scale: RMSE 0.0 to 1.25
    ox, pw = 228, 430
    def px(v): return ox + (v / 1.25) * pw

    # Axis ticks at bottom of chart
    ay = 210
    b.append(f'<line x1="{ox}" y1="{ay}" x2="{ox+pw}" y2="{ay}" stroke="{INK}" stroke-width="1.2"/>')
    for t in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2]:
        xt = px(t)
        b.append(f'<line x1="{xt:.1f}" y1="78" x2="{xt:.1f}" y2="{ay}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{xt:.1f}" y="{ay+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{t:.1f}</text>')
    b.append(f'<text x="{ox+pw/2}" y="{ay+34}" text-anchor="middle" font-size="11" fill="{INK}">RMSE (log mol/L) — Lower is better</text>')

    # Row 1: Aggressive (0.069 vs 1.107)
    r1y = 114
    b.append(f'<text x="216" y="{r1y-4}" text-anchor="end" font-size="12" fill="{CORAL}">Aggressive XGB</text>')
    b.append(f'<text x="216" y="{r1y+12}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">lr=0.40, depth=10</text>')
    b.append(f'<line x1="{px(0.069):.1f}" y1="{r1y}" x2="{px(1.107):.1f}" y2="{r1y}" stroke="{CORAL}" stroke-width="4" opacity="0.45"/>')
    b.append(f'<circle cx="{px(0.069):.1f}" cy="{r1y}" r="6" fill="{NAVY}"/>')
    b.append(f'<text x="{px(0.069):.1f}" y="{r1y-12}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Train 0.069</text>')
    b.append(f'<circle cx="{px(1.107):.1f}" cy="{r1y}" r="6" fill="{CORAL}"/>')
    b.append(f'<text x="{px(1.107):.1f}" y="{r1y-12}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Test 1.107</text>')
    b.append(f'<text x="{px(0.58):.1f}" y="{r1y+18}" text-anchor="middle" font-size="10.5" fill="{CORAL}">Huge overfit gap (Δ = 1.038)</text>')

    # Row 2: Regularized (0.615 vs 1.015)
    r2y = 172
    b.append(f'<text x="216" y="{r2y-4}" text-anchor="end" font-size="12" fill="{NAVY}">Regularized XGB</text>')
    b.append(f'<text x="216" y="{r2y+12}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">lr=0.05, d=6, sub=0.8</text>')
    b.append(f'<line x1="{px(0.615):.1f}" y1="{r2y}" x2="{px(1.015):.1f}" y2="{r2y}" stroke="{NAVY}" stroke-width="4" opacity="0.45"/>')
    b.append(f'<circle cx="{px(0.615):.1f}" cy="{r2y}" r="6" fill="{NAVY}"/>')
    b.append(f'<text x="{px(0.615):.1f}" y="{r2y-12}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Train 0.615</text>')
    b.append(f'<circle cx="{px(1.015):.1f}" cy="{r2y}" r="6" fill="{CORAL}"/>')
    b.append(f'<text x="{px(1.015):.1f}" y="{r2y-12}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Test 1.015 ✓</text>')

    # Bottom Card: 4-Lever Playbook
    b.append(svg_card(12, 268, 696, 188,
                      "Four-Lever Tuning Playbook for GBDT / XGBoost",
                      "Unlike Random Forest, aggressive Boosting CAN overfit as M grows", CORAL))
    levers = [
        ("learning_rate (η)",  "0.03 – 0.08",  "Small step size",      "Shrinks each tree fix", NAVY),
        ("n_estimators",       "200 – 500",    "+ early stopping",     "Compensates small η",     CORAL),
        ("max_depth",          "3 – 6",        "Shallow trees",        "Caps interaction order",  NAVY),
        ("sub / colsample",    "0.7 – 0.9",    "Stochastic boosting",  "Decorrelates residuals",  CORAL),
    ]
    for i, (nm, rng, sub, note, col) in enumerate(levers):
        x = 28 + i * 168
        b.append(f'<rect x="{x}" y="336" width="158" height="104" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+79}" y="357" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{nm}</text>')
        b.append(f'<text x="{x+79}" y="382" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{INK}">{rng}</text>')
        b.append(f'<text x="{x+79}" y="405" text-anchor="middle" font-size="10.5" fill="{MUTED}">{sub}</text>')
        b.append(f'<text x="{x+79}" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">{note}</text>')
    return svg_wrap("\n".join(b))


def fig_12_extrapolation_cliff() -> str:
    b = []
    # Top Card: Acene Extrapolation Plot
    b.append(svg_card(12, 8, 696, 272,
                      "Acene Extrapolation Stress Test (Trained Only on Rings ≤ 3)",
                      "Trees cannot extrapolate beyond training leaf averages → flatline ceiling", CORAL))

    ox, oy, pw, ph = 84, 244, 586, 166
    def px(r): return ox + ((r - 0.6) / 4.8) * pw
    def py(ls): return oy - ((ls + 8.0) / 7.5) * ph

    # Shaded zones
    x_bound = px(3.4)
    b.append(f'<rect x="{ox}" y="{oy-ph}" width="{x_bound-ox:.1f}" height="{ph}" fill="{NAVY_TINT}" fill-opacity="0.32"/>')
    b.append(f'<rect x="{x_bound:.1f}" y="{oy-ph}" width="{ox+pw-x_bound:.1f}" height="{ph}" fill="{CORAL_TINT}" fill-opacity="0.60"/>')
    b.append(f'<line x1="{x_bound:.1f}" y1="{oy-ph}" x2="{x_bound:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{(ox+x_bound)/2:.1f}" y="{oy-ph+16}" text-anchor="middle" font-size="11" fill="{NAVY}">Training Zone (Rings ≤ 3)</text>')
    b.append(f'<text x="{(x_bound+ox+pw)/2:.1f}" y="{oy-ph+16}" text-anchor="middle" font-size="11" fill="{CORAL}">Extrapolation Zone (4–5*)</text>')

    # Axes & Grid
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for yv in [-7, -5, -3, -1]:
        yt = py(yv)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{yt+4:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{yv}</text>')

    acenes = [
        (1, -1.75, -1.89, "1 · Benz"),
        (2, -2.93, -4.17, "2 · Naph"),
        (3, -4.08, -5.79, "3 · Anth"),
        (4, -5.23, -6.04, "4 · Tetra*"),
        (5, -6.38, -7.25, "5 · Penta*"),
    ]
    for r, _, _, lbl in acenes:
        xt = px(r)
        b.append(f'<text x="{xt:.1f}" y="{oy+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK if r <= 3 else CORAL}">{lbl}</text>')

    # 1D Pure Leaf Ceiling dashed reference at -5.79
    y_ceil = py(-5.79)
    b.append(f'<line x1="{px(3):.1f}" y1="{y_ceil:.1f}" x2="{px(5.2):.1f}" y2="{y_ceil:.1f}" stroke="{CORAL_MID}" stroke-width="1.6" stroke-dasharray="3 3"/>')
    b.append(f'<text x="{px(4.3):.1f}" y="{y_ceil-6:.1f}" text-anchor="middle" font-size="10" fill="{CORAL}">Pure 1D leaf ceiling (−5.79)</text>')

    # Ridge & RF polylines
    r_pts = " ".join(f"{px(r):.1f},{py(vr):.1f}" for r, vr, _, _ in acenes)
    rf_pts = " ".join(f"{px(r):.1f},{py(vf):.1f}" for r, _, vf, _ in acenes)
    b.append(f'<polyline points="{r_pts}" fill="none" stroke="{NAVY}" stroke-width="2.0" stroke-dasharray="6 3"/>')
    b.append(f'<polyline points="{rf_pts}" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')
    for r, vr, vf, _ in acenes:
        b.append(f'<circle cx="{px(r):.1f}" cy="{py(vr):.1f}" r="4.5" fill="{WHITE}" stroke="{NAVY}" stroke-width="2"/>')
        b.append(f'<circle cx="{px(r):.1f}" cy="{py(vf):.1f}" r="4.5" fill="{CORAL}"/>')

    # Legend box in bottom-left
    b.append(f'<rect x="96" y="182" width="194" height="48" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="108" y1="198" x2="134" y2="198" stroke="{NAVY}" stroke-width="2" stroke-dasharray="4 2"/>')
    b.append(f'<text x="142" y="202" font-size="10.5" fill="{NAVY}">Ridge (linear trend)</text>')
    b.append(f'<line x1="108" y1="216" x2="134" y2="216" stroke="{CORAL}" stroke-width="2.2"/>')
    b.append(f'<text x="142" y="220" font-size="10.5" fill="{CORAL}">RF (17D leaf lookup)</text>')
    b.append(f'<text x="36" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{INK}" transform="rotate(-90 36 {oy-ph/2})">Pred logS</text>')

    # Bottom Card: 3 RDKit Acenes
    b.append(svg_card(12, 294, 696, 162, "Acene Homologous Series (RDKit Structures)", None, NAVY))
    b.append(rdkit_svg_group("c1ccccc1", 44, 344, 120, 74, bond_len=20, stroke_color=NAVY))
    b.append(f'<text x="104" y="438" text-anchor="middle" font-size="11" fill="{NAVY}">Benzene (1 ring · Train)</text>')
    b.append(f'<line x1="176" y1="382" x2="216" y2="382" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    b.append(rdkit_svg_group("c1ccc2cc3ccccc3cc2c1", 224, 344, 168, 74, bond_len=19, stroke_color=NAVY))
    b.append(f'<text x="308" y="438" text-anchor="middle" font-size="11" fill="{NAVY}">Anthracene (3 rings · Boundary)</text>')
    b.append(f'<line x1="402" y1="382" x2="452" y2="382" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="427" y="372" text-anchor="middle" font-size="10" fill="{CORAL}">Extrap</text>')

    b.append(rdkit_svg_group("c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", 460, 344, 224, 74, bond_len=17, stroke_color=CORAL))
    b.append(f'<text x="572" y="438" text-anchor="middle" font-size="11" fill="{CORAL}">Pentacene (5 rings · Out-of-Domain)</text>')
    return svg_wrap("\n".join(b))


def fig_13_feature_importance() -> str:
    b = []
    # Left Card: MDI vs Permutation Bar Chart
    b.append(svg_card(12, 8, 358, 448, "AqSolDB RF: MDI vs. Permutation",
                      "Collinear size descriptors dilute impurity (MDI)", NAVY))

    feats = [
        ("MolLogP",   0.318, 0.436),
        ("MolMR",     0.142, 0.054),
        ("LabuteASA", 0.090, 0.044),
        ("MolWt",     0.085, 0.045),
        ("TPSA",      0.064, 0.042),
        ("BertzCT",   0.053, 0.041),
    ]
    ox, max_w = 104, 198
    # Legend at top of plot
    b.append(f'<rect x="104" y="76" width="12" height="10" rx="2" fill="{NAVY_MID}"/>')
    b.append(f'<text x="122" y="85" font-size="11" fill="{NAVY}">Impurity (MDI)</text>')
    b.append(f'<rect x="220" y="76" width="12" height="10" rx="2" fill="{CORAL}"/>')
    b.append(f'<text x="238" y="85" font-size="11" fill="{CORAL}">Permutation</text>')

    for i, (fn, mdi_v, perm_v) in enumerate(feats):
        y = 108 + i * 54
        w_m = (mdi_v / 0.46) * max_w
        w_p = (perm_v / 0.46) * max_w
        b.append(f'<text x="{ox-8}" y="{y+21}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{fn}</text>')
        b.append(f'<rect x="{ox}" y="{y}" width="{w_m:.1f}" height="15" rx="3" fill="{NAVY_MID}" opacity="0.85"/>')
        b.append(f'<text x="{ox+w_m+6:.1f}" y="{y+12}" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{mdi_v:.3f}</text>')
        b.append(f'<rect x="{ox}" y="{y+18}" width="{w_p:.1f}" height="15" rx="3" fill="{CORAL}" opacity="0.85"/>')
        b.append(f'<text x="{ox+w_p+6:.1f}" y="{y+30}" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{perm_v:.3f}</text>')

    b.append(f'<text x="191" y="438" text-anchor="middle" font-size="11" fill="{MUTED}">Permutation exposes MolLogP (0.436) as true driver</text>')

    # Right Card: 3-Tier Attribution Ladder
    b.append(svg_card(386, 8, 322, 448, "3-Tier Attribution Ladder",
                      "From biased heuristics to signed physics", CORAL))
    tiers = [
        ("TIER 1 · IMPURITY (MDI)", "rf.feature_importances_", [
            "Fast, built-in training metric",
            "Splits credit across collinear",
            "pairs; NO + / − direction sign",
        ], NAVY_MID),
        ("TIER 2 · PERMUTATION", "permutation_importance()", [
            "Shuffles 1 feature on test/OOB",
            "MolLogP jumps 0.318 → 0.436",
            "Global score, still unsigned",
        ], NAVY),
        ("TIER 3 · SHAP (MODULE 05)", "TreeExplainer (Signed φ_j)", [
            "Exact per-molecule attribution",
            "Shows sign: +MolLogP → −logS",
            "Gold standard for papers",
        ], CORAL),
    ]
    for i, (tag, hd, lines, col) in enumerate(tiers):
        ty = 76 + i * 124
        b.append(f'<rect x="404" y="{ty}" width="286" height="108" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="418" y="{ty+20}" font-size="10.5" fill="{col}">{tag}</text>')
        b.append(f'<text x="418" y="{ty+38}" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{hd}</text>')
        b.append(f'<line x1="418" y1="{ty+46}" x2="676" y2="{ty+46}" stroke="{BORDER}" stroke-width="1"/>')
        for j, ln in enumerate(lines):
            b.append(f'<text x="418" y="{ty+64+j*17}" font-size="11" fill="{MUTED}">· {ln}</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 02D",
            "Decision Trees & Ensemble Learning",
            "CART Splits, Random Forests, Gradient Boosting (XGBoost) & The Extrapolation Cliff",
            "Companion Notebook: 02d_trees_and_ensembles.ipynb",
            "欢迎进入 02d 节《树模型与集成学习》。上一节 02c 我们用必须做特征缩放的 RBF-SVR 把溶解度误差降到了 1.054；这一节我们请出表格数据领域的统治者——决策树、随机森林与 XGBoost，不仅讲透“免费 OOB 验证”和“残差接力拟合”，更要揭开树模型无法外推的致命基因缺陷。",
            total
        ),
        roadmap_slide(
            "Lecture 02d Roadmap: Single Trees to Ensembles & Limits",
            [
                ("PART 01", "CART Trees", ["Greedy MSE / Gini splits", "Scale-invariant boxes", "max_depth overfitting", "AqSolDB N = 8,438"], NAVY),
                ("PART 02", "Random Forest", ["Double randomness", "Var = ρσ² + (1−ρ)σ²/M", "Free 36.8% OOB audit", "Ahneman Science 2018"], CORAL),
                ("PART 03", "Boosting & XGB", ["Residual = neg gradient", "Slow-cook lr + Ω(h)", "GBDT / XGB / LightGBM", "Lu Nat. Commun. 2018"], NAVY),
                ("PART 04", "Limits & XAI", ["Acene extrap cliff", "MDI vs. Perm / SHAP", "Model selection rules", "Bridge to 02e AD"], CORAL),
            ],
            "GOAL",
            "Master why tree ensembles dominate tabular interpolation yet flatten outside training bounds.",
            "本节共分四个部分：第一部分拆解单棵决策树如何贪心切分化学空间以及不剪枝的过拟合陷阱；第二部分讲解随机森林如何靠双重随机降低方差并白拿免费 OOB 体检；第三部分深入 GBDT、XGBoost 与直方图加速的残差接力机制；第四部分用并苯外推测试与特征归因对比划清树模型的科研使用边界。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Single Decision Trees (CART)",
            "Axis-aligned greedy splitting, scale invariance, and the depth overfitting trap",
            "Weighted MSE · Gini impurity · Zero StandardScaler · max_depth = 4 / 8 / None",
            PARTS,
            "第一部分先认识集成学习的最小积木——单棵 CART 决策树。它就像一位层层问诊做是非题的医生，而且天然免疫特征量纲差异。",
            3, total
        ),
        split_slide(
            "How CART Splits Chemical Space: MSE & Gini Impurity",
            fig_04_cart_splits(),
            code_panel(
                "02d · AqSolDB Setup & Depth-2 CART",
                '''# Clean single-component AqSolDB molecules
no_salt = ~df_raw["SMILES"].str.contains(r"\\.", na=False)
df = df_raw[no_salt].dropna(
    subset=feature_cols + ["Solubility"]
)
X, y = df[feature_cols].values, df["Solubility"].values
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# No StandardScaler needed for tree models!
dt2 = DecisionTreeRegressor(max_depth=2, random_state=42)
dt2.fit(X_train, y_train)''',
                '''Clean: 8438 | Train: 6750 | Test: 1688
Root: MolLogP <= 2.88 (MSE 5.36 -> 2.83)
Leaves: [-1.12, -2.45, -4.32, -6.96]''',
                badge="CELL 05", accent=NAVY
            ),
            "SCALE INVARIANT",
            "CART greedily minimizes weighted MSE (regression) or Gini impurity (classification) one threshold at a time—requiring zero feature scaling.",
            "在剔除含点号的盐类后，我们得到 8,438 个干净分子并切出 6,750 个训练样本。CART 树遍历 17 个描述符和所有候选阈值，发现第一刀切在 MolLogP 小于等于 2.88 最划算，加权 MSE 瞬间从 5.36 砍半到 2.83；分类任务则用基尼不纯度来衡量纯度。因为每一刀只和单一特征阈值比大小，树模型完全不需要 StandardScaler。",
            4, total
        ),
        split_slide(
            "Depth Overfitting & Scale Invariance: Why One Tree Fails",
            fig_05_depth_overfit(),
            code_panel(
                "02d · Pruning Depth Trade-Off",
                '''# Compare shallow, moderate, and unpruned trees
for depth in [4, 8, None]:
    dt = DecisionTreeRegressor(
        max_depth=depth, random_state=42
    ).fit(X_train, y_train)
    tr = root_mean_squared_error(
        y_train, dt.predict(X_train)
    )
    te = root_mean_squared_error(
        y_test, dt.predict(X_test)
    )
    print(f"depth={str(depth):4s} | "
          f"Train={tr:.3f} | Test={te:.3f}")''',
                '''depth=4    | Train=1.189 | Test=1.229
depth=8    | Train=0.927 | Test=1.207
depth=None | Train=0.065 | Test=1.418''',
                badge="CELL 05", accent=CORAL
            ),
            "HIGH VARIANCE",
            "An unpruned tree (max_depth=None) memorizes experimental noise down to Train RMSE 0.065 while Test RMSE degrades to 1.418.",
            "看这组真实实验对比：深度为 8 时测试集 RMSE 降到 1.207；但一旦把 max_depth 设为 None 放飞生长，决策树会把每一个带实验噪声的分子框进独立小格子里，训练集误差压到 0.065，测试集却暴涨到 1.418！单棵树方差极高、换批数据就变样，必须靠集成学习把几百棵树组合起来。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Bagging & Random Forests",
            "Decorrelating parallel trees via double randomness and free OOB validation",
            'Bootstrap (63.2%) · max_features="sqrt" · Var = ρσ² + (1−ρ)σ²/M · oob_score=True',
            PARTS,
            "第二部分请出化学表格数据里的默认王者——随机森林。它就像请 150 位视角各异的专家并行独立看病再取平均，既稳健又送你免费的袋外体检。",
            6, total
        ),
        split_slide(
            "Random Forest: Double Randomness & Free OOB Validation",
            fig_07_rf_bagging_oob(),
            code_panel(
                "02d · Random Forest + OOB Audit",
                '''rf = RandomForestRegressor(
    n_estimators=150,
    max_features="sqrt",   # ~4 of 17 features per split
    oob_score=True,        # free 36.8% OOB audit
    random_state=42,
    n_jobs=-1,
).fit(X_train, y_train)

pred = rf.predict(X_test)
rmse = root_mean_squared_error(y_test, pred)
r2 = r2_score(y_test, pred)
print(f"Test RMSE={rmse:.3f} | R2={r2:.3f}")
print(f"OOB R2={rf.oob_score_:.3f}")''',
                '''Test RMSE=1.015 | R2=0.811
OOB R2=0.817''',
                badge="CELL 07 / EX 02D-1", accent=NAVY
            ),
            "DECORRELATE TREES",
            "Bootstrap sampling leaves 36.8% OOB rows for free validation, while max_features='sqrt' lowers tree correlation ρ to slash ensemble variance.",
            "如果只用同一批特征训 150 棵树，树间相关系数 ρ 很高，方差方程第一项 ρσ² 根本消不掉！随机森林靠“双重随机”破局：每棵树只抽 63.2% 的样本，且每次切分只看根号 17 约 4 个随机特征，强行拉开树间差异。结果单树 1.418 的误差直接降到 1.015，没被抽中的 36.8% 袋外样本算出的 OOB R² 等于 0.817，和闭卷测试集 0.811 惊人吻合——正如 Science 2018 钯催化产率论文一样，随机森林就是最稳健的表格基线。",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Gradient Boosting (GBDT & XGBoost)",
            "Sequential residual fitting in function space and regularized slow-cooking",
            "F_m = F_{m−1} + η·h_m · Negative gradient = residual · Ω(h) = γT + ½λ‖w‖² · Hist/LightGBM",
            PARTS,
            "第三部分把并行投票换成串行接力改错：梯度提升树 GBDT、二阶正则化的 XGBoost，以及主打高速直方图分箱的 LightGBM 与 HistGBDT。",
            8, total
        ),
        split_slide(
            "Sequential Residual Fitting: GBDT, XGBoost & LightGBM",
            fig_09_boosting_residuals(),
            code_panel(
                "02d · RF vs GBDT vs XGBoost",
                '''from xgboost import XGBRegressor
# Fallback: HistGradientBoostingRegressor (LightGBM-style)

gb = GradientBoostingRegressor(
    n_estimators=200, learning_rate=0.08,
    max_depth=5, random_state=42
).fit(X_train, y_train)

xgb = XGBRegressor(
    n_estimators=250, learning_rate=0.06,
    max_depth=6, subsample=0.8, random_state=42, n_jobs=-1
).fit(X_train, y_train)''',
                '''Random Forest | RMSE = 1.015 | R² = 0.811
GBDT (200)    | RMSE = 1.047 | R² = 0.799
XGBoost (250) | RMSE = 1.029 | R² = 0.806''',
                badge="CELL 07", accent=CORAL
            ),
            "RESIDUAL GRADIENT",
            "Each boosting tree fits the negative MSE gradient (the residual y − F_{m−1}); XGBoost adds 2nd-order splits and Ω(h), while LightGBM/HistGBDT bin features for speed.",
            "看上面负 3.30 分子的三轮手算接力：第一棵树猜负 2.80，第二棵树专攻残差负 0.50，第三棵树继续修补负 0.10。数学上，平方损失对预测值的负梯度恰好就是残差，所以“拟合残差”本质就是在函数空间做梯度下降！XGBoost 进一步加入二阶导数和叶子正则项，把误差刷到 1.029；数据量更大时，LightGBM 和 sklearn 的 HistGBDT 用 256 桶直方图分箱大幅提速。Lu 等人在 2018 年正是靠 GBRT 从五千多种无铅钙钛矿中精准筛出了 6 个 DFT 验证的黑马材料。",
            9, total
        ),
        split_slide(
            "Boosting Hyperparameters: Low Learning Rate + Shallow Depth",
            fig_10_boosting_hyperparams(),
            code_panel(
                "02d-2 · Aggressive vs Regularized XGB",
                '''xgb_over = XGBRegressor(
    n_estimators=300, learning_rate=0.40,
    max_depth=10, random_state=42, n_jobs=-1
).fit(X_train, y_train)

xgb_good = XGBRegressor(
    n_estimators=300, learning_rate=0.05, max_depth=6,
    subsample=0.8, colsample_bytree=0.8,
    random_state=42, n_jobs=-1
).fit(X_train, y_train)''',
                '''Aggressive (lr=0.40, d=10) | Train=0.069 | Test=1.107
Regularized(lr=0.05, d=6 ) | Train=0.615 | Test=1.015''',
                badge="EX 02D-2", accent=NAVY
            ),
            "SLOW-COOKING RULE",
            "Unlike Random Forest, aggressive Boosting overfits fast—pair a small learning_rate (0.03–0.08) with shallow trees (depth 3–6) and subsampling.",
            "很多同学误以为集成模型都不会过拟合，其实只有随机森林近似如此！因为 Boosting 每一轮都在死磕上一轮的错题，如果你把学习率设成 0.40、树深放飞到 10，它会把训练集死记硬背成 0.069，测试集反而恶化到 1.107。只有用“小学习率 0.05 + 浅树深 6 + 行列 0.8 随机抽样”慢火精炖，才能把 XGBoost 的测试误差压到 1.015，与随机森林打平甚至反超。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "Extrapolation Cliff & Attribution",
            "Why tree ensembles plateau outside training bounds and how to interpret features",
            "Leaf average bounds · Acene 1–5 stress test · RDKit structures · MDI vs. Permutation / SHAP",
            PARTS,
            "第四部分揭示所有树模型的共性死穴与可解释性陷阱：第一，出了训练集数值边界为什么会失真截断？第二，看特征重要性时为什么不能只信默认输出？",
            11, total
        ),
        split_slide(
            "The Extrapolation Cliff: Acene Homologous Stress Test",
            fig_12_extrapolation_cliff(),
            code_panel(
                "02d · Acene Extrapolation Stress Test",
                '''small = df["NumAromaticRings"] <= 3
X_sm, y_sm = X[small], y[small]

ridge = make_pipeline(
    StandardScaler(), Ridge(alpha=50.0)
).fit(X_sm, y_sm)
rf_ex = RandomForestRegressor(
    n_estimators=120, random_state=42, n_jobs=-1
).fit(X_sm, y_sm)
# Predict 1..5 ring acenes (Benzene -> Pentacene)''',
                '''Benzene (1)    | Ridge -1.75 | RF -1.89
Anthracene (3) | Ridge -4.08 | RF -5.79
Tetracene (4*) | Ridge -5.23 | RF -6.04
Pentacene (5*) | Ridge -6.38 | RF -7.25''',
                badge="CELL 09", accent=CORAL
            ),
            "INTERPOLATION ONLY",
            "Tree leaves only average training targets and cannot extrapolate monotonic physics outside training split thresholds—use linear/physical baselines or GP (Mod 04).",
            "这一页揭示材料 AI 论文里最致命的认知盲区：决策树每片叶子输出的只是训练样本均值，预测值永远被锁死在训练集极值之间，在单变量外推边界外只能画出一道水平死线！在这个 17 维并苯压力测试里，即使训练集中还有非并苯的长链疏水分子让 RF 降到负 7.25，一旦遇到真正超越训练集尺度或物理规律的新同系物，树模型依然不会像 Ridge 那样延续线性物理趋势。记住黄金法则：内插选树模型，外推请结合物理基模型或高斯过程（第 04 章）。",
            12, total
        ),
        split_slide(
            "Feature Importance Pitfalls: Impurity vs. Permutation & SHAP",
            fig_13_feature_importance(),
            code_panel(
                "02d · Impurity vs Permutation Check",
                '''from sklearn.inspection import permutation_importance

mdi = pd.Series(
    rf.feature_importances_, index=feature_cols
)
perm = permutation_importance(
    rf, X_test, y_test, n_repeats=5,
    random_state=42, n_jobs=-1
)
perm_s = pd.Series(
    perm.importances_mean, index=feature_cols
)
print("MDI :", mdi.nlargest(3).round(3).to_dict())
print("Perm:", perm_s.nlargest(3).round(3).to_dict())''',
                '''MDI : MolLogP=0.318, MolMR=0.142, LabuteASA=0.090
Perm: MolLogP=0.436, MolMR=0.054, MolWt=0.045''',
                badge="DIAGNOSTIC", accent=NAVY
            ),
            "HONEST XAI",
            "Default impurity importance (MDI) splits credit across collinear descriptors and lacks direction signs—check permutation importance and use SHAP (Module 05).",
            "在论文里解释树模型时，千万别只画一张默认的 feature_importances_ 柱状图就交差！实测发现，因为 MolMR、LabuteASA 和分子量高度共线，默认 MDI 不纯度重要性会把权重拆散，让 MolLogP 只有 0.318；一旦换成置换重要性 Permutation，随机打乱特征看测试误差涨了多少，MolLogP 立刻凸显到 0.436，真正主导水溶解度的物理核心一目了然。如果还想知道每个分子具体是推高还是拉低溶解度，我们将在第 05 章用 SHAP 彻底打通。",
            13, total
        ),
        summary_slide(
            "Summary: Tree Ensembles & Bridge to Validation (02e)",
            [
                ("01 · CART TREES", "Greedy Splits", ["Weighted MSE / Gini splits", "Zero StandardScaler needed", "Unpruned depth overfits"], NAVY),
                ("02 · RANDOM FOREST", "Bagging + OOB", ["Bootstrap + sqrt cuts ρ", "Free 36.8% OOB (R² 0.817)", "Test RMSE = 1.015 (0.811)"], CORAL),
                ("03 · BOOSTING", "Residual Relay", ["Fits negative MSE gradient", "Small lr + shallow + Ω(h)", "Tuned XGB reaches 1.015"], NAVY),
                ("04 · LIMITS & XAI", "Know Boundaries", ["Leaf averages can't extrap", "MDI diluted by collinearity", "Use Perm & SHAP (Mod 05)"], CORAL),
            ],
            "NEXT LECTURE · 02E",
            "02e_pipelines_validation_and_ad.ipynb — Leak-Free ColumnTransformer + Pipeline, 5-Fold & GroupKFold, and 5-NN Applicability Domain",
            "PRACTICE",
            "Complete Exercises 02d-1 (OOB check) and 02d-2 (XGBoost lr/depth tuning) before advancing to 02e.",
            "总结 02d 全课四大要点：单棵树免缩放但易过拟合；随机森林靠双重随机稳定降方差并白拿 OOB 评分；GBDT 与 XGBoost 靠小步长拟合残差冲刺高精度；但所有树模型都天生无法外推，且解释特征时要用置换重要性或 SHAP 避开共线性陷阱。请完成 02d-1 与 02d-2 练习，下一节 02e 我们进入科研防坑工程！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "02d · Decision Trees & Ensemble Learning — AI for Materials Science",
        "Slide Overview · 02d Trees & Ensembles",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
