#!/usr/bin/env python3
"""Build 03a · Dimensionality Reduction & Chemical Space Maps HTML Slide Deck."""
import math
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Curse & PCA"),
    (2, "02 · AqSolDB 17D"),
    (3, "03 · Manifold t-SNE"),
    (4, "04 · Practice & Rules"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 03A ───────────────────────────────────────────

def fig_04_curse() -> str:
    b = []
    # Top Card: Geometric Intuition (2D vs High-D)
    b.append(svg_card(12, 8, 696, 174, "Geometric Intuition: Why High-D Space Empties Out",
                      "Volume concentrates in corners as dimension d grows", NAVY))
    # Left mini-box: 2D unit square
    b.append(f'<rect x="36" y="72" width="180" height="94" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="126" y="92" text-anchor="middle" font-size="12" fill="{NAVY}">d = 2 (Dense Neighbors)</text>')
    rng = np.random.default_rng(7)
    xs2 = 64 + rng.uniform(0, 124, 16)
    ys2 = 102 + rng.uniform(0, 52, 16)
    for xv, yv in zip(xs2, ys2):
        b.append(f'<circle cx="{xv:.1f}" cy="{yv:.1f}" r="3.2" fill="{NAVY}" fill-opacity="0.72"/>')

    # Arrow
    b.append(f'<line x1="230" y1="119" x2="314" y2="119" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="272" y="109" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">d: 2 → 200</text>')

    # Right mini-box: 200D sparse shell
    b.append(f'<rect x="326" y="72" width="360" height="94" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="506" y="92" text-anchor="middle" font-size="12" fill="{CORAL}">d = 200 (Equidistant Sparse Shell)</text>')
    # Ring of equidistant points around center
    cx0, cy0 = 408, 128
    b.append(f'<circle cx="{cx0}" cy="{cy0}" r="26" fill="none" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 3"/>')
    b.append(f'<circle cx="{cx0}" cy="{cy0}" r="3.5" fill="{NAVY}"/>')
    for k in range(8):
        ang = k * math.pi / 4.0
        px = cx0 + 26 * math.cos(ang)
        py = cy0 + 26 * math.sin(ang)
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="{CORAL}" fill-opacity="0.8"/>')
    b.append(f'<text x="462" y="122" font-size="11.5" fill="{INK}">All pairwise distances converge</text>')
    b.append(f'<text x="462" y="142" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">max(D) / min(D) → 1.37</text>')

    # Bottom Card: Quantitative Log-Scale Decay (Verified pdist output)
    b.append(svg_card(12, 198, 696, 260, "Verified Experiment: Pairwise Distance Ratio (n = 200 Uniform Points)",
                      "scipy.spatial.distance.pdist max/min collapses exponentially with d", CORAL))
    dims = [("d = 2", 290.74, NAVY), ("d = 10", 6.56, NAVY_MID), ("d = 50", 1.99, CORAL_MID), ("d = 200", 1.37, CORAL)]
    ox, x_max = 128, 636
    # Log10 scale from 0 (ratio=1) to 2.6 (ratio=400)
    for i, (lbl, val, col) in enumerate(dims):
        y = 274 + i * 44
        frac = math.log10(val) / 2.60
        bw = max(22.0, frac * (x_max - ox))
        b.append(f'<text x="{ox-12}" y="{y+19}" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="{ox}" y="{y+2}" width="{bw:.1f}" height="24" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{ox+bw+10:.1f}" y="{y+19}" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{val:.2f}×</text>')
    b.append(f'<text x="440" y="444" text-anchor="middle" font-size="11.5" fill="{MUTED}">Log10 scale · At d = 200, farthest pair is only 37% farther than nearest pair</text>')
    return svg_wrap("\n".join(b))


def fig_05_pca_svd() -> str:
    b = []
    # Top Card: 2D Correlated Cloud + Orthogonal PC1 / PC2
    b.append(svg_card(12, 8, 696, 294, "PCA Geometric View: Rotating Axes to Maximize Variance",
                      "Eliminates descriptor collinearity via orthogonal principal axes PC1 ⊥ PC2", NAVY))
    ox, oy, pw, ph = 84, 268, 320, 186
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+20}" text-anchor="middle" font-size="11.5" fill="{MUTED}">Scaled MolWt (z-score)</text>')
    b.append(f'<text x="46" y="{oy-ph/2}" text-anchor="middle" font-size="11.5" fill="{MUTED}" transform="rotate(-90 46 {oy-ph/2})">Scaled LabuteASA</text>')

    # Correlated scatter cloud centered at (cx, cy)
    cx, cy = ox + 165, oy - 95
    rng = np.random.default_rng(12)
    u = rng.normal(0, 1.0, 55)
    v = rng.normal(0, 0.28, 55)
    ang = math.radians(-28)
    ca, sa = math.cos(ang), math.sin(ang)
    for ui, vi in zip(u, v):
        dx = 52 * ui * ca - 38 * vi * sa
        dy = 52 * ui * sa + 38 * vi * ca
        px, py = cx + dx, cy + dy
        if ox + 12 < px < ox + pw - 8 and oy - ph + 8 < py < oy - 8:
            b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="{NAVY_MID}" fill-opacity="0.55"/>')

    # PC1 and PC2 orthogonal vectors
    p1x, p1y = cx + 125 * ca, cy + 125 * sa
    p1bx, p1by = cx - 115 * ca, cy - 115 * sa
    b.append(f'<line x1="{p1bx:.1f}" y1="{p1by:.1f}" x2="{p1x:.1f}" y2="{p1y:.1f}" stroke="{NAVY}" stroke-width="2.2" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="{p1x+8:.1f}" y="{p1y+4:.1f}" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">PC1 (λ1 max)</text>')

    p2x, p2y = cx - 64 * sa, cy + 64 * ca
    p2bx, p2by = cx + 58 * sa, cy - 58 * ca
    b.append(f'<line x1="{p2bx:.1f}" y1="{p2by:.1f}" x2="{p2x:.1f}" y2="{p2y:.1f}" stroke="{CORAL}" stroke-width="2.0" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{p2x+8:.1f}" y="{p2y+4:.1f}" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">PC2 (λ2 ⊥ PC1)</text>')

    # Right summary boxes inside top card
    b.append(f'<rect x="444" y="84" width="242" height="90" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="565" y="108" text-anchor="middle" font-size="12.5" fill="{NAVY}">1. Best Camera Angle</text>')
    b.append(f'<text x="565" y="132" text-anchor="middle" font-size="11.5" fill="{INK}">PC1 aligns with max spread (λ1)</text>')
    b.append(f'<text x="565" y="154" text-anchor="middle" font-size="11.5" fill="{MUTED}">Minimal projection loss</text>')

    b.append(f'<rect x="444" y="188" width="242" height="90" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="565" y="212" text-anchor="middle" font-size="12.5" fill="{CORAL}">2. Zero Collinearity</text>')
    b.append(f'<text x="565" y="236" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">v_i^T · v_j = 0  (i ≠ j)</text>')
    b.append(f'<text x="565" y="258" text-anchor="middle" font-size="11.5" fill="{MUTED}">Correlated features fused cleanly</text>')

    # Bottom Card: Math Kernel (Covariance + SVD)
    b.append(svg_card(12, 318, 696, 140, "Mathematical Kernel: Covariance Eigen-Decomposition & SVD", None, CORAL))
    b.append(f'<rect x="32" y="376" width="320" height="66" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="192" y="402" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">S v_k = λ_k v_k   (S = X_s^T X_s / n)</text>')
    b.append(f'<text x="192" y="426" text-anchor="middle" font-size="11" fill="{MUTED}">EVR_k = λ_k / Σ λ_j  (variance explained)</text>')

    b.append(f'<rect x="368" y="376" width="320" height="66" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="528" y="402" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">SVD:  X_s = U Σ V^T</text>')
    b.append(f'<text x="528" y="426" text-anchor="middle" font-size="11" fill="{MUTED}">Rows of V^T give loadings; UΣ gives scores</text>')
    return svg_wrap("\n".join(b))


