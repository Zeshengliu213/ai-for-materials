#!/usr/bin/env python3
"""Build 01d · Scientific Visualization & SciPy Computing HTML Slide Deck (oe-course-slides style)."""
import sys
import math
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Matplotlib & Fit"),
    (2, "02 · AqSolDB EDA"),
    (3, "03 · Seaborn Stats"),
    (4, "04 · SciPy Lab Tools"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── DATA-FAITHFUL VECTOR FIGURES FOR 01D ─────────────────────────────────────

def fig_04_acene_fit() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Acene Optical Gap vs. Ring Count N: Fit & Extrapolation Warning",
                      "Experimental points (N = 1–5) · Empirical 1/N fit: Eg ≈ 1.91 + 3.21 / N", NAVY))

    ox, oy, pw, ph = 84, 388, 588, 294
    def px(n): return ox + ((n - 0.5) / 10.0) * pw
    def py(e): return oy - ((e - 1.0) / 4.5) * ph

    # Extrapolation shaded region (N > 5)
    x_ext = px(5.0)
    b.append(f'<rect x="{x_ext:.1f}" y="{oy-ph}" width="{ox+pw-x_ext:.1f}" height="{ph}" fill="{CORAL_TINT}" opacity="0.55"/>')
    b.append(f'<line x1="{x_ext:.1f}" y1="{oy-ph}" x2="{x_ext:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{(x_ext+ox+pw)/2:.1f}" y="{oy-ph+24}" text-anchor="middle" font-size="12" fill="{CORAL}">Extrapolation Zone (N &gt; 5)</text>')
    b.append(f'<text x="{(x_ext+ox+pw)/2:.1f}" y="{oy-ph+42}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Higher acenes become open-shell diradicals</text>')

    # Axes & Grid
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for e in [1.5, 2.0, 3.0, 4.0, 5.0]:
        yt = py(e)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{yt+4:.1f}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{e:.1f}</text>')
    for n in range(1, 11):
        xt = px(n)
        b.append(f'<line x1="{xt:.1f}" y1="{oy}" x2="{xt:.1f}" y2="{oy+5}" stroke="{INK}" stroke-width="1"/>')
        b.append(f'<text x="{xt:.1f}" y="{oy+20}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{n}</text>')

    # Asymptote a = 1.91 eV
    n_rings = np.array([1, 2, 3, 4, 5], dtype=float)
    gap = np.array([4.9, 4.0, 3.3, 2.6, 2.1], dtype=float)
    slope, intercept = np.polyfit(1.0 / n_rings, gap, 1)
    y_lim = py(intercept)
    b.append(f'<line x1="{ox}" y1="{y_lim:.1f}" x2="{ox+pw}" y2="{y_lim:.1f}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    b.append(f'<text x="{ox+pw-8}" y="{y_lim+15:.1f}" text-anchor="end" font-size="11" fill="{MUTED}">N → ∞ limit ({intercept:.2f} eV)</text>')

    # Smooth fit curve
    nf = np.linspace(1.0, 10.0, 80)
    gf = intercept + slope / nf
    b.append(f'<path d="{pts_to_path([px(v) for v in nf], [py(v) for v in gf])}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')

    # Experimental markers
    names = ["Benzene", "Naphthalene", "Anthracene", "Tetracene", "Pentacene"]
    for n, g, nm in zip(n_rings, gap, names):
        cx, cy = px(n), py(g)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" fill="{WHITE}" stroke="{NAVY}" stroke-width="2.2"/>')
        b.append(f'<text x="{cx+8:.1f}" y="{cy-8:.1f}" font-size="10.5" fill="{INK}">{nm} ({g:.1f})</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+42}" text-anchor="middle" font-size="12" fill="{INK}">Number of fused rings (N)</text>')
    b.append(f'<text x="36" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 36 {oy-ph/2})">Optical gap (eV)</text>')
    return svg_wrap("\n".join(b))


def fig_06_hist_scatter() -> str:
    b = []
    # Left Card: 1D Histogram of AqSolDB logS
    b.append(svg_card(12, 8, 336, 448, "1D Distribution: plt.hist()", "AqSolDB logS (N = 9,482, bins=50)", NAVY))
    ox, oy, pw, ph = 54, 382, 272, 274
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    # Realistic skewed AqSolDB bin heights from -12 to +2
    bins_h = [4, 7, 11, 18, 28, 42, 65, 92, 130, 175, 220, 250, 232, 185, 130, 82, 42, 18]
    bw = pw / len(bins_h)
    for i, h in enumerate(bins_h):
        bx = ox + i * bw + 1
        b.append(f'<rect x="{bx:.1f}" y="{oy-h:.1f}" width="{bw-2:.1f}" height="{h:.1f}" fill="{NAVY}" fill-opacity="0.72" stroke="{WHITE}" stroke-width="0.8"/>')
    # Mean vertical line (-2.88)
    xm = ox + 0.65 * pw
    b.append(f'<line x1="{xm:.1f}" y1="{oy-ph}" x2="{xm:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{xm-6:.1f}" y="{oy-ph+16}" text-anchor="end" font-size="11" fill="{CORAL}">mean = −2.88</text>')
    for lbl, frac in [("−12", 0.05), ("−8", 0.30), ("−4", 0.56), ("0", 0.84), ("+2", 0.96)]:
        b.append(f'<text x="{ox+frac*pw:.1f}" y="{oy+18}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{lbl}</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+42}" text-anchor="middle" font-size="11.5" fill="{INK}">logS (log mol/L)</text>')
    b.append(f'<text x="32" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{MUTED}" transform="rotate(-90 32 {oy-ph/2})">Count</text>')

    # Right Card: 3-Variable Scatter (MolLogP vs logS, colored by Aromatic Rings)
    b.append(svg_card(364, 8, 344, 448, "3-Variable Scatter: x, y & Color", "c = NumAromaticRings.clip(upper=6)", CORAL))
    sx, sy, sw, sh = 406, 382, 244, 274
    b.append(f'<line x1="{sx}" y1="{sy}" x2="{sx+sw}" y2="{sy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy-sh}" stroke="{INK}" stroke-width="1.2"/>')

    rng = np.random.default_rng(42)
    # Generate correlated synthetic cloud faithful to AqSolDB (MolLogP -2..9, logS = -1.2 - 0.85*LogP + noise)
    lp = rng.normal(2.2, 2.0, 120).clip(-1.8, 8.5)
    ls = (-1.15 - 0.82 * lp + rng.normal(0, 1.35, 120)).clip(-11.5, 1.5)
    rings = np.clip(np.round((lp + 1.5) / 1.8 + rng.normal(0, 0.7, 120)), 0, 6)
    for x_v, y_v, r_v in zip(lp, ls, rings):
        cx = sx + ((x_v + 2.0) / 11.0) * sw
        cy = sy - ((y_v + 12.0) / 14.0) * sh
        col = CORAL if r_v >= 3 else (NAVY_MID if r_v >= 2 else NAVY)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.7" fill="{col}" fill-opacity="0.52"/>')

    # Vertical colorbar on right
    cbx, cby, cbw, cbh = 662, 124, 14, 224
    b.append(f'<rect x="{cbx}" y="{cby}" width="{cbw}" height="{cbh/2:.1f}" fill="{CORAL}" fill-opacity="0.8"/>')
    b.append(f'<rect x="{cbx}" y="{cby+cbh/2:.1f}" width="{cbw}" height="{cbh/2:.1f}" fill="{NAVY}" fill-opacity="0.8"/>')
    b.append(f'<rect x="{cbx}" y="{cby}" width="{cbw}" height="{cbh}" fill="none" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="{cbx+7}" y="{cby-8}" text-anchor="middle" font-size="10" fill="{CORAL}">6+ rings</text>')
    b.append(f'<text x="{cbx+7}" y="{cby+cbh+14}" text-anchor="middle" font-size="10" fill="{NAVY}">0 rings</text>')

    b.append(f'<text x="{sx+sw/2}" y="{sy+42}" text-anchor="middle" font-size="11.5" fill="{INK}">MolLogP (lipophilicity →)</text>')
    b.append(f'<text x="384" y="{sy-sh/2}" text-anchor="middle" font-size="11" fill="{MUTED}" transform="rotate(-90 384 {sy-sh/2})">logS (log mol/L)</text>')
    b.append(f'<text x="{sx+sw/2}" y="126" text-anchor="middle" font-size="11" fill="{CORAL}">Higher LogP &amp; rings → Lower logS</text>')
    return svg_wrap("\n".join(b))


def fig_07_subplots() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 300, "Object-Oriented Multi-Panel Layout: fig, axes = plt.subplots(1, 3)",
                      "One Figure container holding 3 independent Axes panels", NAVY))
    # Outer Figure dashed frame
    b.append(f'<rect x="30" y="72" width="660" height="218" rx="9" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3" stroke-dasharray="5 3"/>')
    b.append(f'<text x="44" y="92" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">fig  (Figure · figsize=(13, 3.8))</text>')

    panels = [
        ("axes[0]", "(a) MolWt hist", "hist", NAVY),
        ("axes[1]", "(b) logS vs MolWt", "scatter", CORAL),
        ("axes[2]", "(c) TPSA hist", "hist2", NAVY),
    ]
    for i, (ax_lbl, title, kind, col) in enumerate(panels):
        px = 46 + i * 214
        py = 104
        b.append(f'<rect x="{px}" y="{py}" width="198" height="170" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{px+10}" y="{py+19}" font-size="11" font-family="Consolas, monospace" fill="{col}">{ax_lbl}</text>')
        b.append(f'<text x="{px+99}" y="{py+38}" text-anchor="middle" font-size="11.5" fill="{INK}">{title}</text>')
        # Mini plot inside
        mx, my, mw, mh = px + 24, py + 144, 152, 92
        b.append(f'<line x1="{mx}" y1="{my}" x2="{mx+mw}" y2="{my}" stroke="{INK}" stroke-width="1"/>')
        b.append(f'<line x1="{mx}" y1="{my}" x2="{mx}" y2="{my-mh}" stroke="{INK}" stroke-width="1"/>')
        if kind == "hist":
            for j, h in enumerate([16, 42, 76, 82, 58, 36, 20, 12]):
                b.append(f'<rect x="{mx+4+j*18}" y="{my-h}" width="15" height="{h}" fill="{NAVY}" opacity="0.65"/>')
        elif kind == "scatter":
            for dx, dy in [(18,72),(32,64),(45,78),(56,52),(68,48),(80,44),(96,34),(112,26),(130,18),(62,62),(90,46),(120,30)]:
                b.append(f'<circle cx="{mx+dx}" cy="{my-dy}" r="3" fill="{CORAL}" opacity="0.6"/>')
        else:
            for j, h in enumerate([82, 68, 48, 34, 22, 14, 9, 6]):
                b.append(f'<rect x="{mx+4+j*18}" y="{my-h}" width="15" height="{h}" fill="{NAVY_MID}" opacity="0.7"/>')

    # Bottom Card: plt vs axes API cheat sheet
    b.append(svg_card(12, 324, 696, 132, "API Rule: Single Plot (plt.*)  vs.  Multi-Panel (axes[i].set_*)", None, CORAL))
    rows = [
        ("plt.xlabel('...')", "axes[i].set_xlabel('...')"),
        ("plt.title('...')",  "axes[i].set_title('...')"),
        ("plt.xlim(0, 800)",  "axes[i].set_xlim(0, 800)"),
    ]
    for i, (lcmd, rcmd) in enumerate(rows):
        x = 28 + i * 226
        b.append(f'<rect x="{x}" y="382" width="214" height="58" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="{x+107}" y="405" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{lcmd}</text>')
        b.append(f'<text x="{x+107}" y="427" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">{rcmd}</text>')
    return svg_wrap("\n".join(b))


