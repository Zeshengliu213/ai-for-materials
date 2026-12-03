#!/usr/bin/env python3
"""Build 07b · Deep Training Dynamics & Uncertainty Slide Deck (oe-course-slides style)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Backprop & Parity"),
    (2, "02 · Vanishing Grads"),
    (3, "03 · Init, BN & Adam"),
    (4, "04 · UQ & OOD Alert"),
]


# ── BESPOKE VECTOR FIGURES FOR 07B ───────────────────────────────────────────

def fig_04_backprop_flow() -> str:
    b = []
    # Top card: Forward cache -> Backward chain rule
    b.append(svg_card(12, 8, 696, 266, "2-Layer Tanh Backpropagation: Forward Cache &amp; Reverse Error Flow",
                      "Forward saves Z₁, H; backward propagates δ⁽²⁾ → δ⁽¹⁾ in one reverse sweep", NAVY))
    # Forward boxes (top row)
    fboxes = [
        (30,  "X",     "(16, 5)",  BORDER, INK),
        (158, "Z₁, H", "cached!",  NAVY,   NAVY),
        (310, "ŷ",     "(16, 1)",  BORDER, INK),
        (454, "Loss L","1.078643", CORAL,  CORAL),
    ]
    for fx, t1, t2, sc, tc in fboxes:
        b.append(f'<rect x="{fx}" y="82" width="102" height="54" rx="7" fill="{WHITE}" stroke="{sc}" stroke-width="1.3"/>')
        b.append(f'<text x="{fx+51}" y="106" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{tc}">{t1}</text>')
        b.append(f'<text x="{fx+51}" y="124" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
    for x1, x2 in [(134, 154), (262, 306), (414, 450)]:
        b.append(f'<line x1="{x1}" y1="109" x2="{x2}" y2="109" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    # Backward boxes (bottom row inside top card)
    b.append(f'<rect x="446" y="180" width="240" height="72" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="566" y="204" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">δ⁽²⁾ = (ŷ − y) / N</text>')
    b.append(f'<text x="566" y="226" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">dW₂ = Hᵀ δ⁽²⁾</text>')
    b.append(f'<text x="566" y="244" text-anchor="middle" font-size="10.5" fill="{MUTED}">db₂ = sum(δ⁽²⁾)</text>')

    b.append(f'<rect x="148" y="180" width="268" height="72" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="282" y="204" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">δ⁽¹⁾ = (δ⁽²⁾W₂ᵀ) ⊙ (1 − H²)</text>')
    b.append(f'<text x="282" y="226" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">dW₁ = Xᵀ δ⁽¹⁾</text>')
    b.append(f'<text x="282" y="244" text-anchor="middle" font-size="10.5" fill="{MUTED}">reuses cached H!</text>')

    b.append(f'<line x1="505" y1="138" x2="505" y2="175" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<line x1="444" y1="216" x2="420" y2="216" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<line x1="209" y1="138" x2="209" y2="175" stroke="{NAVY}" stroke-width="1.3" stroke-dasharray="3 2" marker-end="url(#aNavy)"/>')

    # Bottom card: Complexity comparison
    b.append(svg_card(12, 290, 696, 166, "Why Backprop Scales to Billions of Parameters", None, CORAL))
    b.append(f'<rect x="34" y="348" width="314" height="90" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="374" text-anchor="middle" font-size="12.5" fill="{CORAL}">Numerical Finite Differences</text>')
    b.append(f'<text x="191" y="398" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">O(P) forward passes</text>')
    b.append(f'<text x="191" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">1M weights → 1,000,000× slower</text>')

    b.append(f'<rect x="372" y="348" width="314" height="90" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="529" y="374" text-anchor="middle" font-size="12.5" fill="{NAVY}">Reverse-Mode Backpropagation</text>')
    b.append(f'<text x="529" y="398" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">1 forward + 1 backward = O(1)</text>')
    b.append(f'<text x="529" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">Exact gradients for ALL weights at once</text>')
    return svg_wrap("\n".join(b))


def fig_05_autograd_parity() -> str:
    b = []
    # Top card: Log10 max abs diff bar chart with 1e-12 threshold
    b.append(svg_card(12, 8, 696, 258, "NumPy Manual Backprop vs. PyTorch Autograd (Cell 11 Parity)",
                      "log10(max |Δ|) across all 4 parameter tensors — machine epsilon precision", NAVY))
    ox, oy, pw = 120, 74, 540
    # x-axis from -18 to -10
    def x_of(logv): return ox + ((logv - (-18.0)) / 8.0) * pw
    # 1e-12 threshold line
    x12 = x_of(-12.0)
    b.append(f'<line x1="{x12:.1f}" y1="{oy}" x2="{x12:.1f}" y2="{oy+154}" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{x12:.1f}" y="{oy-6}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">1e-12 tolerance</text>')

    bars = [
        ("dW1", -15.95, "1.11e-16"),
        ("db1", -15.86, "1.39e-16"),
        ("dW2", -15.65, "2.22e-16"),
        ("db2", -16.26, "5.55e-17"),
    ]
    for i, (nm, lv, txt) in enumerate(bars):
        y = oy + 12 + i * 35
        bx = x_of(lv)
        bw = max(bx - ox, 24.0)
        b.append(f'<text x="{ox-12}" y="{y+18}" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="{ox}" y="{y+2}" width="{bw:.1f}" height="22" rx="4" fill="{NAVY}" opacity="0.85"/>')
        b.append(f'<text x="{ox+bw+10:.1f}" y="{y+18}" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">{txt}</text>')

    b.append(f'<line x1="{ox}" y1="{oy+154}" x2="{ox+pw}" y2="{oy+154}" stroke="{INK}" stroke-width="1.2"/>')
    for tick in [-18, -16, -14, -12, -10]:
        tx = x_of(tick)
        b.append(f'<text x="{tx:.1f}" y="{oy+172}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">1e{tick}</text>')

    # Bottom card: Plug-and-play local derivative sigma'(z)
    b.append(svg_card(12, 282, 696, 174, "Modular Chain Rule: Swap Only Local Derivative σ'(z)", None, CORAL))
    derivs = [
        ("Tanh", "1 − tanh²(z)", "1.11e-16 (float64)", NAVY),
        ("LeakyReLU (07b-1)", "1 (z&gt;0) else α", "2.980e-08 (float32)", CORAL),
        ("SiLU / Swish", "σ(z) + z·σ(z)(1−σ(z))", "C^∞ smooth forces", NAVY),
    ]
    for i, (act, eq, note, col) in enumerate(derivs):
        x = 28 + i * 224
        b.append(f'<rect x="{x}" y="340" width="212" height="98" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+106}" y="366" text-anchor="middle" font-size="12.5" fill="{col}">{act}</text>')
        b.append(f'<text x="{x+106}" y="394" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{eq}</text>')
        b.append(f'<text x="{x+106}" y="422" text-anchor="middle" font-size="10.5" fill="{MUTED}">{note}</text>')
    return svg_wrap("\n".join(b))


def fig_07_8layer_activations() -> str:
    b = []
    # Top card: 8-layer probe Layer 1 gradient norm
    b.append(svg_card(12, 8, 696, 280, "8-Layer Deep Probe: Layer-1 Gradient Norm ‖∇W⁽¹⁾‖ (Cell 19)",
                      "Sigmoid vanishes by 7,300× (6.75e-06 vs L8 4.93e-02); ReLU/GELU/SiLU stay O(1)", NAVY))
    rows = [
        ("Sigmoid (Xavier)", 6.75e-6, "6.75e-06", 20.0, CORAL),
        ("Tanh (Xavier)",    0.234,   "2.34e-01", 110.0, NAVY_MID),
        ("SiLU (Kaiming)",   0.329,   "3.29e-01", 155.0, NAVY_MID),
        ("GELU (Kaiming)",   0.794,   "7.94e-01", 285.0, NAVY),
        ("ReLU (Kaiming)",   1.050,   "1.05e+00", 355.0, NAVY),
    ]
    for i, (nm, _, txt, bw, col) in enumerate(rows):
        y = 78 + i * 39
        b.append(f'<text x="196" y="{y+18}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="208" y="{y+2}" width="{bw:.1f}" height="22" rx="4" fill="{col}" opacity="0.86"/>')
        b.append(f'<text x="{218+bw:.1f}" y="{y+18}" font-size="12" font-family="Consolas, monospace" fill="{col}">{txt}</text>')

    # Bottom card: Jacobian product explanation
    b.append(svg_card(12, 304, 696, 152, "Why Sigmoid Collapses Exponentially with Depth", None, CORAL))
    b.append(f'<rect x="34" y="362" width="380" height="74" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="224" y="390" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">∂L/∂W⁽¹⁾ ∝ ∏ₗ₌₂⁸ σ\'(z⁽ˡ⁾) · W⁽ˡ⁾</text>')
    b.append(f'<text x="224" y="416" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">max σ\'_sigmoid(z) = 0.25 → 0.25⁸ = 1.53e-05</text>')

    b.append(f'<rect x="434" y="362" width="252" height="74" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="560" y="388" text-anchor="middle" font-size="12" fill="{NAVY}">ReLU / SiLU / GELU</text>')
    b.append(f'<text x="560" y="414" text-anchor="middle" font-size="11" fill="{INK}">σ\'(z) ≈ 1 on positive half →</text>')
    b.append(f'<text x="560" y="430" text-anchor="middle" font-size="11" fill="{NAVY}">O(1) gradient highway</text>')
    return svg_wrap("\n".join(b))


def fig_08_mlip_smooth_forces() -> str:
    b = []
    # Top-left: ReLU kinked forces
    b.append(svg_card(12, 8, 340, 266, "ReLU in MLIPs: Kinked Forces!", "Piecewise-linear E(r) → discontinuous F", CORAL))
    b.append(f'<line x1="56" y1="216" x2="314" y2="216" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="56" y1="216" x2="56" y2="86" stroke="{INK}" stroke-width="1.1"/>')
    # Step discontinuity in force F = -dE/dr
    b.append(f'<polyline points="74,196 176,196 176,116 296,116" fill="none" stroke="{CORAL}" stroke-width="2.4"/>')
    b.append(f'<circle cx="176" cy="156" r="14" fill="none" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="3 2"/>')
    b.append(f'<text x="182" y="244" text-anchor="middle" font-size="11.5" fill="{CORAL}">Step jump in F = −∇E; Hessian = 0!</text>')

    # Top-right: SiLU / GELU smooth forces
    b.append(svg_card(368, 8, 340, 266, "SiLU / GELU: C^∞ Smooth Forces", "Preferred by MACE &amp; NequIP potentials", NAVY))
    b.append(f'<line x1="412" y1="216" x2="670" y2="216" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="412" y1="216" x2="412" y2="86" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<path d="M 430 198 C 495 198, 520 116, 652 116" fill="none" stroke="{NAVY}" stroke-width="2.5"/>')
    b.append(f'<text x="538" y="244" text-anchor="middle" font-size="11.5" fill="{NAVY}">Continuous forces conserve MD energy</text>')

    # Bottom card: Debunking the 10x LR illusion (07b-2)
    b.append(svg_card(12, 290, 696, 166, "Counterexample Myth: Can 10× Higher Learning Rate Rescue Sigmoid?", None, CORAL))
    b.append(f'<rect x="34" y="348" width="314" height="88" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="374" text-anchor="middle" font-size="12" fill="{CORAL}">Layer 8 Gradient = 4.93e-02 (O(1))</text>')
    b.append(f'<text x="191" y="398" text-anchor="middle" font-size="11.5" fill="{INK}">10× global LR explodes top layers</text>')
    b.append(f'<text x="191" y="420" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">→ weights diverge to NaN!</text>')

    b.append(f'<rect x="372" y="348" width="314" height="88" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="529" y="374" text-anchor="middle" font-size="12" fill="{NAVY}">Layer 1 Gradient = 6.75e-06</text>')
    b.append(f'<text x="529" y="398" text-anchor="middle" font-size="11.5" fill="{INK}">10 × 6.75e-06 is STILL dead (6.75e-05)</text>')
    b.append(f'<text x="529" y="420" text-anchor="middle" font-size="11.5" fill="{NAVY}">Fix architecture/init, never brute LR</text>')
    return svg_wrap("\n".join(b))


def fig_10_init_and_bn() -> str:
    b = []
    # Top card: 8-layer ReLU init stability table (Cell 23)
    b.append(svg_card(12, 8, 696, 250, "8-Layer ReLU Variance Stability Probe (Cell 23)",
                      "Wrong init collapses to 0 or explodes to 13,243; Kaiming &amp; BN lock O(1)", NAVY))
    rows = [
        ("Naive Small (std=0.05)", "0.0000",     "1.27e-04", CORAL, "Signal dies!"),
        ("Naive Large (std=0.60)", "13243.6367", "4.32e+07", CORAL, "Overflow explosion!"),
        ("Kaiming He (2 / n_in)",  "0.7520",     "1.05e+00", NAVY,  "Healthy O(1) flow"),
        ("Kaiming + BatchNorm",    "0.5961",     "2.38e+00", NAVY,  "Normalized every layer"),
        ("Kaiming + ResSkip",      "1.4155",     "4.24e-01", NAVY_MID, "Stable skip flow"),
    ]
    for i, (nm, std_s, grd_s, col, note) in enumerate(rows):
        y = 74 + i * 35
        b.append(f'<rect x="28" y="{y}" width="664" height="29" rx="5" fill="{WHITE}" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="40" y="{y+19}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{nm}</text>')
        b.append(f'<text x="348" y="{y+19}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">L8 std={std_s}</text>')
        b.append(f'<text x="500" y="{y+19}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{col}">L1 grad={grd_s}</text>')
        b.append(f'<text x="680" y="{y+19}" text-anchor="end" font-size="11" fill="{MUTED}">{note}</text>')

    # Bottom-left: Kaiming formula
    b.append(svg_card(12, 274, 300, 182, "Kaiming He Formula", "ReLU zeros out negative half", NAVY))
    b.append(f'<text x="162" y="354" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">Var(W) = 2 / n_in</text>')
    b.append(f'<text x="162" y="388" text-anchor="middle" font-size="11.5" fill="{INK}">Factor 2 compensates ReLU</text>')
    b.append(f'<text x="162" y="410" text-anchor="middle" font-size="11.5" fill="{MUTED}">dropping 50% variance per layer</text>')

    # Bottom-right: BatchNorm eval() vs train() trap (Cell 26)
    b.append(svg_card(328, 274, 380, 182, "BatchNorm Trap: train() vs eval()", "Cell 26 live failure test", CORAL))
    b.append(f'<text x="346" y="346" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">train(), B=1 → ValueError crash!</text>')
    b.append(f'<text x="346" y="374" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">train(), B=2 → -0.6905 vs -0.2911</text>')
    b.append(f'<text x="346" y="402" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">eval()       → -0.4797 (exact match!)</text>')
    b.append(f'<text x="346" y="430" font-size="11" fill="{MUTED}">Always call model.eval() at inference</text>')
    return svg_wrap("\n".join(b))


def fig_11_ravine_adam() -> str:
    b = []
    # Top card: Elliptical ravine contour & paths
    b.append(svg_card(12, 8, 696, 274, "Ill-Conditioned Ravine (κ = 50): L(w) = 0.5 w₁² + 25 w₂²",
                      "Start (4.0, 1.5) · 60 steps · Adam scales per-parameter step sizes automatically", NAVY))
    # Contours centered at (360, 176)
    cx, cy = 360, 176
    for rx, ry in [(250, 72), (185, 52), (120, 34), (60, 17)]:
        b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{NAVY}"/>')
    b.append(f'<text x="{cx}" y="{cy+18}" text-anchor="middle" font-size="10.5" fill="{NAVY}">optimum (0, 0)</text>')

    # SGD zig-zag path (coral dashed)
    b.append(f'<polyline points="605,112 570,224 535,126 500,214 465,144 435,196 410,176" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>')
    b.append(f'<circle cx="410" cy="176" r="4.5" fill="{CORAL}"/>')
    b.append(f'<text x="530" y="96" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">SGD zig-zag (Loss 0.119485)</text>')

    # Adam smooth path (navy solid)
    b.append(f'<path d="M 605 112 Q 520 176 364 178" fill="none" stroke="{NAVY}" stroke-width="2.6"/>')
    b.append(f'<text x="485" y="256" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Adam smooth valley glide (Loss 0.069898)</text>')

    # Bottom card: Adam rules + Gradient Clipping
    b.append(svg_card(12, 298, 696, 158, "Optimizer &amp; Gradient Clipping Safeguards (Cell 30)", None, CORAL))
    b.append(f'<rect x="32" y="354" width="320" height="84" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="192" y="378" text-anchor="middle" font-size="12" fill="{NAVY}">Adam = Momentum + Adaptive Step</text>')
    b.append(f'<text x="192" y="400" text-anchor="middle" font-size="11" fill="{INK}">m_t accelerates flat w₁ axis;</text>')
    b.append(f'<text x="192" y="420" text-anchor="middle" font-size="11" fill="{INK}">1/√v_t damps steep w₂ oscillations</text>')

    b.append(f'<rect x="372" y="354" width="316" height="84" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="530" y="378" text-anchor="middle" font-size="12" fill="{CORAL}">clip_grad_norm_(max_norm=2.0)</text>')
    b.append(f'<text x="530" y="402" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">raw norm 141.42 → 2.00</text>')
    b.append(f'<text x="530" y="422" text-anchor="middle" font-size="11" fill="{MUTED}">Prevents outlier-batch NaN spikes</text>')
    return svg_wrap("\n".join(b))


def fig_13_reg_mc_safety() -> str:
    b = []
    # Top-left: Overfitting vs Double Descent
    b.append(svg_card(12, 8, 340, 266, "Regularization &amp; Double Descent", "No-Reg scissors 0.165 vs Reg -0.036", NAVY))
    b.append(f'<line x1="50" y1="212" x2="318" y2="212" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="50" y1="212" x2="50" y2="86" stroke="{INK}" stroke-width="1.1"/>')
    # Double descent curve
    b.append(f'<path d="M 66 196 Q 112 192 146 150 Q 170 96 192 126 Q 230 184 304 196" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')
    b.append(f'<line x1="172" y1="90" x2="172" y2="212" stroke="{CORAL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="172" y="232" text-anchor="middle" font-size="10.5" fill="{CORAL}">interpolation threshold</text>')
    b.append(f'<text x="255" y="138" text-anchor="middle" font-size="10.5" fill="{NAVY}">AdamW second descent</text>')
    b.append(f'<text x="182" y="254" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">No-Reg 1.054/1.218 | Reg 1.317/1.281</text>')

    # Top-right: MC Dropout T=40 stochastic ensemble
    b.append(svg_card(368, 8, 340, 266, "MC Dropout Uncertainty (T = 40)", "Epistemic spread σ̂ flags unfamiliar mols", CORAL))
    b.append(f'<rect x="394" y="84" width="84" height="44" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="436" y="110" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">x_test</text>')
    for dy, lbl in [(0, "mask 1 → ŷ₁"), (36, "mask 2 → ŷ₂"), (72, "mask T → ŷ_T")]:
        b.append(f'<line x1="480" y1="106" x2="528" y2="{94+dy}" stroke="{CORAL}" stroke-width="1.2" marker-end="url(#aCoral)"/>')
        b.append(f'<rect x="534" y="{78+dy}" width="144" height="28" rx="5" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
        b.append(f'<text x="606" y="{96+dy}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
    b.append(f'<text x="538" y="218" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">μ̂ = mean(ŷ),  σ̂ = std(ŷ)</text>')
    b.append(f'<text x="538" y="242" text-anchor="middle" font-size="11" fill="{MUTED}">40 stochastic passes, zero extra models</text>')

    # Bottom card: BN-safe MC Dropout rule
    b.append(svg_card(12, 290, 696, 166, "Critical Safety Guard (07d Ex 5): Never Call model.train() Globally with BatchNorm!", None, CORAL))
    b.append(f'<rect x="32" y="348" width="290" height="88" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="177" y="378" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">✗ model.train() + B=1</text>')
    b.append(f'<text x="177" y="404" text-anchor="middle" font-size="11.5" fill="{INK}">Crashes BatchNorm or leaks</text>')
    b.append(f'<text x="177" y="422" text-anchor="middle" font-size="11.5" fill="{INK}">neighbor batch statistics</text>')

    b.append(f'<rect x="342" y="348" width="346" height="88" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="515" y="378" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">✓ model.eval() + Dropout.train()</text>')
    b.append(f'<text x="515" y="404" text-anchor="middle" font-size="11.5" fill="{INK}">Freeze all BatchNorm layers; toggle</text>')
    b.append(f'<text x="515" y="422" text-anchor="middle" font-size="11.5" fill="{NAVY}">only isinstance(m, nn.Dropout) on</text>')
    return svg_wrap("\n".join(b))


def fig_14_aqsoldb_uq() -> str:
    b = []
    # Top card: AqSolDB ID selective prediction & OOD jump
    b.append(svg_card(12, 8, 696, 266, "AqSolDB UQ Calibration: Train MW ≤ 500 Da → OOD Probe MW &gt; 650 Da",
                      "Verified Cell 37 outputs: selective filtering cuts MAE &amp; OOD σ̂ spikes 4.9×–8.0×", NAVY))
    rows = [
        ("MC Top-50% Confident",   0.744, "MAE = 0.744",       "Lowest σ̂ subset", NAVY),
        ("MC 100% In-Dist (ID)",   0.878, "MAE = 0.878",       "ID σ̂ = 0.289",   NAVY_MID),
        ("MC Bot-20% Uncertain",   1.072, "MAE = 1.072",       "Highest ID error", CORAL_MID),
        ("OOD Probe (MW &gt; 650)", 1.413, "OOD σ̂ = 1.413",     "4.9× jump! MAE=6.231", CORAL),
    ]
    for i, (lbl, val, txt, note, col) in enumerate(rows):
        y = 78 + i * 44
        bw = (val / 1.6) * 240
        b.append(f'<text x="206" y="{y+18}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="218" y="{y+2}" width="{bw:.1f}" height="22" rx="4" fill="{col}" opacity="0.86"/>')
        b.append(f'<text x="{228+bw:.1f}" y="{y+18}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{txt} · {note}</text>')

    # Bottom card: Deep Ensemble + Active Learning Loop
    b.append(svg_card(12, 290, 696, 166, "Deep Ensemble (M = 5) &amp; Closed-Loop Screening Gate", None, CORAL))
    b.append(f'<rect x="34" y="348" width="296" height="90" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="374" text-anchor="middle" font-size="12" fill="{NAVY}">Deep Ensemble (M = 5 seeds)</text>')
    b.append(f'<text x="182" y="398" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">ID MAE=0.896 | ID σ̂=0.067</text>')
    b.append(f'<text x="182" y="420" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">OOD σ̂ = 0.539 (8.0× alert!)</text>')

    b.append(f'<rect x="350" y="348" width="336" height="90" rx="8" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="518" y="374" text-anchor="middle" font-size="12" fill="{NAVY}">Materials Screening Decision Gate</text>')
    b.append(f'<text x="518" y="398" text-anchor="middle" font-size="11.5" fill="{INK}">Low σ̂ → Accept high-throughput ML</text>')
    b.append(f'<text x="518" y="420" text-anchor="middle" font-size="11.5" fill="{CORAL}">High σ̂ → Flag OOD → DFT / Wet Lab</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 07B",
            "Deep Training Dynamics & Uncertainty",
            "Manual Backprop Parity, Gradient Pathology, Kaiming/BN/Adam & MC Dropout OOD",
            "Companion Notebook: 07b_deep_training_dynamics_and_uncertainty.ipynb",
            "大家好，欢迎回到《材料科学中的人工智能》第七章第二节 07b：深层网络训练动力学与不确定性量化。今天我们打开自动微分黑箱，从手推链式法则、8 层梯度消失、Kaiming/BatchNorm/Adam 三大稳定器，一直走到 MC Dropout 与 Deep Ensemble 分布外预警。",
            total
        ),
        roadmap_slide(
            "Lecture 07b Roadmap: Trainable & Trustworthy Deep Nets",
            [
                ("PART 01", "Backprop Parity", ["Forward cache (Z₁, H)", "6-line NumPy chain rule", "O(1) pass for all weights", "1e-16 autograd parity"], NAVY),
                ("PART 02", "Vanishing Grads", ["8-layer Jacobian product", "Sigmoid collapses 7,300×", "ReLU / SiLU / GELU O(1)", "Smooth forces for MLIPs"], CORAL),
                ("PART 03", "Stabilizers", ["Naive 0.05/0.60 fail", "Kaiming: Var = 2/n_in", "BN eval() vs B=1 crash", "Adam & clip_grad_norm_"], NAVY),
                ("PART 04", "UQ & OOD Alert", ["WeightDecay & EarlyStop", "Double descent intuition", "BN-safe MC Dropout (T=40)", "AqSolDB ID/OOD alert"], CORAL),
            ],
            "GOAL",
            "Build deep neural networks that train reliably at depth and honestly flag out-of-distribution molecules before silent extrapolation.",
            "07b 节分四部分：第一部分手写 6 行 NumPy 反向传播与 PyTorch 对拍到 1e-16；第二部分探测 8 层网络揭示 Sigmoid 梯度消失与原子势偏好 SiLU/GELU 的物理原因；第三部分配齐 Kaiming 初始化、BatchNorm 与 Adam 梯度裁剪；第四部分实战安全版 MC Dropout 与 Deep Ensemble 分布外报警。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Backpropagation & The Chain Rule",
            "Caching forward activations to compute all gradients in O(1) reverse pass",
            "Z₁, H cache · δ⁽²⁾ → δ⁽¹⁾ · dW₁ = Xᵀδ⁽¹⁾ · 1e-16 autograd parity",
            PARTS,
            "第一部分揭开反向传播的面纱：它不是黑魔法，而是微积分链式法则结合空间换时间的前向激活缓存。",
            3, total
        ),
        split_slide(
            "Inside backward(): Forward Cache & 4 Core Equations",
            fig_04_backprop_flow(),
            code_panel(
                "07b · 6-Line NumPy Backpropagation",
                '''# Forward pass (cache Z1, H)
Z1 = X_bp @ W1 + b1
H = np.tanh(Z1)
y_hat = H @ W2 + b2
loss_np = 0.5 * np.mean((y_hat - y_bp) ** 2)

# Reverse chain rule
d_yhat = (y_hat - y_bp) / N
dW2_np = H.T @ d_yhat
db2_np = d_yhat.sum(axis=0, keepdims=True)
dZ1 = (d_yhat @ W2.T) * (1.0 - H ** 2)
dW1_np = X_bp.T @ dZ1
db1_np = dZ1.sum(axis=0, keepdims=True)''',
                '''X (16,5) -> Z1/H (16,8) -> y_hat (16,1) | loss=1.078643
Grads: dW2 (8,1), db2 (1,1), dZ1 (16,8), dW1 (5,8)''',
                badge="CELL 07–09", accent=NAVY, font_size=12.0
            ),
            "CHAIN RULE",
            "By caching Z₁ and H during the forward pass, reverse-mode backprop computes exact gradients for all P weights in O(1) passes.",
            "前向传播时算出的预激活 Z1 与隐藏状态 H 会被缓存下来；反向传播时只需从输出残差 δ2 出发逐层左乘权重转置并乘上局部导数 1 - H² 得到 δ1，一次前向加一次反向即可算齐上百万个参数的精确梯度。",
            4, total
        ),
        split_slide(
            "1e-16 Parity with Autograd & General Derivative Rule",
            fig_05_autograd_parity(),
            code_panel(
                "07b · Double-Precision Autograd Verification",
                '''t_loss = 0.5 * torch.mean(
    (torch.tanh(tX @ tW1 + tb1) @ tW2 + tb2 - ty) ** 2)
t_loss.backward()

for name, g_np, g_pt in pairs:
    err = float(np.max(np.abs(g_np - g_pt)))
    assert err < 1e-12
    print(f"{name}: max |diff| = {err:.2e}")''',
                '''dW1: max |Δ| = 1.11e-16
db1: max |Δ| = 1.39e-16
dW2: max |Δ| = 2.22e-16
db2: max |Δ| = 5.55e-17''',
                badge="CELL 11", accent=NAVY, font_size=12.5
            ),
            "EXACT PARITY",
            "Hand-coded NumPy gradients match PyTorch autograd to ~1e-16; swapping activations only changes the local σ'(z) term.",
            "Cell 11 把手写 NumPy 梯度与 PyTorch autograd 逐元素比对，四个梯度张量的最大绝对误差在 5.55e-17 到 2.22e-16 之间，全部远低于 1e-12 容差线。练习 07b-1 将 Tanh 换成 LeakyReLU 后在单精度下误差也仅 2.980e-08。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Activation Functions & Vanishing Gradients",
            "Why Sigmoid stalls deep layers and why MLIPs require smooth SiLU/GELU",
            "8-layer Jacobian product · Sigmoid 6.75e-06 · ReLU 1.05 · SiLU/GELU C^∞ forces",
            PARTS,
            "第二部分把链式连乘延伸到 8 层深度，诊断经典的梯度消失现象，并揭示原子间势大模型偏爱光滑激活函数的物理原因。",
            6, total
        ),
        split_slide(
            "8-Layer Deep Probe: Sigmoid Collapse vs. ReLU / GELU",
            fig_07_8layer_activations(),
            code_panel(
                "07b · 8-Layer Gradient Flow Probe",
                '''act_specs = [
    ("Sigmoid (Xavier)", nn.Sigmoid, "xavier"),
    ("Tanh (Xavier)",    nn.Tanh,    "xavier"),
    ("ReLU (Kaiming)",   nn.ReLU,    "kaiming"),
    ("SiLU (Kaiming)",   nn.SiLU,    "kaiming"),
    ("GELU (Kaiming)",   nn.GELU,    "kaiming"),
]
for name, cls, init_m in act_specs:
    _, gn = probe_layerwise(cls, init_m, depth=8)''',
                '''Sigmoid (Xavier) | L1=6.75e-06 | L8=4.93e-02
Tanh (Xavier)    | L1=2.34e-01 | L8=3.95e-01
ReLU (Kaiming)   | L1=1.05e+00 | L8=1.79e+00
SiLU (Kaiming)   | L1=3.29e-01 | L8=2.68e-01
GELU (Kaiming)   | L1=7.94e-01 | L8=9.74e-01''',
                badge="CELL 19", accent=CORAL, font_size=12.0
            ),
            "VANISHING GRADIENTS",
            "Because max σ'_sigmoid(z) = 0.25, 8-layer chaining shrinks Layer-1 gradients to 6.75e-06 (7,300× smaller than Layer 8).",
            "8 层深网实测中，Sigmoid 最大导数仅 0.25，连乘 7 次后首层梯度范数暴跌到 6.75e-06，比第 8 层缩小了 7,300 多倍，浅层彻底冻死；而 Tanh、ReLU、SiLU 与 GELU 的首层梯度全部稳稳维持在 0.23 到 1.05 的 O(1) 量级。",
            7, total
        ),
        split_slide(
            "Why MLIPs Prefer SiLU/GELU & The 10× LR Illusion",
            fig_08_mlip_smooth_forces(),
            code_panel(
                "07b · Smooth Forces vs. 8L Training Contrast",
                '''# MD forces F = -dE/dr require continuous E'(r):
# ReLU has kink at z=0 -> step jump in F, Hessian=0
# SiLU / GELU are C^inf smooth -> conserve MD energy

# 8-layer toy training (SGD lr=5e-3, 80 epochs):
# 8L Sigmoid: Layer-1 frozen -> loss stalls
# 8L SiLU   : O(1) gradient flow -> converges cleanly''',
                '''Sigmoid 8L→1L grad ratio = 1.37e-04 (stalled!)
SiLU    8L→1L grad ratio = 1.23e+00 (healthy O(1))
10x LR myth: Layer 8 explodes while Layer 1 stays dead''',
                badge="CELL 17–20", accent=NAVY, font_size=12.2
            ),
            "PHYSICS & STABILITY",
            "ReLU's zero-point kink breaks MD force continuity and Hessians; SiLU/GELU give C^∞ forces, and higher LR cannot rescue Sigmoid.",
            "分子动力学需要求势能面对坐标的负梯度力场。ReLU 在零点有硬拐点、二阶导数为零，会导致原子力台阶跳变并破坏长时程能量守恒，因此 MACE/NequIP 等原子势偏爱光滑的 SiLU 与 GELU。同时千万别企图靠放大 10 倍学习率拯救 Sigmoid：末端梯度会炸成 NaN 而首层依然原地踏步。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "Variance-Preserving Init, BatchNorm & Adam",
            "Keeping activations O(1), avoiding BN inference crashes, and conquering ravines",
            "Kaiming Var(W)=2/n_in · BatchNorm eval() · Adam (m_t, v_t) · clip_grad_norm_",
            PARTS,
            "第三部分配齐深层训练的三大稳定器：方差保持的 Kaiming 初始化、批归一化 BatchNorm 的推理铁律，以及征服病态峡谷的 Adam 与梯度裁剪。",
            9, total
        ),
        split_slide(
            "Variance-Preserving Init (Kaiming He) & BatchNorm Trap",
            fig_10_init_and_bn(),
            code_panel(
                "07b · BatchNorm Single-Sample & Drift Trap",
                '''bn_net.train()
try:
    _ = bn_net(x_single)  # B=1 crashes!
except ValueError as err:
    print("B=1 crash:", err)

p_a = bn_net(x_pair_a)[0].item()  # neighbor=0
p_b = bn_net(x_pair_b)[0].item()  # neighbor=5.0
bn_net.eval()  # lock running mean/var
p_eval = bn_net(x_single).item()''',
                '''B=1 crash: Expected >1 value per channel when training
train() batch drift: -0.6905 vs. -0.2911 (polluted!)
eval() locked stats: -0.4797 (single & batch identical)''',
                badge="CELL 23–26", accent=CORAL, font_size=12.0
            ),
            "INIT & BN DISCIPLINE",
            "Kaiming init (2/n_in) holds L8 std at 0.7520 vs 0.0000/13243; always call model.eval() before BatchNorm inference.",
            "Cell 23 显示盲目设小权重 (std=0.05) 第 8 层激活坍缩为 0.0000，设大 (0.60) 暴涨至 13243.6367；Kaiming 初始化令 Var=2/n_in 将第 8 层稳在 0.7520。带 BatchNorm 模型推理前务必调用 model.eval()，否则 train() 下单样本 B=1 直接 ValueError 崩溃，拼批还会出现 -0.6905 vs -0.2911 邻居污染。",
            10, total
        ),
        split_slide(
            "Ill-Conditioned Ravines: SGD vs. Adam & Grad Clipping",
            fig_11_ravine_adam(),
            code_panel(
                "07b · Ravine Optimization & Gradient Clipping",
                '''# L(w) = 0.5*w0^2 + 25*w1^2 (condition number kappa=50)
for name, opt in [("SGD", sgd), ("Momentum", mom),
                  ("Adam", adam)]:
    # 60 steps from w = [4.0, 1.5]
    loss = 0.5 * w[0] ** 2 + 25.0 * w[1] ** 2
    opt.zero_grad(); loss.backward(); opt.step()

nn.utils.clip_grad_norm_([w_clip], max_norm=2.0)''',
                '''SGD          -> (+0.4717, +0.0000) | Loss=0.119485
SGD+Momentum -> (-0.1573, +0.0010) | Loss=0.150434
Adam (0.3)   -> (+0.0158, -0.0519) | Loss=0.069898
Grad clip: raw norm=141.42 -> after clip=2.00''',
                badge="CELL 30", accent=NAVY, font_size=12.0
            ),
            "ADAPTIVE STEPS",
            "Adam accelerates flat directions while damping steep ravine zig-zags (0.069898 vs 0.119485); grad clipping caps norm at 2.00.",
            "在条件数 κ=50 的狭长峡谷里，SGD 共用单一学习率在陡壁方向来回锯齿震荡，60 步后 Loss 仍有 0.119485；Adam 通过一阶动量加速平缓轴、二阶梯度平方根缩小陡峭轴步长，丝滑滑向谷底 (Loss=0.069898)。训练中紧跟 clip_grad_norm_(max_norm=2.0) 可把 141.42 的尖峰梯范数安全封顶为 2.00。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "Regularization & MC Dropout Uncertainty",
            "Preventing memorization and flagging out-of-distribution molecules",
            "Weight decay · Double descent · BN-safe MC Dropout (T=40) · Deep Ensemble (M=5)",
            PARTS,
            "第四部分解决泛化与可信赖度两大难题：用正则化抑制过拟合、理解现代过参数化双下降，并用冻结 BatchNorm 的安全版 MC Dropout 构建 OOD 警报系统。",
            12, total
        ),
        split_slide(
            "Regularization, Double Descent & BN-Safe MC Dropout",
            fig_13_reg_mc_safety(),
            code_panel(
                "07b · BN-Safe MC Dropout Wrapper",
                '''def mc_predict_safe(model, X, T=40):
    model.eval()  # freeze BatchNorm running stats!
    for m in model.modules():
        if isinstance(m, nn.Dropout):
            m.train()  # keep ONLY Dropout stochastic
    with torch.no_grad():
        preds = torch.stack(
            [model(X).squeeze(-1) for _ in range(T)], dim=0
        ).numpy()
    return preds.mean(axis=0), preds.std(axis=0)''',
                '''No-Reg Overfit : Train=1.054 vs Valid=1.218 (gap=0.165)
Regularized MC : Train=1.317 vs Valid=1.281 (gap=-0.036)''',
                badge="CELL 35 & 07d-5", accent=CORAL, font_size=12.0
            ),
            "SAFE UQ",
            "To run MC Dropout safely with BatchNorm, call model.eval() first and re-enable .train() exclusively on nn.Dropout layers.",
            "Weight Decay、Dropout 与 Early Stopping 消除了 0.165 的过拟合剪刀差。做 MC Dropout 推理 T=40 次求标准差 σ̂ 时，如果网络里同时含有 BatchNorm，绝对不能直接调 model.train()——必须先 model.eval() 锁死 BN 统计量，再单独把 nn.Dropout 设为 train()。",
            13, total
        ),
        split_slide(
            "AqSolDB UQ Calibration: MC Dropout & Ensemble OOD",
            fig_14_aqsoldb_uq(),
            code_panel(
                "07b · Selective Filtering & OOD Probe",
                '''# Train strictly on MW <= 500 Da (3,000 small mols)
mu_id, std_id   = mc_predict(mc_net, Xte_t)   # ID test
mu_ood, std_ood = mc_predict(mc_net, Xood_t)  # MW > 650

# Compare against M=5 independent Deep Ensemble
ens_models = [train_uq_net(True, seed=100+m)[0]
              for m in range(5)]''',
                '''MC Dropout (100% ID) | MAE=0.878 | ID s=0.289 -> OOD=1.413
MC Top-50% Confident | MAE=0.744 vs Bot-20% MAE=1.072
Deep Ensemble (M=5)  | MAE=0.896 | ID s=0.067 -> OOD=0.539''',
                badge="CELL 37", accent=NAVY, font_size=12.0
            ),
            "OOD GUARDRAIL",
            "When MW jumps above 650 Da (OOD MAE=6.231), MC Dropout σ̂ spikes 4.9× (0.289→1.413) and Deep Ensemble spikes 8.0× (0.067→0.539).",
            "在仅用 MW<=500 Da 分子训练的模型上：分布内按 σ̂ 挑最自信前 50% 分子，MAE 从 0.878 降到 0.744（后 20% 达 1.072）；遇到 MW>650 Da 分布外大分子时，预测误差飙升至 6.231，而 MC Dropout 的 σ̂ 同步暴涨 4.9 倍 (0.289→1.413)，5 模型 Deep Ensemble 更是暴涨 8 倍 (0.067→0.539)，实现可靠的高通量筛选拦截闭环。",
            14, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 07b",
            [
                ("01 · BACKPROP", "1e-16 Parity", ["Cache Z₁, H on forward pass", "O(1) reverse error flow", "1.11e-16 vs PyTorch autograd"], NAVY),
                ("02 · ACTIVATIONS", "Gradient & Physics", ["Sigmoid collapses (6.75e-06)", "ReLU/SiLU/GELU keep O(1)", "MLIPs need C^∞ SiLU/GELU"], CORAL),
                ("03 · STABILIZERS", "Init, BN & Adam", ["Kaiming Var=2/n_in → 0.752", "Always model.eval() for BN", "Adam + clip_grad_norm_(2.0)"], NAVY),
                ("04 · UNCERTAINTY", "MC & Ensemble", ["Freeze BN, enable Dropout", "Top-50% MC MAE 0.878→0.744", "OOD σ̂ spikes 4.9×–8.0×"], CORAL),
            ],
            "NEXT LECTURE · 07c",
            "07c_cnn_resnet_and_microstructure_segmentation.ipynb — Conv2d, D4 Symmetry, ResNet & U-Net Stereology",
            "PRACTICE",
            "Complete Exercises 07b-1..3 (LeakyReLU backprop, 6L Kaiming, selective RMSE) and 07d Ex 3–5.",
            "总结今天 07b 四大支柱：O(1) 反向传播与机器精度对拍、用光滑 SiLU/GELU 打通深网并保证力场连续、Kaiming/BN eval()/Adam/梯度裁剪稳住训练、用 BN 安全版 MC Dropout 与 Deep Ensemble 拦截分布外失效。下一节 07c 进入材料显微视觉 CNN、ResNet 与 U-Net！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "07b · Deep Training Dynamics & Uncertainty — AI for Materials Science",
        "Slide Overview · 07b Deep Training Dynamics & Uncertainty",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