def fig_06_scaling_trap() -> str:
    b = []
    # Left Card (CORAL): Unscaled PCA Disaster
    b.append(svg_card(12, 8, 340, 448, "Without StandardScaler (Trap!)", "PC1 hijacked by large-unit columns", CORAL))
    b.append(f'<rect x="30" y="76" width="304" height="58" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="100" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">PC1 = 94.5%   |   PC2 = 4.3%</text>')
    b.append(f'<text x="182" y="122" text-anchor="middle" font-size="11" fill="{MUTED}">Illusion of 1D compression — 15 features ignored!</text>')

    b.append(f'<text x="32" y="168" font-size="12" fill="{INK}">Unscaled PC1 Loadings (dominated by scale):</text>')
    unscaled = [
        ("BertzCT (0..5000)", 0.938, CORAL),
        ("MolWt   (20..2000)", 0.291, CORAL_MID),
        ("MolLogP (-17..26)",  0.004, MUTED),
        ("HDonors (0..25)",    0.001, MUTED),
    ]
    for i, (nm, wt, col) in enumerate(unscaled):
        y = 190 + i * 44
        bw = max(6.0, wt * 146)
        b.append(f'<text x="32" y="{y+16}" font-size="11" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="172" y="{y+2}" width="{bw:.1f}" height="20" rx="3" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{180+bw:.1f}" y="{y+16}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{wt:.3f}</text>')

    b.append(f'<rect x="30" y="378" width="304" height="60" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="182" y="402" text-anchor="middle" font-size="11.5" fill="{CORAL}">Variance ∝ (numerical range)²</text>')
    b.append(f'<text x="182" y="424" text-anchor="middle" font-size="11" fill="{MUTED}">Changing units (g/mol → kg/mol) alters PCA!</text>')

    # Right Card (NAVY): Scaled PCA Balanced
    b.append(svg_card(368, 8, 340, 448, "With StandardScaler (Correct ✓)", "All 17 descriptors normalized (μ=0, σ=1)", NAVY))
    b.append(f'<rect x="386" y="76" width="304" height="58" rx="7" fill="{NAVY_TINT}" fill-opacity="0.5" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="100" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">PC1 = 50.6%   |   PC2 = 15.9%</text>')
    b.append(f'<text x="538" y="122" text-anchor="middle" font-size="11" fill="{MUTED}">True multi-feature size + polarity axes</text>')

    b.append(f'<text x="388" y="168" font-size="12" fill="{INK}">Scaled PC1 Loadings (balanced weights):</text>')
    scaled = [
        ("HeavyAtomCount",   0.333, NAVY),
        ("LabuteASA",        0.329, NAVY),
        ("ValenceElectrons", 0.327, NAVY_MID),
        ("MolWt",            0.321, NAVY_MID),
    ]
    for i, (nm, wt, col) in enumerate(scaled):
        y = 190 + i * 44
        bw = wt * 360
        b.append(f'<text x="388" y="{y+16}" font-size="11" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="526" y="{y+2}" width="{bw:.1f}" height="20" rx="3" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{534+bw:.1f}" y="{y+16}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{wt:.3f}</text>')

    b.append(f'<rect x="386" y="378" width="304" height="60" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="538" y="402" text-anchor="middle" font-size="11.5" fill="{NAVY}">Every feature starts with variance = 1.0</text>')
    b.append(f'<text x="538" y="424" text-anchor="middle" font-size="11" fill="{MUTED}">Unit-invariant &amp; physically meaningful</text>')
    return svg_wrap("\n".join(b))