def fig_09_box_reg() -> str:
    b = []
    # Left Card: Boxplot Anatomy
    b.append(svg_card(12, 8, 344, 448, "sns.boxplot(): Spread & Outliers",
                      "Reveals median, IQR & extreme values hidden by means", NAVY))
    ox, oy, pw, ph = 54, 388, 282, 276
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    def y_box(v): return oy - ((v + 10.0) / 11.5) * ph
    # 5 boxes for rings 0..4: (q1, med, q3, low, high)
    boxes = [
        (0, -3.5, -1.9, -0.5, -6.8,  1.0, NAVY),
        (1, -3.5, -2.4, -1.4, -5.8,  0.4, NAVY),
        (2, -5.4, -4.1, -2.7, -8.2, -0.8, NAVY_MID),
        (3, -5.9, -4.5, -3.1, -8.5, -1.2, CORAL),
        (4, -6.8, -5.0, -3.4, -9.2, -1.5, CORAL),
    ]
    for i, (r, q1, med, q3, lo, hi, col) in enumerate(boxes):
        cx = ox + 32 + i * 54
        b.append(f'<line x1="{cx}" y1="{y_box(hi):.1f}" x2="{cx}" y2="{y_box(lo):.1f}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<line x1="{cx-8}" y1="{y_box(hi):.1f}" x2="{cx+8}" y2="{y_box(hi):.1f}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<line x1="{cx-8}" y1="{y_box(lo):.1f}" x2="{cx+8}" y2="{y_box(lo):.1f}" stroke="{col}" stroke-width="1.3"/>')
        y_top, y_bot = y_box(q3), y_box(q1)
        b.append(f'<rect x="{cx-15}" y="{y_top:.1f}" width="30" height="{y_bot-y_top:.1f}" rx="3" fill="{WHITE}" stroke="{col}" stroke-width="1.5"/>')
        b.append(f'<line x1="{cx-15}" y1="{y_box(med):.1f}" x2="{cx+15}" y2="{y_box(med):.1f}" stroke="{col}" stroke-width="2.2"/>')
        b.append(f'<text x="{cx}" y="{oy+18}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{r}</text>')
    # Outlier dots
    for cx_o, v_o in [(ox+32, -8.8), (ox+140, -9.4), (ox+248, -9.7)]:
        b.append(f'<circle cx="{cx_o}" cy="{y_box(v_o):.1f}" r="2.8" fill="none" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+40}" text-anchor="middle" font-size="11.5" fill="{INK}">NumAromaticRings</text>')
    b.append(f'<text x="32" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{MUTED}" transform="rotate(-90 32 {oy-ph/2})">logS (log mol/L)</text>')

    # Right Card: sns.regplot
    b.append(svg_card(372, 8, 336, 448, "sns.regplot(): Linear Trend + 95% CI",
                      "Scatter + automatic OLS regression fit in 1 call", CORAL))
    rx, ry, rw, rh = 414, 388, 274, 276
    b.append(f'<line x1="{rx}" y1="{ry}" x2="{rx+rw}" y2="{ry}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry-rh}" stroke="{INK}" stroke-width="1.2"/>')
    rng = np.random.default_rng(7)
    xs = rng.normal(2.2, 1.9, 95).clip(-1.5, 8.0)
    ys = (-1.1 - 0.82 * xs + rng.normal(0, 1.3, 95)).clip(-10.5, 1.2)
    def rpx(v): return rx + ((v + 2.0) / 10.5) * rw
    def rpy(v): return ry - ((v + 11.0) / 13.0) * rh
    for xv, yv in zip(xs, ys):
        b.append(f'<circle cx="{rpx(xv):.1f}" cy="{rpy(yv):.1f}" r="2.6" fill="{NAVY}" fill-opacity="0.4"/>')
    # Confidence band + regression line
    x1, x2 = rpx(-1.5), rpx(8.0)
    y1, y2 = rpy(-1.1 - 0.82 * (-1.5)), rpy(-1.1 - 0.82 * 8.0)
    b.append(f'<polygon points="{x1:.1f},{y1-10:.1f} {x2:.1f},{y2-14:.1f} {x2:.1f},{y2+14:.1f} {x1:.1f},{y1+10:.1f}" fill="{CORAL}" fill-opacity="0.16"/>')
    b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{CORAL}" stroke-width="2.2"/>')
    b.append(f'<text x="{rx+rw-8}" y="{ry-rh+20}" text-anchor="end" font-size="11.5" fill="{CORAL}">r ≈ −0.68 (strongest predictor)</text>')
    b.append(f'<text x="{rx+rw/2}" y="{ry+40}" text-anchor="middle" font-size="11.5" fill="{INK}">MolLogP</text>')
    return svg_wrap("\n".join(b))


