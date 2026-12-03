#!/usr/bin/env python3
"""Build 07a · MLP Foundations, Space Folding & Multi-Task Learning Slide Deck (oe-course-slides style)."""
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
    (1, "01 · Linear Collapse & XOR"),
    (2, "02 · UAP & Autograd"),
    (3, "03 · AqSolDB Benchmark"),
    (4, "04 · Multi-Task TCO"),
]


# ── BESPOKE VECTOR FIGURES FOR 07A ───────────────────────────────────────────

def fig_04_linear_collapse() -> str:
    b = []
    # Top card: Single neuron anatomy
    b.append(svg_card(12, 8, 696, 166, "Anatomy of a Single Artificial Neuron",
                      "Weighted sum + bias followed by nonlinear activation gate σ(z)", NAVY))
    inputs = [("MW", 78), ("logP", 116), ("TPSA", 154)]
    for lbl, cy in inputs:
        b.append(f'<rect x="36" y="{cy-14}" width="66" height="26" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="69" y="{cy+4}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<line x1="104" y1="{cy}" x2="212" y2="116" stroke="{NAVY_MID}" stroke-width="1.3" marker-end="url(#aNavy)"/>')

    b.append(f'<circle cx="248" cy="116" r="32" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="248" y="112" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">z = w·x+b</text>')
    b.append(f'<text x="248" y="128" text-anchor="middle" font-size="10.5" fill="{MUTED}">affine sum</text>')

    b.append(f'<line x1="282" y1="116" x2="366" y2="116" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="372" y="84" width="144" height="64" rx="8" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.4"/>')
    b.append(f'<text x="444" y="109" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">σ(z) = max(0, z)</text>')
    b.append(f'<text x="444" y="129" text-anchor="middle" font-size="11" fill="{MUTED}">ReLU nonlinear gate</text>')

    b.append(f'<line x1="518" y1="116" x2="584" y2="116" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="590" y="92" width="96" height="48" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="638" y="113" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">a = σ(z)</text>')
    b.append(f'<text x="638" y="130" text-anchor="middle" font-size="10.5" fill="{MUTED}">feature out</text>')

    # Bottom-left card: Linear collapse counterexample
    b.append(svg_card(12, 190, 340, 266, "Without σ(z): Matrix Collapse", "Pure linear stack = 1 single layer", CORAL))
    b.append(f'<rect x="30" y="258" width="304" height="58" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="282" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">W₃(W₂(W₁x + b₁) + b₂) + b₃</text>')
    b.append(f'<text x="182" y="302" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">= W_eff·x + b_eff</text>')
    b.append(f'<text x="34" y="346" font-size="12" fill="{INK}">1. Linear W⁽ˡ⁾ stretches &amp; rotates axes</text>')
    b.append(f'<text x="34" y="372" font-size="12" fill="{INK}">2. Associativity merges all L layers</text>')
    b.append(f'<text x="34" y="398" font-size="12" fill="{CORAL}">3. 3L Linear parabola MSE = 1.4736</text>')
    b.append(f'<text x="34" y="424" font-size="11.5" fill="{MUTED}">max diff vs W_eff = 2.38e-07</text>')

    # Bottom-right card: With ReLU
    b.append(svg_card(368, 190, 340, 266, "With σ(z): Layerwise Folding", "Nonlinearity unlocks curvature", NAVY))
    # Tiny parabola vs piecewise fit schematic
    b.append(f'<rect x="390" y="258" width="296" height="106" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<path d="M 412 276 Q 538 410 664 276" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="4 3"/>')
    b.append(f'<polyline points="412,277 458,322 504,344 538,348 572,344 618,322 664,277" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    b.append(f'<text x="538" y="294" text-anchor="middle" font-size="11.5" fill="{NAVY}">2L ReLU piecewise hinges fit y = x² − 0.5</text>')
    b.append(f'<text x="392" y="394" font-size="12" fill="{NAVY}">· σ(z) breaks matrix associativity</text>')
    b.append(f'<text x="392" y="420" font-size="12" fill="{NAVY}">· 2L ReLU MSE = 0.0016 (921× lower!)</text>')
    return svg_wrap("\n".join(b))


def fig_05_xor_folding() -> str:
    b = []
    # Left card: Raw (x1, x2) input space
    b.append(svg_card(12, 8, 340, 448, "Original Input Space (x₁, x₂)", "Linearly inseparable diagonal XOR", CORAL))
    ox, oy, s = 72, 356, 200
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+s+28}" y2="{oy}" stroke="{INK}" stroke-width="1.3" marker-end="url(#aSlate)"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-s-28}" stroke="{INK}" stroke-width="1.3" marker-end="url(#aSlate)"/>')
    b.append(f'<text x="{ox+s+22}" y="{oy+20}" font-size="12" font-family="Consolas, monospace" fill="{INK}">x₁</text>')
    b.append(f'<text x="{ox-20}" y="{oy-s-16}" font-size="12" font-family="Consolas, monospace" fill="{INK}">x₂</text>')

    pts_in = [
        (0, 0, "0", NAVY, "(0,0) → 0"),
        (1, 1, "0", NAVY, "(1,1) → 0"),
        (0, 1, "1", CORAL, "(0,1) → 1"),
        (1, 0, "1", CORAL, "(1,0) → 1"),
    ]
    for x1, x2, lbl, col, tag in pts_in:
        px = ox + x1 * s
        py = oy - x2 * s
        b.append(f'<circle cx="{px}" cy="{py}" r="12" fill="{WHITE}" stroke="{col}" stroke-width="2.4"/>')
        b.append(f'<text x="{px}" y="{py+4}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')
        ty = py + 28 if x2 == 0 else py - 20
        tx = px + 14 if x1 == 0 else px - 14
        b.append(f'<text x="{tx}" y="{ty}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{tag}</text>')

    b.append(f'<line x1="{ox+20}" y1="{oy-40}" x2="{ox+s-10}" y2="{oy-s+20}" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="5 4"/>')
    b.append(f'<text x="182" y="428" text-anchor="middle" font-size="12" fill="{CORAL}">No single straight line separates!</text>')

    # Right card: Hidden (h1, h2) folded space
    b.append(svg_card(368, 8, 340, 448, "Folded Hidden Space (h₁, h₂)", "2 ReLU units collapse (0,1) &amp; (1,0)", NAVY))
    hx, hy, hs = 428, 356, 132
    b.append(f'<line x1="{hx}" y1="{hy}" x2="{hx+220}" y2="{hy}" stroke="{INK}" stroke-width="1.3" marker-end="url(#aSlate)"/>')
    b.append(f'<line x1="{hx}" y1="{hy}" x2="{hx}" y2="{hy-210}" stroke="{INK}" stroke-width="1.3" marker-end="url(#aSlate)"/>')
    b.append(f'<text x="{hx+216}" y="{hy+20}" font-size="12" font-family="Consolas, monospace" fill="{INK}">h₁</text>')
    b.append(f'<text x="{hx-22}" y="{hy-198}" font-size="12" font-family="Consolas, monospace" fill="{INK}">h₂</text>')

    # Separating hyperplane 2*h1 - 6*h2 = 0.5 -> h2 = (2*h1 - 0.5)/6
    # at h1=0.25 -> h2=0; at h1=1.6 -> h2=0.45
    sx1, sy1 = hx + 0.25 * hs, hy
    sx2, sy2 = hx + 1.55 * hs, hy - 0.433 * hs * 2.2
    b.append(f'<line x1="{sx1:.1f}" y1="{sy1+18:.1f}" x2="{sx2:.1f}" y2="{sy2:.1f}" stroke="{NAVY}" stroke-width="2" stroke-dasharray="6 4"/>')
    b.append(f'<text x="518" y="272" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">2h₁ − 6h₂ = 0.5</text>')

    # Points in (h1, h2)
    # (0,0)
    b.append(f'<circle cx="{hx}" cy="{hy}" r="11" fill="{WHITE}" stroke="{NAVY}" stroke-width="2.4"/>')
    b.append(f'<text x="{hx}" y="{hy+4}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">0</text>')
    b.append(f'<text x="{hx+24}" y="{hy+26}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">(0,0) → (0.0,0.0)</text>')

    # (0,1) & (1,0) folded onto (0.5, 0.0)
    fx, fy = hx + 0.5 * hs, hy
    b.append(f'<circle cx="{fx:.1f}" cy="{fy}" r="13" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="2.5"/>')
    b.append(f'<text x="{fx:.1f}" y="{fy+4}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">1</text>')
    b.append(f'<text x="{fx+26:.1f}" y="{fy-22}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">(0,1) &amp; (1,0)</text>')
    b.append(f'<text x="{fx+26:.1f}" y="{fy-8}" text-anchor="middle" font-size="10.5" fill="{CORAL}">folded → (0.5, 0.0)</text>')

    # (1,1) -> (1.5, 0.5)
    tx, ty = hx + 1.5 * hs, hy - 0.5 * hs * 2.2
    b.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="11" fill="{WHITE}" stroke="{NAVY}" stroke-width="2.4"/>')
    b.append(f'<text x="{tx:.1f}" y="{ty+4:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">0</text>')
    b.append(f'<text x="{tx-36:.1f}" y="{ty-18:.1f}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">(1,1) → (1.5,0.5)</text>')

    b.append(f'<text x="538" y="428" text-anchor="middle" font-size="12" fill="{NAVY}">Hidden layer folds space for linear head!</text>')
    return svg_wrap("\n".join(b))


def fig_07_morse_uap() -> str:
    b = []
    # Top-left card: Morse potential curve + ReLU hinges
    b.append(svg_card(12, 8, 412, 266, "Universal Approximation: 1D Morse V(r)",
                      "Each ReLU unit adds a piecewise-linear hinge", NAVY))
    ox, oy, pw, ph = 58, 224, 340, 134
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<text x="{ox+pw-8}" y="{oy+18}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">bond r (Å)</text>')
    b.append(f'<text x="{ox-8}" y="{oy-ph+10}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">E</text>')

    # True Morse schematic curve
    b.append(f'<path d="M 78 96 C 108 212, 136 226, 178 190 C 230 144, 290 132, 386 130" fill="none" stroke="{NAVY}" stroke-width="2.4"/>')
    # M=2 coarse hinge
    b.append(f'<polyline points="78,108 148,205 386,128" fill="none" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="5 3"/>')
    # M=48 tight fit legend
    b.append(f'<rect x="216" y="80" width="186" height="44" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="226" y1="96" x2="250" y2="96" stroke="{NAVY}" stroke-width="2.2"/>')
    b.append(f'<text x="256" y="100" font-size="10.5" fill="{NAVY}">True Morse &amp; M=48 fit</text>')
    b.append(f'<line x1="226" y1="114" x2="250" y2="114" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="4 3"/>')
    b.append(f'<text x="256" y="118" font-size="10.5" fill="{CORAL}">M=2 hinges (too coarse)</text>')

    # Top-right card: M sweep MAE table
    b.append(svg_card(440, 8, 268, 266, "Width M vs. Morse MAE", "Cell 22 experimental sweep", CORAL))
    rows = [
        ("M =  2 (  7p)", "0.3980 eV", CORAL),
        ("M =  6 ( 19p)", "0.4094 eV", CORAL),
        ("M = 16 ( 49p)", "0.0640 eV", NAVY_MID),
        ("M = 48 (145p)", "0.0146 eV", NAVY),
    ]
    for i, (m_lbl, mae, col) in enumerate(rows):
        y = 78 + i * 45
        b.append(f'<rect x="458" y="{y}" width="232" height="34" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="470" y="{y+21}" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{m_lbl}</text>')
        b.append(f'<text x="678" y="{y+21}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{col}">{mae}</text>')

    # Bottom card: Behler-Parrinello NNP
    b.append(svg_card(12, 290, 696, 166, "Materials Physics Application: Behler–Parrinello Neural Network Potentials", None, NAVY))
    boxes = [
        (34, "Local Env Gᵢ", "radial &amp; angular", BORDER, INK),
        (210, "Small 2L MLP", "shared weights", NAVY, NAVY),
        (386, "Atomic Energy Eᵢ", "per-atom output", CORAL, CORAL),
        (562, "E_tot = Σᵢ Eᵢ", "10,000× vs DFT", NAVY, NAVY),
    ]
    for idx, (bx, t1, t2, sc, tc) in enumerate(boxes):
        b.append(f'<rect x="{bx}" y="358" width="132" height="72" rx="8" fill="{WHITE}" stroke="{sc}" stroke-width="1.3"/>')
        b.append(f'<text x="{bx+66}" y="388" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{tc}">{t1}</text>')
        b.append(f'<text x="{bx+66}" y="410" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
        if idx < 3:
            b.append(f'<line x1="{bx+134}" y1="394" x2="{bx+172}" y2="394" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    return svg_wrap("\n".join(b))


def fig_08_autograd_trap() -> str:
    b = []
    # Top card: Autograd flow & zero_grad trap
    b.append(svg_card(12, 8, 696, 204, "PyTorch Dynamic Autograd &amp; The Gradient Accumulation Trap", None, NAVY))
    nodes = [
        (32, "w, b", "requires_grad=True", NAVY),
        (206, "pred = w·logP+b", "dynamic graph built", NAVY_MID),
        (398, "loss.backward()", "accumulates += .grad!", CORAL),
        (574, "no_grad() + zero_()", "safe parameter step", NAVY),
    ]
    for i, (nx, t1, t2, col) in enumerate(nodes):
        w = 148 if i in (1, 2) else 128
        b.append(f'<rect x="{nx}" y="68" width="{w}" height="62" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{nx+w/2:.1f}" y="94" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{t1}</text>')
        b.append(f'<text x="{nx+w/2:.1f}" y="114" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
    b.append(f'<line x1="162" y1="99" x2="202" y2="99" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="356" y1="99" x2="394" y2="99" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
    b.append(f'<line x1="548" y1="99" x2="570" y2="99" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    b.append(f'<rect x="32" y="146" width="656" height="48" rx="7" fill="{CORAL_TINT}" fill-opacity="0.65" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="360" y="167" text-anchor="middle" font-size="12" fill="{CORAL}">ENGINEERING RULE: backward() ADDS to .grad — NEVER overwrites!</text>')
    b.append(f'<text x="360" y="185" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">Wrap update in with torch.no_grad(): then call .grad.zero_() (or opt.zero_grad())</text>')

    # Bottom cards: Yalkowsky 60-pt fit vs missing zero_grad()
    b.append(svg_card(12, 228, 340, 228, "✓ With .grad.zero_() (60 steps)", "Converges smoothly to Yalkowsky law", NAVY))
    b.append(f'<line x1="54" y1="404" x2="314" y2="404" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="54" y1="404" x2="54" y2="300" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="66" y1="318" x2="304" y2="390" stroke="{NAVY}" stroke-width="2.4"/>')
    for px, py in [(80,322),(110,334),(142,340),(175,350),(208,362),(242,374),(278,382)]:
        b.append(f'<circle cx="{px}" cy="{py}" r="3.5" fill="{NAVY_MID}"/>')
    b.append(f'<text x="182" y="428" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">w = -0.850, b = -0.561 | MSE = 0.0227</text>')

    b.append(svg_card(368, 228, 340, 228, "✗ Missing .grad.zero_() (60 steps)", "Unbounded gradient momentum explodes", CORAL))
    b.append(f'<line x1="410" y1="404" x2="670" y2="404" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="410" y1="404" x2="410" y2="300" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<polyline points="424,394 466,336 508,388 550,312 592,396 634,306 664,378" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')
    b.append(f'<text x="538" y="428" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">w = -0.952, b = -0.309 | MSE = 5.8907</text>')
    return svg_wrap("\n".join(b))


def fig_10_pipeline_params() -> str:
    b = []
    # Top card: Leak-free 80/10/10 + scaling counterexample
    b.append(svg_card(12, 8, 696, 250, "Leak-Free Pipeline &amp; Why Feature Scaling Saves Gradients",
                      "AqSolDB (N = 9,482, 17D) · MolWt [9.0, 5299.5] vs. Rings [0, 35]", NAVY))
    splits = [
        (34, 210, "Train (80% · 7,585)", "scaler.fit(X_tr)", NAVY),
        (264, 198, "Valid (10% · 948)", "transform() + early stop", NAVY_MID),
        (482, 204, "Test (10% · 949)", "transform() once only", CORAL),
    ]
    for sx, sw, t1, t2, col in splits:
        b.append(f'<rect x="{sx}" y="76" width="{sw}" height="52" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{sx+sw/2:.1f}" y="98" text-anchor="middle" font-size="12" fill="{col}">{t1}</text>')
        b.append(f'<text x="{sx+sw/2:.1f}" y="116" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{t2}</text>')

    # Unscaled vs Scaled bars
    b.append(f'<text x="34" y="164" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">Unscaled Deep MLP:</text>')
    b.append(f'<rect x="196" y="148" width="290" height="22" rx="4" fill="{CORAL}" opacity="0.82"/>')
    b.append(f'<text x="496" y="164" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">RMSE = 1.696 | R² = 0.484</text>')

    b.append(f'<text x="34" y="204" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">StandardScaler MLP:</text>')
    b.append(f'<rect x="196" y="188" width="230" height="22" rx="4" fill="{NAVY}" opacity="0.85"/>')
    b.append(f'<text x="436" y="204" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">RMSE = 1.348 | R² = 0.674</text>')
    b.append(f'<text x="360" y="240" text-anchor="middle" font-size="11.5" fill="{MUTED}">Also enforce model.train() / model.eval() &amp; save best Valid state_dict (epochs=95, lr=4e-3)</text>')

    # Bottom 2 cards: Parameter budget comparison
    b.append(svg_card(12, 274, 340, 182, "Shallow Wide MLP [17→256→1]", "1 hidden layer · 4,865 parameters", CORAL))
    b.append(f'<text x="182" y="352" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">(17×256 + 256) + (256×1 + 1)</text>')
    b.append(f'<text x="182" y="382" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{CORAL}">= 4,608 + 257 = 4,865</text>')
    b.append(f'<text x="182" y="424" text-anchor="middle" font-size="11.5" fill="{MUTED}">Wide single layer lacks hierarchical features</text>')

    b.append(svg_card(368, 274, 340, 182, "Deep Narrow MLP [17→96→64→32→1]", "3 hidden layers · 10,049 parameters", NAVY))
    b.append(f'<text x="538" y="352" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">1,728 + 6,208 + 2,080 + 33</text>')
    b.append(f'<text x="538" y="382" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{NAVY}">= 10,049 params (SiLU)</text>')
    b.append(f'<text x="538" y="424" text-anchor="middle" font-size="11.5" fill="{MUTED}">Hierarchical feature composition wins</text>')
    return svg_wrap("\n".join(b))


def fig_11_aqsoldb_benchmark() -> str:
    b = []
    # Top card: Horizontal bar chart of AqSolDB test RMSE
    b.append(svg_card(12, 8, 696, 266, "AqSolDB Solubility Benchmark (N = 9,482, 17D Descriptors)",
                      "Lower Test RMSE is better · Verified Cell 29 outputs", NAVY))
    bars = [
        ("Shallow Wide MLP [17→256→1]", 1.377, 0.660, NAVY_MID),
        ("Deep Narrow MLP [17→96→64→32→1]", 1.348, 0.674, NAVY),
        ("Random Forest (100 trees)", 1.185, 0.748, CORAL),
    ]
    for i, (lbl, rmse, r2, col) in enumerate(bars):
        y = 84 + i * 56
        bw = (rmse / 1.8) * 340
        b.append(f'<text x="274" y="{y+18}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="286" y="{y}" width="{bw:.1f}" height="26" rx="5" fill="{col}" opacity="0.85"/>')
        b.append(f'<text x="{296+bw:.1f}" y="{y+18}" font-size="12" font-family="Consolas, monospace" fill="{col}">RMSE={rmse:.3f} | R²={r2:.3f}</text>')

    # Bottom card: Why RF wins on tabular & when Deep NN wins (ElemNet)
    b.append(svg_card(12, 290, 696, 166, "Honest Materials AI Boundary: Tabular Trees vs. Deep Representation Learning", None, CORAL))
    b.append(f'<rect x="34" y="346" width="314" height="92" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="370" text-anchor="middle" font-size="12.5" fill="{CORAL}">Medium Tabular (&lt; 10k, 17D Physics)</text>')
    b.append(f'<text x="191" y="394" text-anchor="middle" font-size="11.5" fill="{INK}">Random Forest / GBDT excel on</text>')
    b.append(f'<text x="191" y="414" text-anchor="middle" font-size="11.5" fill="{INK}">axis-aligned splits (RMSE 1.185)</text>')

    b.append(f'<rect x="372" y="346" width="314" height="92" rx="8" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="529" y="370" text-anchor="middle" font-size="12.5" fill="{NAVY}">Massive Raw Data (ElemNet · 275k)</text>')
    b.append(f'<text x="529" y="394" text-anchor="middle" font-size="11.5" fill="{INK}">17-layer NN on raw element fractions</text>')
    b.append(f'<text x="529" y="414" text-anchor="middle" font-size="11.5" fill="{INK}">beats RF &amp; learns periodic table groups</text>')
    return svg_wrap("\n".join(b))


def fig_13_multitask_tco() -> str:
    b = []
    # Top card: Hard-parameter-sharing architecture
    b.append(svg_card(12, 8, 696, 186, "NOMAD (Al,Ga,In)₂O₃ Multi-Task Architecture (n_train = 120, n_test = 2,280)",
                      "Shared representation trunk learns joint crystal physics for two correlated outputs", NAVY))
    b.append(f'<rect x="32" y="88" width="142" height="72" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="103" y="116" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">x (16D)</text>')
    b.append(f'<text x="103" y="138" text-anchor="middle" font-size="10.5" fill="{MUTED}">10 num + 6 SG one-hot</text>')

    b.append(f'<line x1="176" y1="124" x2="226" y2="124" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="232" y="82" width="218" height="84" rx="8" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="341" y="110" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">Shared Trunk (SiLU)</text>')
    b.append(f'<text x="341" y="134" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">16 → 64 → 32</text>')
    b.append(f'<text x="341" y="154" text-anchor="middle" font-size="10.5" fill="{MUTED}">joint latent manifold h</text>')

    b.append(f'<line x1="452" y1="108" x2="512" y2="90" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="452" y1="140" x2="512" y2="158" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    b.append(f'<rect x="518" y="68" width="168" height="44" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="602" y="95" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">Head 1: Bandgap E_g</text>')
    b.append(f'<rect x="518" y="132" width="168" height="44" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="602" y="159" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">Head 2: Form. E dH_f</text>')

    # Bottom card: Target standardization & R^2 results
    b.append(svg_card(12, 210, 696, 246, "Target Scaling Counterexample: 10.9× Scale Gap (std E_g=1.066 vs dH_f=0.098)", None, CORAL))
    rows = [
        ("Single-Task MLP", 0.921, 0.576, NAVY_MID, "Separate models"),
        ("Unscaled Multi-Task", 0.917, 0.458, CORAL, "dH_f gradient drowned!"),
        ("Scaled Multi-Task", 0.922, 0.627, NAVY, "Both R² lifted (+0.051 dH_f)"),
    ]
    for i, (nm, eg, hf, col, note) in enumerate(rows):
        y = 278 + i * 54
        b.append(f'<rect x="32" y="{y}" width="656" height="42" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="48" y="{y+26}" font-size="12.5" fill="{col}">{nm}</text>')
        b.append(f'<text x="278" y="{y+26}" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">E_g R² = {eg:.3f}</text>')
        b.append(f'<text x="436" y="{y+26}" font-size="12.5" font-family="Consolas, monospace" fill="{col}">dH_f R² = {hf:.3f}</text>')
        b.append(f'<text x="674" y="{y+26}" text-anchor="end" font-size="11" fill="{MUTED}">{note}</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 07A",
            "MLP Foundations, Space Folding & Multi-Task Learning",
            "Nonlinearity, PyTorch Autograd, AqSolDB Benchmark & NOMAD TCO Joint Prediction",
            "Companion Notebook: 07a_mlp_foundations_and_multitask.ipynb",
            "大家好，欢迎来到《材料科学中的人工智能》第七章第一节 07a：多层感知机基石与多任务表征学习。从今天开始我们正式迈入深度学习，把手工特征升级为神经网络自动学出的材料表示，主线贯穿非线性空间折叠、PyTorch 自动求导避坑、AqSolDB 基准打榜，以及小样本透明导电氧化物的多任务预测。",
            total
        ),
        roadmap_slide(
            "Lecture 07a Roadmap: Neuron to Multi-Task Crystals",
            [
                ("PART 01", "Collapse & XOR", ["Neuron = Wx + b + σ(z)", "Linear stack collapses to 1", "2-ReLU hidden folds XOR", "Separable by 1 hyperplane"], NAVY),
                ("PART 02", "UAP & Autograd", ["ReLU hinges fit Morse V(r)", "M=48 → MAE 0.0146 eV", "Dynamic backward() graph", "Trap: missing zero_grad()"], CORAL),
                ("PART 03", "AqSolDB Benchmark", ["Leak-free 80/10/10 scaler", "Unscaled 1.696 → 1.348", "Deep 1.348 vs Wide 1.377", "Honest check vs RF 1.185"], NAVY),
                ("PART 04", "Multi-Task TCO", ["NOMAD TCO (n_train=120)", "16D → 64 → 32 shared trunk", "E_g vs dH_f (10.9× gap)", "Scaled MT lifts both R²"], CORAL),
            ],
            "GOAL",
            "Understand why depth needs nonlinearity, avoid autograd pitfalls, benchmark MLPs honestly against trees, and leverage multi-task trunks.",
            "07a 节分为四部分：第一部分用代数坍缩与 XOR 空间折叠解释非线性激活为何不可或缺；第二部分用 ReLU 铰链拟合 Morse 势能面并排查 zero_grad() 陷阱；第三部分在 9,482 个分子的 AqSolDB 上做防泄露深度 vs 宽度及随机森林对决；第四部分在仅 120 条晶体的小样本 NOMAD TCO 上实现标准化多任务双属性提升。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Single Neuron, Linear Collapse & XOR Folding",
            "Why linear stacks fail and how ReLU hidden layers bend geometry",
            "z = w·x + b · σ(z) = max(0, z) · W_eff = W₃W₂W₁ · 2-ReLU XOR folding",
            PARTS,
            "第一部分解答两个最核心的几何问题：为什么纯线性层堆叠会坍缩成单层回归？隐藏层又是如何通过折叠坐标空间解开异或 XOR 难题的？",
            3, total
        ),
        split_slide(
            "From Neuron to MLP: Why Nonlinear σ(z) Is Essential",
            fig_04_linear_collapse(),
            code_panel(
                "07a · Linear Collapse Counterexample",
                '''lin_3L = nn.Sequential(
    nn.Linear(1, 16), nn.Linear(16, 16), nn.Linear(16, 1))
relu_2L = nn.Sequential(
    nn.Linear(1, 16), nn.ReLU(), nn.Linear(16, 1))

# Matrix associativity collapses 3 linear layers
W_eff = W3 @ W2 @ W1
b_eff = W3 @ (W2 @ b1 + b2) + b3
diff = (lin_3L(x_quad) - (x_quad @ W_eff.T + b_eff)).abs().max()''',
                '''max |lin_3L(x) - (W_eff x + b_eff)| = 2.38e-07
3L Linear MSE = 1.4736 | 2L ReLU MSE = 0.0016''',
                badge="CELL 07", accent=CORAL, font_size=12.5
            ),
            "NONLINEARITY",
            "Without an activation function σ(z), any L-layer linear stack algebraically collapses to a single matrix W_eff = W_L...W_1.",
            "如果没有非线性激活函数 σ(z)，根据矩阵乘法结合律，三层线性网络完全等效于一个单层矩阵 W_eff = W3·W2·W1。Cell 7 实测三层无激活网络与等效单矩阵最大差值仅 2.38e-07，拟合抛物线 MSE 高达 1.4736；加上 ReLU 后两层网络直接降到 0.0016！",
            4, total
        ),
        split_slide(
            "Geometry of Hidden Layers: Folding the XOR Plane",
            fig_05_xor_folding(),
            code_panel(
                "07a · 2-ReLU Hidden Space Folding",
                '''X_xor = torch.tensor([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
h1 = torch.relu(X_xor[:, 0] + X_xor[:, 1] - 0.5)
h2 = torch.relu(X_xor[:, 0] + X_xor[:, 1] - 1.5)
y_hat = 2.0 * h1 - 6.0 * h2

for i in range(4):
    print(tuple(X_xor[i].int().tolist()),
          "->", (h1[i].item(), h2[i].item()), y_hat[i].item())''',
                '''(0, 0) -> (0.0, 0.0) -> 0.0
(0, 1) -> (0.5, 0.0) -> 1.0
(1, 0) -> (0.5, 0.0) -> 1.0
(1, 1) -> (1.5, 0.5) -> 0.0  (GD Acc=100%, BCE=0.0009)''',
                badge="CELL 10–13", accent=NAVY, font_size=12.5
            ),
            "SPACE FOLDING",
            "Hidden layers don't bend the decision line—they fold the coordinate space so a flat linear hyperplane can separate classes cleanly.",
            "在原始 (x1, x2) 平面上 XOR 呈对角交叉，没有任何直线能切开。但经过两个 ReLU 神经元映射后，两个正例 (0,1) 与 (1,0) 被精确折叠到同一坐标 (0.5, 0.0)，负例分别落在 (0,0) 与 (1.5, 0.5)，此时输出层只需一条直线 2h1 - 6h2 = 0.5 就能完美分开。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Universal Approximation & PyTorch Autograd",
            "Piecewise ReLU hinges on 1D Morse potentials and dynamic differentiation",
            "Universal Approximation Theorem · Behler–Parrinello NNPs · backward() · zero_grad()",
            PARTS,
            "第二部分把离散点空间折叠推广到连续物理函数的万能逼近定理，用 ReLU 铰链拟合化学键 Morse 势能面，并深入 PyTorch 动态计算图排查梯度清零陷阱。",
            6, total
        ),
        split_slide(
            "Universal Approximation: ReLU Hinges Fit Morse V(r)",
            fig_07_morse_uap(),
            code_panel(
                "07a · Width M Sweep on 1D Morse Potential",
                '''for M in [2, 6, 16, 48]:
    model = nn.Sequential(
        nn.Linear(1, M), nn.ReLU(), nn.Linear(M, 1)
    )
    # train on 200 bond lengths r in [0.7, 4.0] A
    mae = (model(r_morse) - E_true).abs().mean().item()
    print(f"M={M:2d} (params={3*M+1:3d}) -> MAE={mae:.4f} eV")''',
                '''M =  2 (  7 params) -> MAE = 0.3980 eV
M =  6 ( 19 params) -> MAE = 0.4094 eV
M = 16 ( 49 params) -> MAE = 0.0640 eV
M = 48 (145 params) -> MAE = 0.0146 eV''',
                badge="CELL 22", accent=NAVY, font_size=12.5
            ),
            "HINGE APPROXIMATION",
            "Every ReLU hidden neuron acts as a hinge; M = 48 hinges fit the continuous Morse bond potential down to 0.0146 eV MAE.",
            "万能逼近定理指出单隐藏层足够宽就能以任意精度逼近紧集上的连续函数。在 1D Morse 势能曲线上，每增加一个 ReLU 神经元就多一根分段折线铰链：M 从 2 增加到 48 时，拟合误差从 0.3980 eV 一路骤降到 0.0146 eV。这正是 Behler–Parrinello 原子势将单原子环境送进小型 MLP 求和加速第一性原理计算的数学底座。",
            7, total
        ),
        split_slide(
            "PyTorch Autograd & The zero_grad() Accumulation Trap",
            fig_08_autograd_trap(),
            code_panel(
                "07a · Manual Autograd Training Loop",
                '''def run_yalkowsky_gd(zero_grads=True, steps=60, lr=0.05):
    w = torch.tensor(0.0, requires_grad=True)
    b = torch.tensor(0.0, requires_grad=True)
    for _ in range(steps):
        loss = ((w * logP + b - logS) ** 2).mean()
        loss.backward()
        with torch.no_grad():
            w -= lr * w.grad
            b -= lr * b.grad
            if zero_grads:
                w.grad.zero_(); b.grad.zero_()''',
                '''[zero_grad=True ] w=-0.850, b=-0.561 | MSE=0.0227
[zero_grad=False] w=-0.952, b=-0.309 | MSE=5.8907''',
                badge="CELL 15", accent=CORAL, font_size=12.5
            ),
            "AUTOGRAD DISCIPLINE",
            "PyTorch backward() accumulates (+=) into .grad; always update weights inside torch.no_grad() and zero gradients every step.",
            "手写 PyTorch 训练循环必须牢记两条铁律：第一，权重更新步骤必须放进 with torch.no_grad(): 上下文中避免污染计算图；第二，backward() 默认会累加旧梯度，在 60 个样本的 Yalkowsky 溶解度实验里，正确清零后稳稳收敛到 MSE = 0.0227，忘了调用 .grad.zero_() 则导致梯度雪球失控，MSE 暴涨至 5.8907。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "Width vs. Depth & AqSolDB Real Benchmark",
            "Leak-free standardization, parameter budgets, and honest comparison with trees",
            "80/10/10 split · fit(X_tr) · [17→256→1] vs [17→96→64→32→1] vs Random Forest",
            PARTS,
            "第三部分进入包含 9,482 个分子、17 维物理描述符的 AqSolDB 水溶解度数据集，建立严格的防泄露流水线，并让浅宽 MLP、深窄 MLP 与随机森林正面对决。",
            9, total
        ),
        split_slide(
            "Leak-Free Pipeline, Feature Scaling & Parameter Budget",
            fig_10_pipeline_params(),
            code_panel(
                "07a · Leak-Free SolubilityMLP Training",
                '''scaler = StandardScaler().fit(X_tr)  # fit train only!
X_tr_s = torch.tensor(scaler.transform(X_tr))

def train_mlp(X_tr_in, X_va_in, X_te_in, dims,
              epochs=95, lr=4e-3):
    model = SolubilityMLP(dims)  # SiLU hidden layers
    opt = torch.optim.AdamW(model.parameters(),
                            lr=lr, weight_decay=1e-4)
    # model.train() / model.eval() + best Valid state_dict''',
                '''Unscaled Deep MLP | RMSE = 1.696 | R² = 0.484
Scaled   Deep MLP | RMSE = 1.348 | R² = 0.674''',
                badge="CELL 25–27", accent=NAVY, font_size=12.5
            ),
            "DATA HYGIENE",
            "Fit StandardScaler strictly on X_tr: aligning MolWt [9, 5300] and Rings [0, 35] cuts Deep MLP RMSE from 1.696 to 1.348.",
            "AqSolDB 里分子量范围 [9.0, 5299.5]，而芳香环数只有 [0, 35]。StandardScaler 必须在 80/10/10 划分后仅对训练集 fit，再 transform 验证集和测试集。未标准化时梯度被大数值特征主导，测试 RMSE 恶化至 1.696 (R²=0.484)；正确标准化后 (epochs=95, lr=4e-3, AdamW) 立马改善至 RMSE = 1.348 (R²=0.674)。",
            10, total
        ),
        split_slide(
            "AqSolDB Benchmark: Depth Beats Width, RF Still Leads",
            fig_11_aqsoldb_benchmark(),
            code_panel(
                "07a · Shallow vs. Deep MLP vs. Random Forest",
                '''_, np_wide, *_, rmse_wide, r2_wide = train_mlp(
    X_tr_s, X_va_s, X_te_s, [17, 256, 1])
_, np_deep, *_, rmse_deep, r2_deep = train_mlp(
    X_tr_s, X_va_s, X_te_s, [17, 96, 64, 32, 1])

rf = RandomForestRegressor(
    n_estimators=100, random_state=SEED
).fit(X_tr, y_tr)''',
                '''Shallow Wide [17->256->1]      ( 4,865p) RMSE=1.377 | R²=0.660
Deep Narrow  [17->96->64->32->1](10,049p) RMSE=1.348 | R²=0.674
Random Forest (100 trees)                RMSE=1.185 | R²=0.748''',
                badge="CELL 29", accent=CORAL, font_size=12.2
            ),
            "HONEST BASELINE",
            "Depth beats width (1.348 vs 1.377), yet RF (1.185) still leads on 9.5k × 17D tabular features—neural nets shine on scale or multi-task.",
            "在 AqSolDB 实测中，三层深窄网络 [17→96→64→32→1] (RMSE=1.348, R²=0.674) 优于单层浅宽 [17→256→1] (RMSE=1.377, R²=0.660)，证明了逐层抽象的优势。但 100 棵树随机森林取得 RMSE=1.185 (R²=0.748) 仍然领先——在万条以内的人工表格特征上树模型仍是王者，深度学习要在 27.5 万样本 (ElemNet) 或图像/多任务场景才展现绝对统治力。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "Hard-Parameter-Sharing Multi-Task Learning",
            "Predicting bandgap and formation energy jointly on scarce crystal data",
            "NOMAD (Al,Ga,In)₂O₃ · n_train = 120 · 16 → 64 → 32 trunk · target StandardScaler",
            PARTS,
            "第四部分展示神经网络相对单输出树模型的独门绝技——硬参数共享多任务学习：在仅有 120 条晶体的小样本透明导电氧化物数据集上同时预测带隙和形成能。",
            12, total
        ),
        split_slide(
            "Multi-Task TCO: Joint Bandgap & Formation Energy",
            fig_13_multitask_tco(),
            code_panel(
                "07a · MultiTaskMLP & Target Standardization",
                '''class MultiTaskMLP(nn.Module):
    def __init__(self, d_in, out_dim=2):
        super().__init__()
        self.trunk = nn.Sequential(
            nn.Linear(d_in, 64), nn.SiLU(),
            nn.Linear(64, 32), nn.SiLU())
        self.head = nn.Linear(32, out_dim)

loss = (F.mse_loss(pred[:, 0], y[:, 0])
      + LAMBDA_FE * F.mse_loss(pred[:, 1], y[:, 1]))''',
                '''Single-Task MLP       | E_g R²=0.921 | dH_f R²=0.576
Unscaled Multi-Task   | E_g R²=0.917 | dH_f R²=0.458 (drowned!)
Scaled Multi-Task MLP | E_g R²=0.922 | dH_f R²=0.627 (both lifted)''',
                badge="CELL 34–37", accent=NAVY, font_size=12.2
            ),
            "TARGET SCALING",
            "On 120 TCO crystals (16D), E_g std (1.066) dwarfs dH_f (0.098) by ~10.9×; scaling both targets lifts dH_f R² from 0.458 to 0.627.",
            "NOMAD (Al,Ga,In)2O3 数据集训练集仅 120 条晶体、测试集 2,280 条，输入为 16 维（10 维成分/晶格 + 6 维 spacegroup 独热编码）。因为带隙标准差 1.066 eV 比形成能 0.098 eV/atom 大约 10.9 倍，直接相加未标准化损失会让形成能 R² 从单任务 0.576 跌至 0.458；双目标标准化后形成能 R² 跃升至 0.627，带隙也微升至 0.922。",
            13, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 07a",
            [
                ("01 · FOLDING", "Nonlinearity & XOR", ["No σ(z) → 2.38e-07 collapse", "3L Lin 1.4736 vs ReLU 0.0016", "2 ReLUs fold XOR to (0.5, 0)"], NAVY),
                ("02 · AUTOGRAD", "UAP & Gradients", ["M=48 hinges → 0.0146 eV MAE", "Update inside torch.no_grad()", "Always call .grad.zero_()"], CORAL),
                ("03 · TABULAR", "AqSolDB Benchmark", ["Fit scaler strictly on X_tr", "Scaling: 1.696 → 1.348 RMSE", "Deep 1.348 vs Wide 1.377 vs RF 1.185"], NAVY),
                ("04 · MULTI-TASK", "NOMAD TCO (n=120)", ["16 → 64 → 32 shared trunk", "Scale targets (10.9× std gap)", "Scaled MT: dH_f R² 0.576→0.627"], CORAL),
            ],
            "NEXT LECTURE · 07b",
            "07b_deep_training_dynamics_and_uncertainty.ipynb — Manual Backprop, Kaiming/BN & MC Dropout OOD Alerts",
            "PRACTICE",
            "Complete Exercises 07a-1 (bivariate Yalkowsky), 07a-2 (solubility classifier), and 07a-3 (N=160 TCO multi-task).",
            "总结今天 07a 四大要点：非线性折叠是深度的灵魂、手动循环严防梯度累加、表格小数据上科学对比树模型、多任务学习前必须标准化多目标。课后请完成 07a-1 到 07a-3 练习，下一节 07b 我们将打开反向传播黑箱并加上不确定性护栏！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "07a · MLP Foundations, Space Folding & Multi-Task Learning — AI for Materials Science",
        "Slide Overview · 07a MLP Foundations & Multi-Task",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