def fig_08_scree() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "AqSolDB 17D Scree Plot: 5 PCs Retain 93.2% Variance",
                      "Filtered 9,482 raw rows → 8,438 single-component molecules (no '.' salts)", NAVY))

    evr = [50.6, 15.9, 13.7, 9.5, 3.5, 2.8, 1.6, 0.7, 0.5, 0.4]
    cum = [50.6, 66.5, 80.2, 89.7, 93.2, 96.0, 97.6, 98.3, 98.8, 99.2]

    ox, oy, pw, ph = 86, 386, 574, 286
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')

    def py(v): return oy - (v / 100.0) * ph
    for tick in [0, 20, 40, 60, 80, 100]:
        yt = py(tick)
        if tick > 0:
            b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{yt+4:.1f}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{tick}%</text>')

    # 90% threshold line
    y90 = py(93.2)
    b.append(f'<line x1="{ox}" y1="{y90:.1f}" x2="{ox+pw}" y2="{y90:.1f}" stroke="{CORAL}" stroke-width="1" stroke-dasharray="5 3" opacity="0.7"/>')

    pts = []
    for i, (e, c) in enumerate(zip(evr, cum)):
        cx = ox + 32 + i * 56
        bh = (e / 100.0) * ph
        col = NAVY if i < 5 else BORDER
        b.append(f'<rect x="{cx-16}" y="{oy-bh:.1f}" width="32" height="{bh:.1f}" rx="3" fill="{col}" fill-opacity="0.75"/>')
        if i < 5:
            b.append(f'<text x="{cx}" y="{oy-bh-6:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{e:.1f}%</text>')
        b.append(f'<text x="{cx}" y="{oy+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">PC{i+1}</text>')
        pts.append((cx, py(c)))

    # Cumulative curve
    b.append(f'<path d="{pts_to_path([p[0] for p in pts], [p[1] for p in pts])}" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')
    for i, (px, pyc) in enumerate(pts):
        b.append(f'<circle cx="{px:.1f}" cy="{pyc:.1f}" r="4.2" fill="{WHITE}" stroke="{CORAL}" stroke-width="2"/>')
        if i in (1, 4):
            b.append(f'<text x="{px+6:.1f}" y="{pyc-10:.1f}" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">{cum[i]:.1f}%</text>')

    # Callout pill
    b.append(f'<rect x="386" y="160" width="268" height="72" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="520" y="186" text-anchor="middle" font-size="12" fill="{CORAL}">17D → 5D Compression</text>')
    b.append(f'<text x="520" y="206" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">PC1+PC2 = 66.5% (2D Map)</text>')
    b.append(f'<text x="520" y="224" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">PC1–PC5 = 93.2% Retained</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+42}" text-anchor="middle" font-size="12" fill="{INK}">Principal Component Index</text>')
    b.append(f'<text x="36" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 36 {oy-ph/2})">Variance Explained (%)</text>')
    return svg_wrap("\n".join(b))


def fig_09_loadings() -> str:
    b = []
    # Top Card: PC1 Molecular Size Axis
    b.append(svg_card(12, 8, 696, 206, "PC1 Loadings (50.6% Variance) — Machine Rediscovers Molecular Size", None, NAVY))
    pc1 = [
        ("HeavyAtomCount",      0.333),
        ("LabuteASA",           0.329),
        ("NumValenceElectrons", 0.327),
        ("MolWt",               0.321),
    ]
    for i, (feat, val) in enumerate(pc1):
        y = 64 + i * 35
        bw = val * 840
        b.append(f'<text x="206" y="{y+17}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{feat}</text>')
        b.append(f'<rect x="220" y="{y+2}" width="{bw:.1f}" height="21" rx="4" fill="{NAVY}" fill-opacity="0.82"/>')
        b.append(f'<text x="{228+bw:.1f}" y="{y+17}" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">+{val:.3f}</text>')
    b.append(f'<text x="684" y="138" text-anchor="end" font-size="11.5" fill="{NAVY}">All size descriptors</text>')
    b.append(f'<text x="684" y="156" text-anchor="end" font-size="11.5" fill="{MUTED}">move in unison →</text>')

    # Bottom Card: PC2 Polarity vs Lipophilicity Axis
    b.append(svg_card(12, 230, 696, 226, "PC2 Loadings (15.9% Variance) — Hydrophilic Polarity vs. Lipophilicity", None, CORAL))
    zx = 390
    b.append(f'<line x1="{zx}" y1="284" x2="{zx}" y2="438" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<text x="{zx-12}" y="294" text-anchor="end" font-size="11" fill="{NAVY}">← Polar / H-Bonding</text>')
    b.append(f'<text x="{zx+12}" y="294" text-anchor="start" font-size="11" fill="{CORAL}">Lipophilic / Flexible →</text>')

    pc2 = [
        ("NumHDonors",        -0.397, NAVY),
        ("TPSA",              -0.379, NAVY),
        ("NumHAcceptors",     -0.290, NAVY_MID),
        ("NumRotatableBonds", +0.199, CORAL_MID),
        ("MolLogP",           +0.513, CORAL),
    ]
    for i, (feat, val, col) in enumerate(pc2):
        y = 304 + i * 27
        bw = abs(val) * 340
        if val < 0:
            b.append(f'<rect x="{zx-bw:.1f}" y="{y}" width="{bw:.1f}" height="18" rx="3" fill="{col}" fill-opacity="0.82"/>')
            b.append(f'<text x="{zx-bw-8:.1f}" y="{y+13}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{col}">{val:+.3f}  {feat}</text>')
        else:
            b.append(f'<rect x="{zx}" y="{y}" width="{bw:.1f}" height="18" rx="3" fill="{col}" fill-opacity="0.82"/>')
            b.append(f'<text x="{zx+bw+8:.1f}" y="{y+13}" font-size="11" font-family="Consolas, monospace" fill="{col}">{val:+.3f}  {feat}</text>')
    return svg_wrap("\n".join(b))