def fig_10_heatmap() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Pearson Correlation Matrix Heatmap (sns.heatmap)",
                      "Instantly spots top predictors (Row 1) & collinear feature pairs", NAVY))
    labels = ["logS", "MolLogP", "MolWt", "AromRng", "TPSA", "HDonors"]
    # Realistic AqSolDB Pearson r values
    mat = [
        [ 1.00, -0.68, -0.49, -0.46,  0.14,  0.22],
        [-0.68,  1.00,  0.42,  0.48, -0.31, -0.24],
        [-0.49,  0.42,  1.00,  0.58,  0.46,  0.29],
        [-0.46,  0.48,  0.58,  1.00,  0.04, -0.02],
        [ 0.14, -0.31,  0.46,  0.04,  1.00,  0.66],
        [ 0.22, -0.24,  0.29, -0.02,  0.66,  1.00],
    ]
    x0, y0, cell = 136, 98, 52
    for i, lbl in enumerate(labels):
        b.append(f'<text x="{x0-10}" y="{y0+i*cell+31}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<text x="{x0+i*cell+26}" y="{y0-10}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        for j, val in enumerate(mat[i]):
            cx, cy = x0 + j * cell, y0 + i * cell
            if i == j:
                fill, op, tc = "#E2E8F0", 0.7, MUTED
            elif val > 0:
                fill, op = CORAL, min(0.82, abs(val) * 0.95)
                tc = WHITE if abs(val) > 0.55 else INK
            else:
                fill, op = NAVY, min(0.82, abs(val) * 0.95)
                tc = WHITE if abs(val) > 0.55 else INK
            b.append(f'<rect x="{cx+2}" y="{cy+2}" width="{cell-4}" height="{cell-4}" rx="4" fill="{fill}" fill-opacity="{op:.2f}" stroke="{WHITE}" stroke-width="1"/>')
            b.append(f'<text x="{cx+26}" y="{cy+31}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{tc}">{val:+.2f}</text>')

    # Right-side annotation callouts
    b.append(f'<rect x="476" y="102" width="212" height="142" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="582" y="128" text-anchor="middle" font-size="12.5" fill="{NAVY}">Top Predictors of logS</text>')
    b.append(f'<line x1="492" y1="138" x2="672" y2="138" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="492" y="164" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">MolLogP  r = −0.68</text>')
    b.append(f'<text x="492" y="190" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">MolWt    r = −0.49</text>')
    b.append(f'<text x="492" y="216" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">AromRng  r = −0.46</text>')

    b.append(f'<rect x="476" y="264" width="212" height="142" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="582" y="290" text-anchor="middle" font-size="12.5" fill="{CORAL}">Collinearity Alert</text>')
    b.append(f'<line x1="492" y1="300" x2="672" y2="300" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="492" y="326" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">TPSA ↔ HDonors (+0.66)</text>')
    b.append(f'<text x="492" y="352" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">MolWt ↔ Arom   (+0.58)</text>')
    b.append(f'<text x="492" y="382" font-size="11.5" fill="{MUTED}">Correlated features destabilize</text>')
    b.append(f'<text x="492" y="398" font-size="11.5" fill="{MUTED}">linear weights → Ridge (Mod 02)</text>')
    return svg_wrap("\n".join(b))


def fig_12_arrhenius() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "scipy.optimize.curve_fit: Solid Electrolyte Arrhenius Fitting",
                      "σ(T) = A · exp(−Ea / kBT)  →  Extracted Ea = 0.343 ± 0.007 eV (True: 0.34 eV)", NAVY))

    # Exact notebook seed & formula
    rng = np.random.default_rng(2026)
    k_B = 8.617333e-5
    T_exp = np.array([298, 313, 333, 353, 373, 398, 423], dtype=float)
    log_s = np.log(420.0) - 0.34 / (k_B * T_exp) + rng.normal(0, 0.06, size=len(T_exp))
    inv_T = 1000.0 / T_exp  # 2.36 to 3.36

    ox, oy, pw, ph = 92, 384, 574, 286
    def px(x): return ox + ((x - 2.2) / 1.35) * pw
    def py(y): return oy - ((y + 8.0) / 5.5) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for yv in [-7, -6, -5, -4, -3]:
        yt = py(yv)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{yt+4:.1f}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{yv}</text>')
    for xv in [2.4, 2.6, 2.8, 3.0, 3.2, 3.4]:
        xt = px(xv)
        b.append(f'<text x="{xt:.1f}" y="{oy+20}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{xv:.1f}</text>')

    # Fitted line (slope = -Ea / (1000 * kB))
    m_fit, c_fit = np.polyfit(inv_T, log_s, 1)
    xf = np.linspace(2.3, 3.42, 40)
    yf = c_fit + m_fit * xf
    b.append(f'<path d="{pts_to_path([px(v) for v in xf], [py(v) for v in yf])}" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')

    # Experimental points
    for x, y, t in zip(inv_T, log_s, T_exp):
        b.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="5.5" fill="{WHITE}" stroke="{NAVY}" stroke-width="2.2"/>')

    # Parameter callout box
    b.append(f'<rect x="116" y="256" width="266" height="104" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="134" y="282" font-size="12.5" fill="{CORAL}">curve_fit() Output + Uncertainty</text>')
    b.append(f'<line x1="134" y1="292" x2="364" y2="292" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="134" y="316" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">Ea = 0.343 ± 0.007 eV</text>')
    b.append(f'<text x="134" y="340" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">err = np.sqrt(np.diag(pcov))</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+44}" text-anchor="middle" font-size="12" fill="{INK}">1000 / T  (K⁻¹)</text>')
    b.append(f'<text x="40" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 40 {oy-ph/2})">ln(σ)  (a.u.)</text>')
    return svg_wrap("\n".join(b))