def fig_10_pc2_extremes() -> str:
    b = []
    # Left Card: 2D (PC1, PC2) Chemical Space Schematic
    b.append(svg_card(12, 8, 356, 448, "AqSolDB Chemical Space (PC1, PC2)", "PC2 separates polar sugars from greasy chains", NAVY))
    ox, oy, pw, ph = 64, 392, 276, 294
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    # Zero PC2 horizontal line
    yz = oy - 0.65 * ph
    b.append(f'<line x1="{ox}" y1="{yz:.1f}" x2="{ox+pw}" y2="{yz:.1f}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{ox+pw-4}" y="{yz-6:.1f}" text-anchor="end" font-size="10.5" fill="{MUTED}">PC2 = 0</text>')

    rng = np.random.default_rng(21)
    xs = rng.normal(0.45, 0.16, 85).clip(0.08, 0.92)
    ys = rng.normal(0.62, 0.14, 85).clip(0.14, 0.92)
    for xv, yv in zip(xs, ys):
        col = CORAL if yv > 0.65 else NAVY
        b.append(f'<circle cx="{ox+xv*pw:.1f}" cy="{oy-yv*ph:.1f}" r="2.7" fill="{col}" fill-opacity="0.48"/>')

    # Extreme markers
    b.append(f'<circle cx="{ox+0.84*pw:.1f}" cy="{oy-0.90*ph:.1f}" r="6" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.5"/>')
    b.append(f'<text x="{ox+0.80*pw:.1f}" y="{oy-0.90*ph-10:.1f}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">PC2 = +12.91</text>')

    b.append(f'<circle cx="{ox+0.86*pw:.1f}" cy="{oy-0.08*ph:.1f}" r="6" fill="{NAVY}" stroke="{WHITE}" stroke-width="1.5"/>')
    b.append(f'<text x="{ox+0.82*pw:.1f}" y="{oy-0.08*ph-10:.1f}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">PC2 = −36.52</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+36}" text-anchor="middle" font-size="11.5" fill="{INK}">PC1 (Molecular Size →)</text>')
    b.append(f'<text x="34" y="{oy-ph/2}" text-anchor="middle" font-size="11.5" fill="{INK}" transform="rotate(-90 34 {oy-ph/2})">PC2 (Polarity ← → Lipophilicity)</text>')

    # Right Top Card (NAVY): Low PC2 = Polar Cyclodextrin
    b.append(svg_card(384, 8, 324, 216, "Lowest PC2 (−36.52): γ-Cyclodextrin", "Polar sugar ring (OH-rich) · logS = −0.75", NAVY))
    b.append(rdkit_svg_group("OC[C@H]1O[C@H](O)[C@H](O)[C@@H](O)[C@@H]1O", 400, 68, 128, 128, bond_len=19, stroke_color=NAVY))
    b.append(f'<text x="536" y="102" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">MolLogP = −17.41</text>')
    b.append(f'<text x="536" y="126" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">TPSA    =  633.2</text>')
    b.append(f'<text x="536" y="150" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">logS    =  −0.75</text>')
    b.append(f'<text x="536" y="182" font-size="10.5" fill="{MUTED}">(8-unit glucose macrocycle)</text>')

    # Right Bottom Card (CORAL): High PC2 = Long Lipophilic Diamine
    b.append(svg_card(384, 240, 324, 216, "Highest PC2 (+12.91): C36 Diamine", "Long alkyl chain · logS = −9.71", CORAL))
    b.append(rdkit_svg_group("CCCCCCC(N)CCCCCCC", 398, 304, 134, 124, bond_len=18, stroke_color=CORAL))
    b.append(f'<text x="536" y="334" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">MolLogP = +26.25</text>')
    b.append(f'<text x="536" y="358" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">TPSA    =   12.0</text>')
    b.append(f'<text x="536" y="382" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">logS    =  −9.71</text>')
    b.append(f'<text x="536" y="414" font-size="10.5" fill="{MUTED}">(C18+ alkyl backbone motif)</text>')
    return svg_wrap("\n".join(b))