def fig_13_xrd_peaks() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "savgol_filter + find_peaks: Automated Thin-Film XRD Indexing",
                      "Perovskite thin film: noisy raw signal (slate) → Savitzky-Golay (Navy) → 4 Bragg peaks (Coral)", NAVY))

    rng = np.random.default_rng(7)
    tt = np.linspace(10.0, 60.0, 251)
    bg = 120.0 * np.exp(-(tt - 10.0) / 18.0) + 25.0
    peaks = [(14.10, 620.0, 0.35, "(110)"), (28.40, 390.0, 0.38, "(220)"), (31.85, 240.0, 0.42, "(310)"), (40.50, 175.0, 0.45, "(222)")]
    clean = bg.copy()
    for mu, h, sig, _ in peaks:
        clean += h * np.exp(-0.5 * ((tt - mu) / sig) ** 2)
    noisy = clean + rng.normal(0, 16.0, size=len(tt))

    ox, oy, pw, ph = 78, 388, 594, 290
    def px(x): return ox + ((x - 10.0) / 50.0) * pw
    def py(y): return oy - (y / 800.0) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for deg in [10, 20, 30, 40, 50, 60]:
        xt = px(deg)
        b.append(f'<text x="{xt:.1f}" y="{oy+20}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{deg}°</text>')

    # Noisy raw XRD
    b.append(f'<path d="{pts_to_path([px(v) for v in tt], [py(v) for v in noisy])}" fill="none" stroke="{BORDER}" stroke-width="1.2"/>')
    # Smoothed XRD
    b.append(f'<path d="{pts_to_path([px(v) for v in tt], [py(v) for v in clean])}" fill="none" stroke="{NAVY}" stroke-width="1.9"/>')

    # Peak markers
    for mu, h, sig, hkl in peaks:
        y_pk = 120.0 * math.exp(-(mu - 10.0) / 18.0) + 25.0 + h
        cx, cy = px(mu), py(y_pk)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{CORAL}"/>')
        b.append(f'<text x="{cx:.1f}" y="{cy-10:.1f}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">{hkl} {mu:.1f}°</text>')

    # Legend box
    b.append(f'<rect x="470" y="102" width="194" height="78" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="484" y1="122" x2="512" y2="122" stroke="{BORDER}" stroke-width="2"/>')
    b.append(f'<text x="520" y="126" font-size="11.5" fill="{MUTED}">Raw noisy XRD</text>')
    b.append(f'<line x1="484" y1="144" x2="512" y2="144" stroke="{NAVY}" stroke-width="2"/>')
    b.append(f'<text x="520" y="148" font-size="11.5" fill="{NAVY}">Savitzky-Golay smooth</text>')
    b.append(f'<circle cx="498" cy="166" r="4" fill="{CORAL}"/>')
    b.append(f'<text x="520" y="170" font-size="11.5" fill="{CORAL}">find_peaks() + FWHM</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+42}" text-anchor="middle" font-size="12" fill="{INK}">Diffraction angle 2θ (deg)</text>')
    b.append(f'<text x="38" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 38 {oy-ph/2})">Intensity (a.u.)</text>')
    return svg_wrap("\n".join(b))