def fig_12_pca_vs_tsne() -> str:
    b = []
    # Top Left: Linear PCA on Curved Manifold
    b.append(svg_card(12, 8, 340, 266, "Linear PCA (Rigid Projection)", "Curved manifolds overlap when flattened", CORAL))
    t = np.linspace(0.2, 4.2, 45)
    # Draw Swiss-roll spiral projected flat
    for i, tv in enumerate(t):
        col = NAVY if i < 15 else (NAVY_MID if i < 30 else CORAL)
        px = 68 + 52 * tv + 14 * math.cos(2.4 * tv)
        py = 170 + 38 * math.sin(2.4 * tv)
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.6" fill="{col}" fill-opacity="0.72"/>')
    b.append(f'<line x1="48" y1="234" x2="318" y2="234" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="182" y="256" text-anchor="middle" font-size="11" fill="{CORAL}">2D PCA on LKB-P (28D): 65.1% variance</text>')

    # Top Right: Nonlinear t-SNE Unfolding
    b.append(svg_card(368, 8, 340, 266, "Nonlinear t-SNE (Manifold Unfolding)", "Preserves local neighbors → separated islands", NAVY))
    islands = [
        (444, 134, NAVY,     "Island A"),
        (548, 188, NAVY_MID, "Island B"),
        (634, 126, CORAL,    "Island C"),
    ]
    rng = np.random.default_rng(9)
    for cx, cy, col, lbl in islands:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="{col}" fill-opacity="0.10" stroke="{col}" stroke-width="1" stroke-dasharray="4 3"/>')
        for _ in range(14):
            px = cx + rng.normal(0, 11)
            py = cy + rng.normal(0, 11)
            b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{col}" fill-opacity="0.78"/>')
        b.append(f'<text x="{cx}" y="{cy+48}" text-anchor="middle" font-size="11" fill="{col}">{lbl}</text>')

    # Bottom Card: t-SNE Math Kernel (Gaussian -> Student-t -> KL)
    b.append(svg_card(12, 290, 696, 166, "t-SNE Math: High-D Gaussian p_ij → 2D Heavy-Tailed Student-t q_ij", None, NAVY))
    b.append(f'<rect x="32" y="348" width="196" height="86" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="130" y="372" text-anchor="middle" font-size="12" fill="{NAVY}">1. High-D Gaussian</text>')
    b.append(f'<text x="130" y="396" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">p_j|i ∝ exp(−d²/2σ²)</text>')
    b.append(f'<text x="130" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">perplexity sets σ_i</text>')

    b.append(f'<line x1="232" y1="391" x2="260" y2="391" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    b.append(f'<rect x="266" y="348" width="196" height="86" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="364" y="372" text-anchor="middle" font-size="12" fill="{NAVY}">2. 2D Student-t</text>')
    b.append(f'<text x="364" y="396" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">q_ij ∝ (1 + ||z_i−z_j||²)⁻¹</text>')
    b.append(f'<text x="364" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">heavy tail prevents crowding</text>')

    b.append(f'<line x1="466" y1="391" x2="494" y2="391" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    b.append(f'<rect x="500" y="348" width="188" height="86" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="594" y="372" text-anchor="middle" font-size="12" fill="{CORAL}">3. Asymmetric KL Loss</text>')
    b.append(f'<text x="594" y="396" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Σ p_ij ln(p_ij / q_ij)</text>')
    b.append(f'<text x="594" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">p_ij ≈ 0 → gaps unpenalized</text>')
    return svg_wrap("\n".join(b))


def fig_13_tsne_rules() -> str:
    b = []
    # Top 3 Iron Rule Cards
    rules = [
        ("RULE 01", "Inter-Island Gaps", "Do NOT measure global gaps",
         ["p_ij ≈ 0 for distant pairs", "KL loss ignores far islands", "Island spacing is arbitrary"], CORAL),
        ("RULE 02", "Island Size ≠ Spread", "Dense vs. sparse equalized",
         ["perplexity adapts σ_i locally", "Tight &amp; loose clusters look", "similar in visual diameter"], NAVY),
        ("RULE 03", "No .transform()", "Transductive embedding only",
         ["Non-parametric optimization", "Cannot project new samples", "Use PCA for new test data"], CORAL),
    ]
    for i, (tag, hd, sub, lines, col) in enumerate(rules):
        x = 12 + i * 238
        b.append(svg_card(x, 8, 220, 266, hd, sub, col))
        b.append(f'<rect x="{x+74}" y="74" width="72" height="22" rx="11" fill="{WHITE}" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="{x+110}" y="89" text-anchor="middle" font-size="10.5" fill="{col}">{tag}</text>')
        for j, ln in enumerate(lines):
            b.append(f'<text x="{x+20}" y="{132+j*40}" font-size="11.5" fill="{INK}">· {ln}</text>')

    # Bottom Card: Practical Selection Guide
    b.append(svg_card(12, 290, 696, 166, "Method Selection Guide: When to Use PCA vs. t-SNE", None, NAVY))
    b.append(f'<rect x="32" y="348" width="316" height="90" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="190" y="374" text-anchor="middle" font-size="13" fill="{NAVY}">Choose PCA when you need:</text>')
    b.append(f'<text x="48" y="398" font-size="11.5" fill="{INK}">· Interpretable physical loadings (PC1/PC2)</text>')
    b.append(f'<text x="48" y="420" font-size="11.5" fill="{INK}">· .transform() on new test molecules</text>')

    b.append(f'<rect x="372" y="348" width="316" height="90" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="530" y="374" text-anchor="middle" font-size="13" fill="{CORAL}">Choose t-SNE when you need:</text>')
    b.append(f'<text x="388" y="398" font-size="11.5" fill="{INK}">· Clear 2D local chemical family islands</text>')
    b.append(f'<text x="388" y="420" font-size="11.5" fill="{INK}">· Unfolding curved nonlinear manifolds</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 03A",
            "Dimensionality Reduction & Chemical Space Maps",
            "From the Curse of Dimensionality to PCA Loadings & Nonlinear t-SNE Manifolds",
            "Companion Notebook: 03a_dimensionality_reduction.ipynb",
            "欢迎来到第三讲《无监督学习》第一节 03a：降维与化学空间地图。现实材料研发开局常常没有任何实验标签，只有几十上百维分子描述符。今天我们用维数灾难实验、PCA 主成分载荷解码以及非线性 t-SNE 流形展开，教机器画出第一张无标签化学星图。",
            total
        ),
        roadmap_slide(
            "Lecture 03a Roadmap: Mapping High-D Chemical Space",
            [
                ("PART 01", "Curse & PCA", ["pdist max/min collapse", "Covariance SVD geometry", "Mandatory StandardScaler", "Unscaled PCA trap"], NAVY),
                ("PART 02", "AqSolDB 17D", ["8,438 salt-free molecules", "Scree plot (5 PCs=93.2%)", "Size & polarity loadings", "PC2 extreme molecule audit"], CORAL),
                ("PART 03", "Manifold t-SNE", ["Curved manifold failure", "Gaussian p_ij → Student-t", "348 × 28D LKB-P ligands", "3 iron reading rules"], NAVY),
                ("PART 04", "Practice & Rules", ["Ex 03a-1: PC2 extremes", "Ex 03a-2: perp=90 & LKB-P", "Ex 03a-3: 7 OSC joint t-SNE", "PCA vs. t-SNE selection"], CORAL),
            ],
            "GOAL",
            "Compress redundant high-dimensional descriptors into interpretable 2D maps without falling into scaling or t-SNE traps.",
            "03a 节分为四个部分：第一部分直击高维距离崩塌与 PCA 的投影几何，并揭秘不做标准化的严重后果；第二部分在 8,438 个纯净 AqSolDB 分子上无监督拆出尺寸与亲疏水两大热力学主轴；第三部分引入 t-SNE 展开 28 维膦配体并立下三条读图铁律；第四部分串联三道随堂练习。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Curse of Dimensionality & Linear PCA",
            "Why high-dimensional distances collapse and how PCA rotates axes",
            "pdist max/min · Covariance SVD · Mandatory StandardScaler",
            PARTS,
            "第一部分先通过一个 5 行代码的数值实验，直观感受为什么 200 维空间里距离度量会失效；然后用“找最佳拍照角度”的几何直觉引入 PCA 和 SVD 数学内核。",
            3, total
        ),
        split_slide(
            "The Curse of Dimensionality: Distance Collapse in High-D",
            fig_04_curse(),
            code_panel(
                "03a · Distance Collapse Experiment",
                '''import numpy as np
from scipy.spatial.distance import pdist

rng = np.random.default_rng(42)
for d in [2, 10, 50, 200]:
    pts = rng.uniform(0, 1, size=(200, d))
    dists = pdist(pts)
    ratio = dists.max() / dists.min()
    print(f"d={d:3d} | max/min = {ratio:.2f}")''',
                '''d=  2 | max/min = 290.74
d= 10 | max/min = 6.56
d= 50 | max/min = 1.99
d=200 | max/min = 1.37''',
                badge="SEC 01 · CODE", accent=NAVY, font_size=12.5
            ),
            "CURSE",
            "At 200 dimensions, the farthest pair of points is only 1.37× farther than the closest pair—nearest-neighbor distances lose contrast.",
            "看这组跑出来的真实数字：在二维平面里最远点对和最近点对距离相差 290 倍；可一旦升到 200 维，这个比值暴跌到 1.37！所有分子看起来几乎一样远，高维距离与近邻判断开始失灵——这就是必须先降维去冗余的根本原因。",
            4, total
        ),
        split_slide(
            "PCA Geometry & SVD: Projecting onto Maximum Variance",
            fig_05_pca_svd(),
            code_panel(
                "03a · Standardize & Project with PCA",
                '''from sklearn.preprocessing import (
    StandardScaler,
)
from sklearn.decomposition import PCA

X_s = StandardScaler().fit_transform(X)
pca = PCA(n_components=2).fit(X_s)
Z = pca.transform(X_s)
print("Shape:", X.shape, "->", Z.shape)
print("EVR:",
      pca.explained_variance_ratio_.round(3))''',
                '''Shape: (8438, 17) -> (8438, 2)
EVR: [0.506 0.159]''',
                badge="CONCEPT · PCA", accent=NAVY, font_size=12.5
            ),
            "ORTHOGONAL AXES",
            "PCA rotates axes onto eigenvectors of the covariance matrix S = X_s^T X_s / n, maximizing spread while eliminating feature collinearity.",
            "PCA 本质上是在高维点云里找一组互相垂直的新坐标轴：PC1 对准数据铺得最开、方差最大的方向，PC2 在垂直于 PC1 的平面里再找次大方差方向。这样不仅把 17 维压成 2 维，而且新轴之间点积为零，彻底消除了特征共线性。",
            5, total
        ),
        split_slide(
            "Mandatory Preprocessing: Unscaled vs. Scaled PCA",
            fig_06_scaling_trap(),
            code_panel(
                "03a · Unscaled PCA Trap (Sec 2.2)",
                '''# TRAP: raw units (BertzCT 0..5000)
pca_raw = PCA().fit(df[feature_cols])
evr = pca_raw.explained_variance_ratio_[:2]
print("Raw EVR[:2]:", evr.round(4))

s_raw = pd.Series(
    pca_raw.components_[0],
    index=feature_cols)
top = s_raw.abs().nlargest(2).round(3)
print("Top PC1:", top.to_dict())''',
                '''Raw EVR[:2]: [0.9452 0.0433]
Top PC1: {'BertzCT': 0.938, 'MolWt': 0.291}''',
                badge="SEC 02 · TRAP", accent=CORAL, font_size=12.5
            ),
            "SCALE FIRST",
            "Without StandardScaler, large-scale descriptors like BertzCT (0.938) hijack 94.5% of PC1 variance and silence all chemical polarity signals.",
            "这里一定要敲响第一记警钟（第 2.2 节反例实验）：如果不做 StandardScaler 直接跑 PCA，你会看到 PC1 解释率高达 94.5%，以为降维大获成功！其实那是拓扑指数 BertzCT 数值量级上千、直接绑架了第一主成分（载荷 0.938），其他重要物性全被淹没了。",
            6, total
        ),
        section_divider_slide(
            2, "PART 02", "Decoding 17D AqSolDB Without Labels",
            "Extracting physical size and polarity axes from 8,438 pure molecules",
            "Salt removal · Scree plot · PC1/PC2 loadings · Extreme molecule audit",
            PARTS,
            "第二部分我们在 8,438 个剔除离子盐的纯净 AqSolDB 分子上做标准化 PCA。模型全程没有看过一眼溶解度标签 logS，我们来检查它能自己悟出什么物理规律。",
            7, total
        ),
        split_slide(
            "AqSolDB Scree Plot: 5 PCs Retain 93.2% Information",
            fig_08_scree(),
            code_panel(
                "03a · Salt Filtering & Scree Curve",
                '''# Keep single-component molecules (no '.')
mask = ~df_raw["SMILES"].str.contains(
    r"\\.", na=False)
df = df_raw[mask].dropna(
    subset=feature_cols + ["Solubility"])

X_s = StandardScaler().fit_transform(
    df[feature_cols])
pca = PCA().fit(X_s)
cum = np.cumsum(pca.explained_variance_ratio_)
print(f"N={len(df)} | 2D={cum[1]:.1%} "
      f"| 5D={cum[4]:.1%}")''',
                '''N=8438 | 2D=66.5% | 5D=93.2%''',
                badge="SEC 02 · PART 1", accent=NAVY, font_size=12.5
            ),
            "COMPRESSION",
            "Just 2 orthogonal PCs capture 66.5% of AqSolDB variance, and 5 PCs preserve 93.2%—cutting feature dimensionality by over 3×.",
            "先用正则表达式过滤掉 SMILES 里带点号的离子盐和混合物，留下 8,438 个纯净单组分分子。做完标准化 PCA 后看碎石图：仅仅前 2 个主成分就保留了 66.5% 的信息，前 5 个主成分更是高达 93.2%，把 17 维成功浓缩到 5 维。",
            8, total
        ),
        split_slide(
            "PCA Loadings: Machine Rediscovers Size & Polarity",
            fig_09_loadings(),
            code_panel(
                "03a · Inspecting PCA Loadings",
                '''loadings = pd.DataFrame(
    pca.components_[:2].T,
    index=feature_cols,
    columns=["PC1", "PC2"])

print("PC1 top 4:")
print(loadings["PC1"].abs()
      .nlargest(4).round(3))
print("PC2 extremes:")
print(loadings["PC2"].sort_values()
      .iloc[[0, 1, -2, -1]].round(3))''',
                '''PC1: HeavyAtom 0.333, LabuteASA 0.329,
  ValenceE 0.327, MolWt 0.321
PC2: HDonors -0.397, TPSA -0.379,
  RotBonds +0.199, MolLogP +0.513''',
                badge="SEC 02 · PART 2", accent=CORAL, font_size=12.5
            ),
            "INTERPRETABILITY",
            "Without ever seeing solubility labels, PCA isolates molecular size on PC1 and hydrophilic polarity (−TPSA) vs. lipophilicity (+MolLogP) on PC2.",
            "最震撼的一幕出现了：查看前两个主成分在原始 17 个描述符上的载荷权重，PC1 权重最大的全是重原子数、表面积、价电子数和分子量——机器自己总结出了“分子尺寸轴”；PC2 一端是氢键供体与极性表面积 TPSA，另一端是疏水常数 MolLogP——这不就是化学家最关心的“亲水 vs 疏水轴”吗！",
            9, total
        ),
        split_slide(
            "Auditing PC2 Extremes: Cyclodextrins vs. Long Diamines",
            fig_10_pc2_extremes(),
            code_panel(
                "03a · Auditing PC2 Extremes (Ex 03a-1)",
                '''df["PC2"] = pca.transform(X_s)[:, 1]
cols = ["Name", "MolLogP", "TPSA",
        "Solubility"]
# Most lipophilic (+PC2) vs polar (-PC2)
print(df.nlargest(1, "PC2")[cols].round(2))
print(df.nsmallest(1, "PC2")[cols].round(2))''',
                '''+PC2 (12.91): dioctylicosadiene-diamine
  MolLogP=26.25 | TPSA=12.03 | logS=-9.71
-PC2 (-36.52): gamma-cyclodextrin
  MolLogP=-17.41 | TPSA=633.20 | logS=-0.75''',
                badge="EX 03A-1", accent=NAVY, font_size=12.5
            ),
            "SIGN CHECK",
            "PCA eigenvector signs can flip across libraries—always audit loadings and extreme molecules before assigning physical direction.",
            "结合练习 03a-1 提醒一个极关键的科研习惯：特征向量的正负号可以整体翻转，千万别凭猜测贴标签！在当前 scikit-learn 输出中，PC2 最高（+12.91）的是极度疏水的 36 碳二烯二胺（logS = -9.71），而 PC2 最低（-36.52）的是满身羟基的 γ-环糊精（logS = -0.75）。先查载荷再下结论，永远不会出错。",
            10, total
        ),
        section_divider_slide(
            3, "PART 03", "Nonlinear Manifold Unfolding with t-SNE",
            "Preserving local chemical neighborhoods on curved manifolds",
            "Swiss roll failure · Gaussian p_ij vs Student-t q_ij · LKB-P 28D phosphines",
            PARTS,
            "第三部分突破线性旋转的限制：如果高维化学空间像瑞士卷一样弯曲折叠，PCA 刚性拍扁会把不同层压在一起，这时就得请出非线性流形展开利器 t-SNE。",
            11, total
        ),
        split_slide(
            "Linear PCA vs. Nonlinear t-SNE on 28D Phosphine Ligands",
            fig_12_pca_vs_tsne(),
            code_panel(
                "03a · LKB-P 28D PCA vs. t-SNE",
                '''lkb = pd.read_csv(
    "data/LKB_P.csv", sep=";", index_col=0)
drop_c = ["Type", "PC1", "PC2", "PC3", "PC4"]
dft = [c for c in lkb.columns
       if c not in drop_c]
X_lkb = StandardScaler().fit_transform(
    lkb[dft])
Z_pca = PCA(2).fit_transform(X_lkb)
Z_tsne = TSNE(
    n_components=2, perplexity=25,
    init="pca", random_state=42
).fit_transform(X_lkb)
print("Shapes:", Z_pca.shape, Z_tsne.shape)''',
                '''Shapes: (348, 2) (348, 2)
2D PCA retains 65.1% of 28D DFT variance''',
                badge="SEC 03 · CODE", accent=NAVY, font_size=12.5
            ),
            "MANIFOLDS",
            "t-SNE converts high-D distances into Gaussian probabilities p_ij and uses a heavy-tailed 2D Student-t q_ij to unfold local chemical islands.",
            "注意读 LKB_P.csv 时欧洲表格常用分号 sep=';' 分隔。在这 348 个膦配体的 28 维 DFT 空间里，二维 PCA 只留住了 65.1% 的方差；而 t-SNE 在高维用高斯分布锁定紧邻，在二维换上重尾学生 t 分布防止拥挤，通过 KL 散度把相似配体展开成一座座清晰岛屿。",
            12, total
        ),
        split_slide(
            "Three Iron Rules for Reading t-SNE & Method Selection",
            fig_13_tsne_rules(),
            code_panel(
                "03a · Out-of-Sample API Difference",
                '''# PCA learns a reusable linear matrix V_k
Z_train = pca.fit_transform(X_train)
Z_new   = pca.transform(X_new)  # Works!

# TSNE optimizes coordinates directly
Z_tsne = TSNE(n_components=2).fit_transform(
    X_all)
# TSNE().transform(X_new) -> AttributeError!''',
                '''PCA  : supports .transform(X_new) for AD
t-SNE: fit_transform() only (no .transform)''',
                badge="WORKFLOW · API", accent=CORAL, font_size=12.5
            ),
            "READ WITH CARE",
            "Never measure inter-island distances or island diameters on a t-SNE plot, and remember t-SNE has no .transform() for new test molecules.",
            "看懂 t-SNE 必须牢记三条铁律：第一，KL 散度只惩罚“近邻被拆散”，不惩罚“远邻放多远”，所以绝对别量岛屿之间的距离；第二，perplexity 会自适应局部密度，岛屿大小不代表方差；第三，t-SNE 没有 .transform() 方法，想投影新合成的分子，必须用 PCA 或把新旧分子拼一起重跑。",
            13, total
        ),
        summary_slide(
            "Summary: Lecture 03a — Dimensionality Reduction",
            [
                ("01 · CURSE & SVD", "High-D Collapse", ["200D max/min drops to 1.37", "PCA rotates to max variance", "Orthogonal PCs remove collinearity"], NAVY),
                ("02 · SCALING & PC", "AqSolDB Insights", ["StandardScaler is mandatory", "5 PCs retain 93.2% of 17D", "PC1=size, PC2=polarity vs LogP"], CORAL),
                ("03 · t-SNE RULES", "Manifold Maps", ["Gaussian p_ij → Student-t q_ij", "Ignore inter-island distances", "Island size ≠ true variance"], NAVY),
                ("04 · WORKFLOW", "Choosing Tools", ["PCA: loadings + .transform()", "t-SNE: local chemical islands", "Check signs via extreme audit"], CORAL),
            ],
            "NEXT LECTURE · 03b",
            "03b_clustering_and_semisupervised.ipynb — K-means, DBSCAN, GMM, Hierarchical Trees, GroupKFold & LabelSpreading",
            "PRACTICE",
            "Complete Exercises 03a-1 (PC2 extremes), 03a-2 (perplexity=90 & unscaled LKB-P), and 03a-3 (7 OSCs joint t-SNE) before moving to 03b.",
            "总结一下 03a：维数灾难迫使我们降维，做 PCA 务必先标准化并用载荷和极端分子核对正负号；看 t-SNE 地图只信局部邻居抱团，别量岛间距离，也别指望直接投影新样本。课后请完成练习 03a-1 到 03a-3，下一节 03b 我们让机器自动把化学岛屿切成家族，并挑战只测 50 个标签的半监督学习！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "03a · Dimensionality Reduction & Chemical Space Maps — AI for Materials Science",
        "Slide Overview · 03a Dimensionality Reduction",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