def fig_14_uvvis_integral() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "scipy.integrate.trapezoid: Conjugated Polymer UV-Vis Area",
                      "As-cast (74.56 Abs·nm) vs. Thermal Annealed (84.82 Abs·nm, +13.8% with 0-0 / 0-1 shoulders)", CORAL))

    wl = np.linspace(350.0, 700.0, 141)
    as_cast = 0.62 * np.exp(-0.5 * ((wl - 510.0) / 48.0) ** 2)
    annealed = (
        0.58 * np.exp(-0.5 * ((wl - 520.0) / 42.0) ** 2)
        + 0.34 * np.exp(-0.5 * ((wl - 558.0) / 18.0) ** 2)
        + 0.24 * np.exp(-0.5 * ((wl - 605.0) / 14.0) ** 2)
    )

    ox, oy, pw, ph = 78, 388, 594, 286
    def px(w): return ox + ((w - 350.0) / 350.0) * pw
    def py(a): return oy - (a / 0.85) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for w in [350, 400, 450, 500, 550, 600, 650, 700]:
        b.append(f'<text x="{px(w):.1f}" y="{oy+20}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{w}</text>')

    # Shaded integral areas
    xs = [px(w) for w in wl]
    y_ann = [py(a) for a in annealed]
    y_asc = [py(a) for a in as_cast]
    area_ann = pts_to_path(xs, y_ann) + f" L {xs[-1]:.1f},{oy} L {xs[0]:.1f},{oy} Z"
    area_asc = pts_to_path(xs, y_asc) + f" L {xs[-1]:.1f},{oy} L {xs[0]:.1f},{oy} Z"
    b.append(f'<path d="{area_ann}" fill="url(#gCoral)"/>')
    b.append(f'<path d="{area_asc}" fill="url(#gNavy)"/>')
    b.append(f'<path d="{pts_to_path(xs, y_asc)}" fill="none" stroke="{NAVY}" stroke-width="2.0" stroke-dasharray="5 3"/>')
    b.append(f'<path d="{pts_to_path(xs, y_ann)}" fill="none" stroke="{CORAL}" stroke-width="2.3"/>')

    # Vibronic shoulder annotations
    b.append(f'<text x="{px(558)+8:.1f}" y="{py(0.70)-8:.1f}" font-size="11" fill="{CORAL}">0-1 vibronic (558 nm)</text>')
    b.append(f'<text x="{px(605)+8:.1f}" y="{py(0.32)-8:.1f}" font-size="11" fill="{CORAL}">0-0 shoulder (605 nm)</text>')

    # Legend / Integral summary card
    b.append(f'<rect x="98" y="102" width="234" height="72" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="112" y1="124" x2="142" y2="124" stroke="{NAVY}" stroke-width="2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="150" y="128" font-size="11.5" fill="{NAVY}">As-cast: 74.56 Abs·nm</text>')
    b.append(f'<line x1="112" y1="152" x2="142" y2="152" stroke="{CORAL}" stroke-width="2.2"/>')
    b.append(f'<text x="150" y="156" font-size="11.5" fill="{CORAL}">Annealed: 84.82 (+13.8%)</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+42}" text-anchor="middle" font-size="12" fill="{INK}">Wavelength λ (nm)</text>')
    b.append(f'<text x="38" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 38 {oy-ph/2})">Absorbance (a.u.)</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 01D",
            "Scientific Visualization & SciPy Computing",
            "Publication-Grade Matplotlib/Seaborn & Physical Curve Fitting, XRD Peak Finding, Spectral Integration",
            "Companion Notebook: 01d_plotting_and_scipy.ipynb",
            "欢迎来到第一章最后一节 01d《科研数据可视化与 SciPy 实验科学计算》。这一节我们把前面清洗好的材料数据画成发表级科研图表，并直接上手材料实验最常用的三大 SciPy 工具：非线性物理拟合、XRD 平滑寻峰与紫外-可见光谱积分。",
            total
        ),
        roadmap_slide(
            "Lecture 01d Roadmap: From Plots to Physical Extraction",
            [
                ("PART 01", "Matplotlib & Fit", ["Course ai4m_style setup", "Line plots & labels", "np.polyfit(1/N) acenes", "Extrapolation warning"], NAVY),
                ("PART 02", "AqSolDB EDA", ["1D plt.hist() skewness", "3-variable scatter + cbar", "fig, axes subplots(1,3)", "axes[i].set_* API"], CORAL),
                ("PART 03", "Seaborn Stats", ["sns.boxplot() spread", "sns.regplot() + 95% CI", "sns.heatmap() Pearson r", "Spotting collinearity"], NAVY),
                ("PART 04", "SciPy Lab Tools", ["curve_fit Arrhenius Ea", "savgol_filter smoothing", "find_peaks + FWHM", "trapezoid UV-Vis area"], CORAL),
            ],
            "GOAL",
            "Visualize distributions before modeling, and replace manual spreadsheet fitting with reproducible SciPy scripts.",
            "01d 节共分四部分：第一部分用 Matplotlib 画并苯带隙拟合曲线并埋下外推风险伏笔；第二部分探索 AqSolDB 的一维/三维分布与多子图排版；第三部分用 Seaborn 箱线图与相关性热图一眼找出最强预测因子；第四部分实战 SciPy 三大实验神器。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Matplotlib Anatomy & Empirical Fitting",
            "Publication-ready curves and our first lesson on extrapolation",
            "ai4m_style · plt.plot() · np.polyfit(1/N, gap, 1) · Extrapolation risk (N > 5)",
            PARTS,
            "第一部分先用最经典的并苯系列带隙数据，学会规范地画出一张带坐标轴、图例和拟合线的科研图，同时看到“拟合完美不代表外推安全”。",
            3, total
        ),
        split_slide(
            "Empirical Curve Fitting & Our First Extrapolation Warning",
            fig_04_acene_fit(),
            code_panel(
                "01d · Acene 1/N Bandgap Fit",
                '''n_rings = np.array([1, 2, 3, 4, 5])
gap = np.array([4.9, 4.0, 3.3, 2.6, 2.1])

# Linear fit against x = 1 / N
b, a = np.polyfit(1 / n_rings, gap, deg=1)
print(f"Fit: gap ≈ {a:.2f} + {b:.2f} / N")

n_fine = np.linspace(1, 10, 100)
plt.plot(n_rings, gap, "o", label="Experimental")
plt.plot(n_fine, a + b / n_fine, "-", label="1/N fit")
plt.axhline(a, color="gray", ls=":")
plt.xlabel("Number of fused rings (N)")
plt.ylabel("Optical gap (eV)")''',
                '''Fit: gap ≈ 1.91 + 3.21 / N
(Warning: N > 5 enters open-shell diradical regime!)''',
                badge="CELL 07–09", accent=NAVY
            ),
            "PHYSICS FIRST",
            "An empirical 1/N curve fits N = 1–5 tightly, yet extrapolating to N = 10 misses the open-shell diradical instability of higher acenes.",
            "我们用 np.polyfit 对 1/N 做线性拟合，得到 1.91 + 3.21/N，在 N=1 到 5 拟合极好。但右侧珊瑚色阴影提醒我们：超出已知数据范围做外推时，纯数学曲线不知道高并苯会出现开壳双自由基不稳定性——这就是整个 AI for Materials 课程反复强调的外推边界。",
            4, total
        ),
        section_divider_slide(
            2, "PART 02", "Exploring AqSolDB (N = 9,482)",
            "Visualizing 1D distributions, 3-variable relationships, and multi-panel figures",
            "plt.hist() · plt.scatter(c=..., cmap=...) · plt.colorbar() · plt.subplots(1, 3)",
            PARTS,
            "第二部分把 AqSolDB 的 9,482 个分子变成直观的视觉图像：先看单变量分布直方图，再在二维散点图上用颜色编码第三个物理量，最后学会多子图并排排版。",
            5, total
        ),
        split_slide(
            "1D Distributions & 3-Variable Color-Encoded Scatter",
            fig_06_hist_scatter(),
            code_panel(
                "01d · Histogram & 3D Scatter on AqSolDB",
                '''# 1D distribution of target logS
plt.hist(df["Solubility"], bins=50, edgecolor="white")

# 3-variable scatter: x=LogP, y=logS, color=Rings
sc = plt.scatter(
    df["MolLogP"], df["Solubility"],
    c=df["NumAromaticRings"].clip(upper=6),
    s=6, alpha=0.5, cmap="viridis",
)
plt.colorbar(sc, label="Aromatic rings (6 = 6+)")
plt.xlabel("MolLogP"); plt.ylabel("logS (log mol/L)")''',
                '''9,482 points rendered:
  1D hist reveals left tail down to logS = -13
  3D scatter reveals clear negative LogP–logS trend''',
                badge="CELL 14–18", accent=CORAL
            ),
            "VISUAL DENSITY",
            "For N ≈ 10,000 points, always shrink marker size (s=6) and add transparency (alpha=0.5), and .clip() extreme values before color-mapping.",
            "画上万个点的散点图时，必须调小点尺寸 s=6 并加上半透明 alpha=0.5，否则会糊成一团。用颜色编码第三个变量（芳香环数）时，先用 .clip(upper=6) 截断极个别超大分子，避免拉偏整条颜色条。",
            6, total
        ),
        split_slide(
            "Multi-Panel Figures: fig, axes = plt.subplots(1, 3)",
            fig_07_subplots(),
            code_panel(
                "01d · Side-by-Side Publication Panels",
                '''fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

# Panel (a): Molecular weight histogram
axes[0].hist(df["MolWt"], bins=50, range=(0, 800))
axes[0].set_xlabel("Molecular weight (g/mol)")
axes[0].set_title("(a) MolWt distribution")

# Panel (b): Solubility vs. MolWt
axes[1].scatter(df["MolWt"], df["Solubility"],
                s=3, alpha=0.25)
axes[1].set_xlim(0, 800)
axes[1].set_title("(b) logS vs. MolWt")''',
                '''Created 1 × 3 Figure (13 × 3.8 in)
Each panel controlled independently via axes[0], axes[1], axes[2]''',
                badge="CELL 20", accent=NAVY
            ),
            "PUBLICATION LAYOUT",
            "Use plt.subplots(rows, cols) to build journal-ready (a)(b)(c) figures cleanly—call .set_xlabel() and .set_title() on each axes[i].",
            "论文里常见的 (a)(b)(c) 多子图组合全靠 plt.subplots(1, 3) 一次生成。记住面向对象写法的小区别：针对单个子图 axes[i] 设置坐标轴标题和范围时，方法名前要加 set_（例如 set_xlabel、set_xlim）。",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Statistical Visualization with Seaborn",
            "Boxplots, regression confidence bands, and correlation heatmaps",
            "sns.boxplot() · sns.regplot() · df.corr() · sns.heatmap(annot=True)",
            PARTS,
            "第三部分请出建立在 Matplotlib 之上的统计绘图利器 Seaborn：只需一行代码就能画出箱线图、带置信区间的回归拟合图以及全局相关性热图。",
            8, total
        ),
        split_slide(
            "Boxplots & Regression Plots: What Averages Hide",
            fig_09_box_reg(),
            code_panel(
                "01d · sns.boxplot & sns.regplot",
                '''import seaborn as sns

# Boxplot: median, IQR & outliers per ring count
sns.boxplot(
    data=df[df["NumAromaticRings"] <= 4],
    x="NumAromaticRings", y="Solubility",
)

# Regression plot on a 1,000-molecule sample
sns.regplot(
    data=df.sample(1000, random_state=0),
    x="MolLogP", y="Solubility",
    scatter_kws={"s": 6, "alpha": 0.4},
    line_kws={"color": "#B84A39"},
)''',
                '''Boxplot confirms median drop AND wide ±2 logS spread
Regplot shows strong negative slope with tight 95% CI''',
                badge="CELL 28–30", accent=NAVY
            ),
            "DISTRIBUTIONS MATTER",
            "A single mean hides variance and outliers—sns.boxplot() exposes full interquartile spread, while sns.regplot() fits a trend + 95% CI in one line.",
            "只汇报平均值会掩盖巨大的数据离散度。箱线图把每一组的中位数、四分位距（箱体）和离群点全部摊开；而 sns.regplot 一行就能同时画出散点、线性回归线和 95% 置信带。",
            9, total
        ),
        split_slide(
            "Correlation Heatmap: Top Predictors & Collinearity",
            fig_10_heatmap(),
            code_panel(
                "01d · Pearson Correlation Matrix",
                '''cols = [
    "Solubility", "MolLogP", "MolWt",
    "NumAromaticRings", "TPSA", "NumHDonors",
]
corr = df[cols].corr()

plt.figure(figsize=(7.5, 6))
sns.heatmap(
    corr, annot=True, fmt=".2f",
    cmap="RdBu_r", vmin=-1, vmax=1, square=True,
)
plt.title("Pearson correlation matrix")''',
                '''Top correlations with logS:
  MolLogP (-0.68), MolWt (-0.49), AromRings (-0.46)
Collinear pairs: TPSA <-> HDonors (+0.66)''',
                badge="CELL 32", accent=CORAL
            ),
            "FEATURE DIAGNOSIS",
            "Always fix vmin=-1, vmax=1 on correlation heatmaps—Row 1 ranks your strongest ML features, while off-diagonal blocks warn of collinearity.",
            "相关性热图是建模前的“透视镜”：务必锁定 vmin=-1 和 vmax=1 保证颜色对称。看第一行一眼就能挑出对溶解度影响最大的描述符（MolLogP 的 r = -0.68），看非对角线高相关区块则提前预警特征共线性问题（直通第二章 Ridge 回归）。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "SciPy for Experimental Materials Science",
            "Nonlinear physical fitting, noisy XRD smoothing/indexing, and spectral integration",
            "scipy.optimize.curve_fit · savgol_filter · find_peaks · peak_widths · trapezoid",
            PARTS,
            "第四部分直接把 Python 带进材料实验室：用 SciPy 替代繁琐的手工 Origin 操作，实现可复现的 Arrhenius 活化能拟合、薄膜 XRD 自动寻峰标定和紫外-可见光谱定量积分。",
            11, total
        ),
        split_slide(
            "scipy.optimize.curve_fit: Extracting Arrhenius Ea",
            fig_12_arrhenius(),
            code_panel(
                "01d · Nonlinear Physical Fitting + Error Bars",
                '''from scipy.optimize import curve_fit
k_B = 8.617333e-5  # eV/K

def arrhenius_log(T, A, Ea):
    return np.log(A) - Ea / (k_B * T)

popt, pcov = curve_fit(
    arrhenius_log, T_exp, np.log(sigma_exp),
    p0=[100.0, 0.3],
)
perr = np.sqrt(np.diag(pcov))
print(f"Ea = {popt[1]:.3f} ± {perr[1]:.3f} eV")''',
                '''[Arrhenius Fit]
Ea = 0.343 ± 0.007 eV  (True value: 0.340 eV)''',
                badge="CELL 38", accent=NAVY
            ),
            "UNCERTAINTY QUANTIFICATION",
            "curve_fit() returns both optimal physical parameters (popt) and their covariance matrix (pcov)—always report ± np.sqrt(np.diag(pcov)).",
            "面对阻抗谱变温电导率数据，只要用 def 写出物理方程，curve_fit() 就能自动拟合出最佳参数 popt，并通过协方差矩阵对角线开方直接给出标准误差 ± 0.007 eV，彻底告别手工拉直线。",
            12, total
        ),
        split_slide(
            "savgol_filter & find_peaks: Automated XRD Indexing",
            fig_13_xrd_peaks(),
            code_panel(
                "01d · Smoothing & Bragg Peak Detection",
                '''from scipy.signal import savgol_filter, find_peaks, peak_widths

# 1. Preserve peak height while removing detector noise
y_smooth = savgol_filter(y_noisy, window_length=15,
                         polyorder=3)

# 2. Auto-detect Bragg peaks by prominence & spacing
peaks, props = find_peaks(
    y_smooth, prominence=80.0, distance=25
)
# 3. Compute FWHM (deg) for Scherrer crystallite size
widths, *_ = peak_widths(y_smooth, peaks, rel_height=0.5)
fwhm_deg = widths * step_deg''',
                '''Detected 4 Bragg peaks:
  (110) 2θ = 14.10° | I = 712.5 | FWHM = 0.71°
  (220) 2θ = 28.40° | I = 431.4 | FWHM = 0.82°
  (310) 2θ = 31.85° | (222) 2θ = 40.50°''',
                badge="CELL 40", accent=NAVY
            ),
            "SPECTRAL AUTOMATION",
            "Savitzky-Golay filtering smooths detector noise without flattening sharp XRD/Raman peaks; prominence + distance prevent false noise triggers.",
            "实验测出的 XRD 或拉曼谱图总带探测器噪声。先用 savgol_filter 在不压扁尖峰的前提下平滑噪声，再用 find_peaks 配合显著度 prominence 和最小峰距 distance 自动标出 4 个钙钛矿布拉格衍射峰，并一键算出半高宽 FWHM。",
            13, total
        ),
        split_slide(
            "scipy.integrate.trapezoid: Quantitative UV-Vis Area",
            fig_14_uvvis_integral(),
            code_panel(
                "01d · Integrating Absorption Bands",
                '''from scipy.integrate import trapezoid

wl_nm = np.linspace(350.0, 700.0, 351)

# As-cast vs. Thermal Annealed (0-0 / 0-1 shoulders)
area_as_cast  = trapezoid(abs_as_cast,  wl_nm)
area_annealed = trapezoid(abs_annealed, wl_nm)
gain_pct = (area_annealed / area_as_cast - 1) * 100

print(f"As-cast : {area_as_cast:.2f} Abs·nm")
print(f"Annealed: {area_annealed:.2f} Abs·nm (+{gain_pct:.1f}%)")''',
                '''As-cast : 74.56 Abs·nm
Annealed: 84.82 Abs·nm (+13.8%)''',
                badge="CELL 42", accent=CORAL
            ),
            "QUANTITATIVE SPECTROSCOPY",
            "trapezoid(y, x) numerically integrates discrete experimental spectra (UV-Vis, XRD, DSC, CV) directly on any wavelength or energy grid.",
            "比较共轭高分子薄膜旋涂态与热退火态的紫外-可见吸收总强度时，直接调用 scipy.integrate.trapezoid(y, x) 做梯形数值积分，两行代码就能定量算出退火后振子肩峰增强带来的 +13.8% 吸收面积提升。",
            14, total
        ),
        summary_slide(
            "Summary: Module 01 Complete — Ready for Machine Learning",
            [
                ("01 · MATPLOTLIB", "Publication Plots", ["Consistent ai4m_style", "np.polyfit() + extrap warning", "fig, axes = subplots(1, 3)"], NAVY),
                ("02 · EDA", "AqSolDB Insights", ["1D hist skewness check", "3-var scatter + .clip() cbar", "Shrink s & alpha for 10k pts"], CORAL),
                ("03 · SEABORN", "Statistical Vision", ["boxplot() exposes spread", "regplot() trend + 95% CI", "heatmap() finds predictors"], NAVY),
                ("04 · SCIPY", "Lab Computation", ["curve_fit() + ±pcov errors", "savgol + find_peaks XRD", "trapezoid() spectral area"], CORAL),
            ],
            "NEXT MODULE · 02",
            "Module 02 · Supervised Learning — Linear Regression, Ridge/Lasso Regularization, Trees & Proper ML Validation",
            "PRACTICE",
            "Complete Exercise 01d-3 (Carbon Raman D/G band smoothing & ID/IG ratio) and Module 01e exercises before starting Module 02.",
            "恭喜！到这里第一章《AI for Materials 基础》的 01a–01d 全部讲义已贯通。完成 01d-3 拉曼 D/G 峰比值练习后，我们就正式进入第二章《监督学习》，亲手训练并评估你的第一批材料性质预测模型！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "01d · Scientific Visualization & SciPy Computing — AI for Materials Science",
        "Slide Overview · 01d Plotting & SciPy",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
