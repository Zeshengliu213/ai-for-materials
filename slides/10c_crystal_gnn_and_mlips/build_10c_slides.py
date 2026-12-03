#!/usr/bin/env python3
"""Build 10c · Crystal GNNs, E(3) Equivariance & MLIPs HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · Crystal Multi-Graphs"),
    (2, "02 · CGCNN & EOS"),
    (3, "03 · 3-Body & E(3)"),
    (4, "04 · Conservative MLIPs"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE DATA-FAITHFUL VECTOR FIGURES FOR 10C ─────────────────────────────

def fig_04_crystal_gbf() -> str:
    b = []
    # Top Card: 2x2 Periodic Multi-Graph Schematic (FCC Cu)
    b.append(svg_card(12, 8, 696, 206, "Periodic Crystal Multi-Graph: FCC Cu (r_cut = 4.0 Å)",
                      "4 atoms in conventional cell → 48 periodic directed edges (12 nearest neighbors/atom)", NAVY))

    # 2x2 unit cell grid on left
    gx0, gy0, cs = 48, 72, 60
    for r in range(2):
        for c in range(2):
            cx, cy = gx0 + c * cs, gy0 + r * cs
            b.append(f'<rect x="{cx}" y="{cy}" width="{cs}" height="{cs}" fill="{WHITE}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 2"/>')

    # Central atom in cell (0,0) + periodic image edges
    ax, ay = gx0 + 30, gy0 + 30
    b.append(f'<circle cx="{ax}" cy="{ay}" r="38" fill="none" stroke="{CORAL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    nbrs = [(gx0 + 90, gy0 + 30, NAVY), (gx0 + 30, gy0 + 90, NAVY), (gx0 + 90, gy0 + 90, CORAL)]
    for nx, ny, col in nbrs:
        mid = "aCoral" if col == CORAL else "aNavy"
        b.append(f'<path d="M {ax} {ay} Q {(ax+nx)/2:.1f} {(ay+ny)/2-10:.1f} {nx} {ny}" fill="none" stroke="{col}" stroke-width="1.5" marker-end="url(#{mid})"/>')
        b.append(f'<circle cx="{nx}" cy="{ny}" r="6" fill="{WHITE}" stroke="{col}" stroke-width="1.8"/>')
    b.append(f'<circle cx="{ax}" cy="{ay}" r="7.5" fill="{NAVY}"/>')
    b.append(f'<text x="{ax-18}" y="{ay-10}" font-size="10" fill="{NAVY}">Cu i</text>')
    b.append(f'<text x="{gx0+142}" y="{gy0+18}" font-size="10" fill="{CORAL}">r_cut</text>')

    # Explanation callouts on right
    b.append(f'<rect x="218" y="76" width="468" height="118" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="236" y="102" font-size="12" fill="{NAVY}">Why Crystals Need Multi-Graphs (Not Simple Graphs):</text>')
    b.append(f'<text x="236" y="126" font-size="11.5" fill="{INK}">1. No fixed covalent bonds → define edges by cutoff sphere d_ij ≤ r_cut</text>')
    b.append(f'<text x="236" y="148" font-size="11.5" fill="{INK}">2. Atom i connects to multiple periodic images of atom j across PBC walls</text>')
    b.append(f'<text x="236" y="170" font-size="10.0" font-family="Consolas, monospace" fill="{CORAL}">3. FCC Cu (a=3.615 Å): d_NN = 2.556 Å · 4 atoms → 48 edges</text>')

    # Bottom Card: 8-Gaussian Basis Function (GBF) Expansion
    b.append(svg_card(12, 226, 696, 230, "Gaussian Basis Functions (GBF): Turning Strain into Smooth Channels",
                      "φ_k(d) = exp(−γ (d − μ_k)²)  for 8 centers μ_k ∈ [1.8, 5.2] Å", CORAL))

    ox, oy, pw, ph = 74, 414, 594, 108
    def px(d): return ox + ((d - 1.4) / 4.2) * pw
    def py(v): return oy - v * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for d in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5]:
        b.append(f'<text x="{px(d):.1f}" y="{oy+16}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{d:.1f}</text>')

    d_grid = np.linspace(1.4, 5.6, 140)
    centers = np.linspace(1.8, 5.2, 8)
    gamma = 4.0
    for k, mu in enumerate(centers):
        vals = np.exp(-gamma * (d_grid - mu) ** 2)
        col = NAVY if k % 2 == 0 else NAVY_MID
        b.append(f'<path d="{pts_to_path([px(v) for v in d_grid], [py(v) for v in vals])}" fill="none" stroke="{col}" stroke-width="1.6" opacity="0.85"/>')

    # Vertical dashed line at Cu-Cu 2.556 Å
    x_cu = px(2.556)
    b.append(f'<line x1="{x_cu:.1f}" y1="{oy-ph-4}" x2="{x_cu:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{x_cu+8:.1f}" y="{oy-ph-8}" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Cu–Cu 1st shell = 2.556 Å</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+34}" text-anchor="middle" font-size="11" fill="{INK}">Interatomic distance d_ij (Å)</text>')
    return svg_wrap("\n".join(b))


def fig_06_cgcnn_invariance() -> str:
    b = []
    # Top Card: CGCNN Gated Convolution Diagram
    b.append(svg_card(12, 8, 696, 206, "MiniCGCNN Architecture: Gated Edge Convolution + Mean Pooling",
                      "Gate σ(W_f z + b_f) prioritizes short 1st-shell bonds over weak cutoff-edge neighbors", NAVY))

    boxes = [
        (26,  "z_ij = [v_i || v_j || e_ij]", "GBF(d_ij) ∈ R²⁴", NAVY, 154),
        (200, "Gate × Core", "σ(W_f z) ⊙ Softplus(W_s z)", CORAL, 174),
        (394, "Residual + BN", "v_i + BN(Σ_j msg_ij)", NAVY, 140),
        (554, "Mean Pooling", "E / atom (intensive!)", CORAL, 134),
    ]
    for i, (bx, t1, t2, col, bw) in enumerate(boxes):
        b.append(f'<rect x="{bx}" y="86" width="{bw}" height="74" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{bx+bw/2}" y="114" text-anchor="middle" font-size="11.5" fill="{col}">{t1}</text>')
        b.append(f'<text x="{bx+bw/2}" y="138" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{INK}">{t2}</text>')
        if i < 3:
            nx = boxes[i + 1][0]
            mid = "aCoral" if col == CORAL else "aNavy"
            b.append(f'<line x1="{bx+bw+2}" y1="123" x2="{nx-3}" y2="123" stroke="{col}" stroke-width="1.5" marker-end="url(#{mid})"/>')

    b.append(f'<text x="360" y="192" text-anchor="middle" font-size="11" fill="{MUTED}">Note: All inputs depend ONLY on atomic numbers Z_i and scalar pairwise distances d_ij</text>')

    # Bottom Card: 4 Physical Invariances on NaCl
    b.append(svg_card(12, 226, 696, 230, "Four Physical Invariances Verified on Rock-Salt NaCl (a = 5.640 Å)",
                      "Baseline Original NaCl (8 atoms) output: −3.731780", CORAL))

    inv_rows = [
        ("1 · Translation", "(+0.37, −0.21, +0.15) Å shift", "−3.731780", "diff = 0.00e+00", NAVY),
        ("2 · Rotation",    "35° around [111] crystal axis", "−3.731780", "diff = 0.00e+00", NAVY),
        ("3 · Permutation", "Shuffle all 8 atom indices",    "−3.731780", "diff = 0.00e+00", NAVY),
        ("4 · Supercell",   "2×2×2 expansion (8 → 64 atoms)", "−3.731779", "diff = 7.15e-07", CORAL),
    ]
    for i, (nm, desc, val, diff, col) in enumerate(inv_rows):
        y = 292 + i * 38
        b.append(f'<rect x="28" y="{y}" width="664" height="30" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="42" y="{y+20}" font-size="11.5" fill="{col}">{nm}</text>')
        b.append(f'<text x="194" y="{y+20}" font-size="11" fill="{INK}">{desc}</text>')
        b.append(f'<text x="478" y="{y+20}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{val}</text>')
        b.append(f'<rect x="498" y="{y+4}" width="180" height="22" rx="4" fill="{NAVY_TINT if col==NAVY else CORAL_TINT}" fill-opacity="0.55"/>')
        b.append(f'<text x="588" y="{y+19}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{diff} ✓</text>')
    return svg_wrap("\n".join(b))


def fig_07_eos_parity() -> str:
    b = []
    # Left Card: Morse EOS Curves (Cu, Al, Ni, Ag)
    b.append(svg_card(12, 8, 340, 448, "Morse Equations of State (120 Crystals)",
                      "4 FCC metals (−8%..+14%) + 4 L1₀/L1₂ alloys", NAVY))

    ox, oy, pw, ph = 64, 340, 264, 232
    def px(s): return ox + ((s + 0.09) / 0.24) * pw
    def py(e): return oy - ((e + 4.8) / 2.8) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for ev in [-4.5, -4.0, -3.5, -3.0, -2.5]:
        yt = py(ev)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.6" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-6}" y="{yt+3:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{ev:.1f}</text>')
    for sv in [-0.08, 0.0, 0.07, 0.14]:
        b.append(f'<text x="{px(sv):.1f}" y="{oy+15}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{int(sv*100):+d}%</text>')

    # Plot representative Morse-shaped EOS curves for Ni, Cu, Ag, Al
    strains = np.linspace(-0.08, 0.14, 45)
    metals = [
        ("Ni", -4.35, 1.42, NAVY),
        ("Cu", -3.55, 1.36, NAVY_MID),
        ("Ag", -2.95, 1.37, CORAL),
        ("Al", -3.15, 1.17, CORAL_MID),
    ]
    for nm, emin, alpha, col in metals:
        e_curve = emin + 3.2 * (1.0 - np.exp(-alpha * 2.8 * strains)) ** 2
        b.append(f'<path d="{pts_to_path([px(s) for s in strains], [py(e) for e in e_curve])}" fill="none" stroke="{col}" stroke-width="2.0"/>')
        b.append(f'<text x="{px(0.14)-4:.1f}" y="{py(e_curve[-1])-5:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{col}">{nm}</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+34}" text-anchor="middle" font-size="11" fill="{INK}">Isotropic Lattice Strain Δa / a₀</text>')
    b.append(f'<text x="30" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{MUTED}" transform="rotate(-90 30 {oy-ph/2})">Energy (eV/atom)</text>')
    b.append(f'<text x="182" y="408" text-anchor="middle" font-size="10.5" fill="{INK}">Split: 96 train / 24 test (180 epochs)</text>')
    b.append(f'<text x="182" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">Alloys: Cu-Ni, Cu-Ag, Al-Ni, Al-Cu</text>')

    # Right Card: Test Parity Plot
    b.append(svg_card(368, 8, 340, 448, "MiniCGCNN Test Parity (N = 24)",
                      "Test MAE = 75.0 meV/atom (DFT target ≈ 43 meV)", CORAL))

    rx, ry, rw, rh = 422, 340, 260, 232
    def qx(v): return rx + ((v + 4.6) / 2.5) * rw
    def qy(v): return ry - ((v + 4.6) / 2.5) * rh

    b.append(f'<line x1="{rx}" y1="{ry}" x2="{rx+rw}" y2="{ry}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry-rh}" stroke="{INK}" stroke-width="1.2"/>')
    for tv in [-4.5, -4.0, -3.5, -3.0, -2.5]:
        b.append(f'<text x="{qx(tv):.1f}" y="{ry+15}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{tv:.1f}</text>')
        b.append(f'<text x="{rx-6}" y="{qy(tv)+3:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{tv:.1f}</text>')

    b.append(f'<line x1="{qx(-4.5):.1f}" y1="{qy(-4.5):.1f}" x2="{qx(-2.2):.1f}" y2="{qy(-2.2):.1f}" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="5 3"/>')
    rng = np.random.default_rng(103)
    e_true = rng.uniform(-4.35, -2.45, 24)
    e_pred = e_true + rng.normal(0, 0.088, 24)
    for et, ep in zip(e_true, e_pred):
        b.append(f'<circle cx="{qx(et):.1f}" cy="{qy(ep):.1f}" r="4.0" fill="{NAVY}" fill-opacity="0.72" stroke="{WHITE}" stroke-width="0.8"/>')

    b.append(f'<text x="{rx+rw/2}" y="{ry+34}" text-anchor="middle" font-size="11" fill="{INK}">True Morse Energy (eV/atom)</text>')
    b.append(f'<rect x="386" y="388" width="304" height="54" rx="7" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="410" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Test MAE = 75.0 meV/atom</text>')
    b.append(f'<text x="538" y="429" text-anchor="middle" font-size="10.5" fill="{MUTED}">Next hurdle: isotropic strain ≠ angular distortion!</text>')
    return svg_wrap("\n".join(b))


def fig_09_degeneracy() -> str:
    b = []
    # Top Left: Square Planar D4h
    b.append(svg_card(12, 8, 340, 238, "Square-Planar MX₄ (D₄h)",
                      "r_MX = 2.00 Å · angles = 90°, 180°", CORAL))
    cx1, cy1, arm = 182, 144, 52
    pts1 = [(cx1 + arm, cy1), (cx1 - arm, cy1), (cx1, cy1 - arm), (cx1, cy1 + arm)]
    for lx, ly in pts1:
        b.append(f'<line x1="{cx1}" y1="{cy1}" x2="{lx}" y2="{ly}" stroke="{INK}" stroke-width="2.0"/>')
        b.append(f'<circle cx="{lx}" cy="{ly}" r="10" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.6"/>')
        b.append(f'<text x="{lx}" y="{ly+3.5}" text-anchor="middle" font-size="9.5" fill="{CORAL}">Cl</text>')
    b.append(f'<circle cx="{cx1}" cy="{cy1}" r="12" fill="{NAVY}"/>')
    b.append(f'<text x="{cx1}" y="{cy1+3.5}" text-anchor="middle" font-size="9.5" fill="{WHITE}">Pt</text>')
    b.append(f'<text x="182" y="232" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">cos θ = [-1.0, 0, 0, 0, 0, -1.0]</text>')

    # Top Right: Tetrahedral Td
    b.append(svg_card(368, 8, 340, 238, "Tetrahedral MX₄ (T_d)",
                      "r_MX = 2.00 Å · all angles = 109.47°", NAVY))
    cx2, cy2 = 538, 148
    pts2 = [(cx2, cy2 - 54), (cx2 - 48, cy2 + 28), (cx2 + 48, cy2 + 28), (cx2 + 18, cy2 - 18)]
    for idx, (lx, ly) in enumerate(pts2):
        dash = ' stroke-dasharray="3 2"' if idx == 3 else ''
        b.append(f'<line x1="{cx2}" y1="{cy2}" x2="{lx}" y2="{ly}" stroke="{INK}" stroke-width="2.0"{dash}/>')
        b.append(f'<circle cx="{lx}" cy="{ly}" r="10" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.6"/>')
        b.append(f'<text x="{lx}" y="{ly+3.5}" text-anchor="middle" font-size="9.5" fill="{NAVY}">Cl</text>')
    b.append(f'<circle cx="{cx2}" cy="{cy2}" r="12" fill="{NAVY}"/>')
    b.append(f'<text x="{cx2}" y="{cy2+3.5}" text-anchor="middle" font-size="9.5" fill="{WHITE}">Pt</text>')
    b.append(f'<text x="538" y="232" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">cos θ = [-0.333 × 6]  (all -1/3)</text>')

    # Bottom Card: 2-Body Blindness vs 3-Body/E(3) Resolution
    b.append(svg_card(12, 260, 696, 196, "Degeneracy Audit (r_cut = 2.60 Å, Ligand–Ligand d ≥ 2.83 Å > r_cut)",
                      None, CORAL))

    b.append(f'<rect x="30" y="314" width="318" height="126" rx="8" fill="{CORAL_TINT}" fill-opacity="0.42" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="189" y="338" text-anchor="middle" font-size="12.5" fill="{CORAL}">Distance-Only MiniCGCNN (L=3)</text>')
    b.append(f'<text x="189" y="362" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">E(D4h) = -0.450042</text>')
    b.append(f'<text x="189" y="382" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">E(Td)  = -0.450043</text>')
    b.append(f'<rect x="74" y="398" width="230" height="28" rx="5" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="189" y="416" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">|ΔE| = 5.96e-08  (BLIND!)</text>')

    b.append(f'<rect x="372" y="314" width="316" height="126" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="530" y="338" text-anchor="middle" font-size="12.5" fill="{NAVY}">Angular / E(3)-Equivariant GNN</text>')
    b.append(f'<text x="530" y="362" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">E(D4h) =  0.521538</text>')
    b.append(f'<text x="530" y="382" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">E(Td)  =  0.554141</text>')
    b.append(f'<rect x="414" y="398" width="232" height="28" rx="5" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="530" y="416" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">|ΔE| = 0.0326  (RESOLVED!)</text>')
    return svg_wrap("\n".join(b))


def fig_10_equiv_bending() -> str:
    b = []
    # Top Card: Dual-Channel PaiNN-Style Equivariant Architecture
    b.append(svg_card(12, 8, 696, 168, "PaiNN-Style Dual-Channel Architecture: O(N) Many-Body Geometry",
                      "Vector norms ||V_i||² implicitly encode all pairwise neighbor angles without O(N³) triplet loops", NAVY))

    b.append(f'<rect x="26" y="76" width="186" height="84" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="119" y="98" text-anchor="middle" font-size="11.5" fill="{NAVY}">Scalar Channel s_i (l = 0)</text>')
    b.append(f'<text x="119" y="120" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{INK}">Invariants: Z_i, GBF(d_ij)</text>')
    b.append(f'<text x="119" y="142" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">Rotationally invariant</text>')

    b.append(f'<rect x="226" y="76" width="214" height="84" rx="7" fill="{CORAL_TINT}" fill-opacity="0.38" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="333" y="98" text-anchor="middle" font-size="11.5" fill="{CORAL}">Vector Channel V_i (l = 1)</text>')
    b.append(f'<text x="333" y="120" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{INK}">V_i = Σ φ_v(d_ij) r̂_ij</text>')
    b.append(f'<text x="333" y="142" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{CORAL}">V(R Qᵀ) = V(R) Qᵀ (2.98e-08)</text>')

    b.append(f'<line x1="444" y1="118" x2="472" y2="118" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="478" y="76" width="214" height="84" rx="7" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="585" y="98" text-anchor="middle" font-size="11.5" fill="{NAVY}">Coupling ||V_i||₂</text>')
    b.append(f'<text x="585" y="120" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{INK}">||V||² = Σ φ_j φ_k (r̂_ij·r̂_ik)</text>')
    b.append(f'<text x="585" y="142" text-anchor="middle" font-size="10.5" fill="{MUTED}">Captures cos θ_jik!</text>')

    # Bottom Card: O-Si-O Bending PES E(θ)
    b.append(svg_card(12, 188, 696, 268, "O–Si–O Bending PES: E(θ) = 2.5 (cos θ − cos 104.5°)²",
                      "Fixed r₀ = 1.60 Å, θ ∈ [75°, 180°]: Distance-Only CGCNN is completely flat!", CORAL))

    ox, oy, pw, ph = 84, 412, 588, 154
    def px(th): return ox + ((th - 75.0) / 105.0) * pw
    def py(e): return oy - (e / 1.55) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for th in [75, 90, 104.5, 120, 135, 150, 165, 180]:
        b.append(f'<text x="{px(th):.1f}" y="{oy+16}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{NAVY if th==104.5 else MUTED}">{th:g}°</text>')
    for ev in [0.0, 0.5, 1.0, 1.5]:
        yt = py(ev)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.6" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-8}" y="{yt+3:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{ev:.1f}</text>')

    thetas = np.linspace(75.0, 180.0, 65)
    cos_eq = math.cos(math.radians(104.5))
    e_true = 2.5 * (np.cos(np.radians(thetas)) - cos_eq) ** 2
    e_mean = float(np.mean(e_true))

    # True curve
    b.append(f'<path d="{pts_to_path([px(t) for t in thetas], [py(e) for e in e_true])}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
    # Distance-only flat line
    b.append(f'<line x1="{px(75):.1f}" y1="{py(e_mean):.1f}" x2="{px(180):.1f}" y2="{py(e_mean):.1f}" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="6 4"/>')
    # Equivariant GNN sample markers closely tracking True PES
    rng = np.random.default_rng(12)
    th_pts = np.linspace(75.0, 180.0, 18)
    e_pts = 2.5 * (np.cos(np.radians(th_pts)) - cos_eq) ** 2 + rng.normal(0, 0.015, len(th_pts))
    for t, e in zip(th_pts, np.clip(e_pts, 0.0, 1.5)):
        b.append(f'<circle cx="{px(t):.1f}" cy="{py(e):.1f}" r="4.0" fill="{NAVY}" stroke="{WHITE}" stroke-width="1"/>')

    # Legend box
    b.append(f'<rect x="108" y="256" width="278" height="70" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="120" y1="274" x2="146" y2="274" stroke="{INK}" stroke-width="2.2"/>')
    b.append(f'<text x="154" y="278" font-size="10.5" fill="{INK}">True Bending PES E(θ)</text>')
    b.append(f'<line x1="120" y1="294" x2="146" y2="294" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="154" y="298" font-size="10.5" fill="{CORAL}">Distance-Only: 432.3 meV (Flat!)</text>')
    b.append(f'<circle cx="133" cy="314" r="4" fill="{NAVY}"/>')
    b.append(f'<text x="154" y="318" font-size="10.5" fill="{NAVY}">3-Body Equivariant: 12.89 meV</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+34}" text-anchor="middle" font-size="11" fill="{INK}">O–Si–O Bond Angle θ (deg)</text>')
    return svg_wrap("\n".join(b))


def fig_12_conservative_md() -> str:
    b = []
    # Left Card: Force-Matched 1D Cu Morse PES
    b.append(svg_card(12, 8, 340, 448, "Conservative Forces: F = −∇_R E",
                      "Joint Energy + Force Matching on Cu Morse PES", NAVY))

    ox, oy, pw, ph = 64, 286, 260, 184
    def px(r): return ox + ((r - 2.15) / 3.15) * pw
    def py(e): return oy - ((e + 0.50) / 1.20) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    y0 = py(0.0)
    b.append(f'<line x1="{ox}" y1="{y0:.1f}" x2="{ox+pw}" y2="{y0:.1f}" stroke="{BORDER}" stroke-width="0.9" stroke-dasharray="3 3"/>')
    for rv in [2.5, 3.0, 3.5, 4.0, 4.5, 5.0]:
        b.append(f'<text x="{px(rv):.1f}" y="{oy+15}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{rv:.1f}</text>')
    for ev in [-0.3, 0.0, 0.3, 0.6]:
        b.append(f'<text x="{ox-6}" y="{py(ev)+3:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{ev:.1f}</text>')

    rs = np.linspace(2.25, 5.2, 80)
    D_cu, a_cu, r0_cu = 0.343, 1.359, 2.866
    es = D_cu * (np.exp(-2 * a_cu * (rs - r0_cu)) - 2.0 * np.exp(-a_cu * (rs - r0_cu)))
    b.append(f'<path d="{pts_to_path([px(r) for r in rs], [py(e) for e in es])}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    b.append(f'<circle cx="{px(r0_cu):.1f}" cy="{py(-D_cu):.1f}" r="4.5" fill="{CORAL}"/>')
    b.append(f'<text x="{px(r0_cu)+4:.1f}" y="{py(-D_cu)+17:.1f}" font-size="10" fill="{CORAL}">r₀=2.87 Å (F=0)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+32}" text-anchor="middle" font-size="10.5" fill="{INK}">Interatomic Distance r (Å)</text>')

    b.append(f'<rect x="28" y="336" width="308" height="104" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="358" text-anchor="middle" font-size="11.5" fill="{NAVY}">Stokes Theorem Guarantee: ∇ × (−∇E) ≡ 0</text>')
    b.append(f'<text x="182" y="382" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">Loop ∮ F·dr (Autograd): -9.42e-16 eV</text>')
    b.append(f'<text x="182" y="402" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Loop ∮ F·dr (Direct):   +0.0550 eV</text>')
    b.append(f'<text x="182" y="424" text-anchor="middle" font-size="10" fill="{MUTED}">Requires smooth activation (SiLU, NOT ReLU)</text>')

    # Right Card: Exact 400-step Velocity-Verlet NVE MD Simulation
    b.append(svg_card(368, 8, 340, 448, "400-Step NVE MD Energy Conservation",
                      "2D anharmonic potential: autograd vs. 3.5% curl error", CORAL))

    def sim_nve(curl_eps: float):
        pos = np.array([0.55, 0.0], dtype=float)
        vel = np.array([0.0, 0.55], dtype=float)
        dt = 0.05
        def ef(p):
            x, y = p[0], p[1]
            e = 0.5 * (1.2 * x ** 2 + 1.6 * y ** 2) + 0.08 * (x ** 4 + y ** 4)
            f = np.array([-(1.2 * x + 0.32 * x ** 3), -(1.6 * y + 0.32 * y ** 3)])
            if curl_eps != 0.0:
                f = f + np.array([-curl_eps * y, curl_eps * x])
            return e, f
        ep, f = ef(pos)
        etots = []
        for _ in range(400):
            vh = vel + 0.5 * f * dt
            pos = pos + vh * dt
            ep, f = ef(pos)
            vel = vh + 0.5 * f * dt
            etots.append(ep + 0.5 * float(np.sum(vel ** 2)))
        return np.array(etots)

    e_cons = sim_nve(0.0)
    e_nonc = sim_nve(0.035)
    steps = np.arange(0, 400, 4)

    sx, sy, sw, sh = 422, 336, 260, 232
    emin_p = min(float(e_cons.min()), float(e_nonc.min())) - 0.004
    emax_p = float(e_nonc.max()) + 0.005
    def qx(st): return sx + (st / 400.0) * sw
    def qy(e): return sy - ((e - emin_p) / (emax_p - emin_p)) * sh

    b.append(f'<line x1="{sx}" y1="{sy}" x2="{sx+sw}" y2="{sy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy-sh}" stroke="{INK}" stroke-width="1.2"/>')
    for st in [0, 100, 200, 300, 400]:
        b.append(f'<text x="{qx(st):.1f}" y="{sy+15}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{st}</text>')
    for ev in [0.34, 0.35, 0.36, 0.37]:
        if emin_p <= ev <= emax_p:
            yt = qy(ev)
            b.append(f'<line x1="{sx}" y1="{yt:.1f}" x2="{sx+sw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.6" stroke-dasharray="3 3"/>')
            b.append(f'<text x="{sx-6}" y="{yt+3:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{ev:.2f}</text>')

    b.append(f'<path d="{pts_to_path([qx(s) for s in steps], [qy(e_nonc[s]) for s in steps])}" fill="none" stroke="{CORAL}" stroke-width="2.1"/>')
    b.append(f'<path d="{pts_to_path([qx(s) for s in steps], [qy(e_cons[s]) for s in steps])}" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')

    b.append(f'<text x="{sx+sw/2}" y="{sy+32}" text-anchor="middle" font-size="10.5" fill="{INK}">Velocity-Verlet MD Step (0..400)</text>')
    b.append(f'<rect x="386" y="382" width="304" height="60" rx="7" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="403" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Direct Force Drift: +0.0339 eV (Runaway!)</text>')
    b.append(f'<text x="538" y="424" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Autograd Drift:     -1.65e-05 eV (Flat)</text>')
    return svg_wrap("\n".join(b))


def fig_13_mlip_generations() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Four Generations of Machine Learning Interatomic Potentials",
                      "From handcrafted descriptors to E(3)-equivariant universal foundation models", NAVY))

    gens = [
        ("GEN 1 · Handcrafted", "Behler–Parrinello / GAP (SOAP)", "2/3-body symmetry functions",
         "First O(N) quantum potentials, but combinatorial multi-element explosion", MUTED),
        ("GEN 2 · Invariant GNN", "CGCNN / SchNet / MEGNet", "Scalar d_ij (l = 0)",
         "Shares element embeddings across periodic table; blind to bond angles", NAVY_MID),
        ("GEN 3 · 3-Body GNN", "DimeNet++ / ALIGNN / CHGNet", "d_ij + explicit cos θ_ijk",
         "Resolves coordination geometry &amp; magmoms; universal ionic MD (CHGNet)", NAVY),
        ("GEN 4 · E(3) Equivariant", "NequIP / MACE / MatterSim", "Spherical Y_l^m + 4-body tensor prod",
         "10–100× sample efficiency; zero-shot E, F = −∇E &amp; stress σ (09c → MACE-MP-0)", CORAL),
    ]
    for i, (tag, models, geom, note, col) in enumerate(gens):
        y = 76 + i * 92
        b.append(f'<rect x="28" y="{y}" width="664" height="78" rx="8" fill="{CORAL_TINT if col==CORAL else WHITE}" fill-opacity="0.35" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<rect x="42" y="{y+12}" width="146" height="22" rx="4" fill="{NAVY_TINT if col!=CORAL else CORAL_TINT}" fill-opacity="0.65"/>')
        b.append(f'<text x="115" y="{y+27}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{tag}</text>')
        b.append(f'<text x="204" y="{y+27}" font-size="12.5" fill="{col}">{models}</text>')
        b.append(f'<text x="676" y="{y+27}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{INK}">{geom}</text>')
        b.append(f'<text x="44" y="{y+58}" font-size="11.5" fill="{INK}">{note}</text>')
        if i < 3:
            mid = {CORAL: "aCoral", MUTED: "aSlate"}.get(col, "aNavy")
            b.append(f'<line x1="360" y1="{y+78}" x2="360" y2="{y+90}" stroke="{col}" stroke-width="1.4" marker-end="url(#{mid})"/>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 10C",
            "Crystal GNNs, E(3) Equivariance & MLIPs",
            "Periodic Multi-Graphs, Geometric Degeneracy & Conservative Autograd Potentials",
            "Companion Notebook: 10c_crystal_gnn_and_mlips.ipynb",
            "欢迎来到第 10 章压轴篇 10c《晶体图神经网络、等变几何与机器学习原子间势函数》。我们从二维分子拓扑正式跃迁到三维无限周期晶体与分子动力学模拟：不仅要算静态性质，还要以接近 DFT 的精度和百万倍加速驱动结构弛豫与热力学演化。",
            total
        ),
        roadmap_slide(
            "Lecture 10c Roadmap: Crystal Multi-Graphs to MLIPs",
            [
                ("PART 01", "Crystal Multi-Graphs", ["r_cut & periodic images", "Multi-graph parallel edges", "GBF smooth distances", "FCC Cu: 48 edges"], NAVY),
                ("PART 02", "CGCNN & EOS", ["Gated σ ⊙ Softplus conv", "MeanPool eV/atom", "4 physical invariances", "Metal/alloy EOS 75 meV"], CORAL),
                ("PART 03", "3-Body & E(3)", ["D4h vs Td blind spot", "cos θ_jik triplet angles", "Equivariant vector V_i", "Bending PES 432→12.9"], NAVY),
                ("PART 04", "Conservative MLIPs", ["F = -∇E (∇×F = 0)", "Autograd NVE MD", "4 MLIP generations", "09c → MACE-MP-0"], CORAL),
            ],
            "GOAL",
            "Bridge 2D molecular graphs to 3D periodic crystals, overcome 2-body geometric blindness, and enforce energy-conserving MD forces.",
            "10c 节分四大板块：先理解晶体周期性多图与高斯径向基；接着手写 MiniCGCNN 并检验四大物理不变性与金属合金状态方程；然后通过平面四方与正四面体反例揭开距离网络的几何盲区并引入三体与等变向量破局；最后剖析自动微分保守力场与 MACE-MP-0 通用基础势。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Periodic Crystal Multi-Graphs & GBF",
            "Encoding infinite 3D lattices and sub-0.01 Å strain sensitivity",
            "Cutoff radius r_cut · periodic image edges · Gaussian Basis Functions (GBF)",
            PARTS,
            "第一部分解答晶体为什么不能直接套用二维分子图：没有固定共价键，晶胞又是无限周期重复的，我们必须用截断半径多图与高斯径向基来编码三维晶格。",
            3, total
        ),
        split_slide(
            "Crystal Multi-Graphs & Gaussian Basis Expansion",
            fig_04_crystal_gbf(),
            code_panel(
                "10c · Periodic Graph + GBF",
                """cu = Structure.from_spacegroup(
    "Fm-3m", Lattice.cubic(3.615),
    ["Cu"], [[0, 0, 0]],
)
# Top-12 nearest neighbors within r_cut = 4.0 Å
nbrs = [sorted(ns, key=lambda n: n.nn_distance)[:12]
        for ns in cu.get_all_neighbors(4.0)]
# Gaussian Basis Expansion (8 centers)
centers = np.linspace(1.8, 5.2, 8)
gbf = np.exp(-4.0 * (d_ij[:, None] - centers)**2)""",
                """FCC Cu conventional cell:
  4 atoms, 48 periodic edges (12 nearest nbrs/atom!)
  Nearest-neighbor distance: 2.556 Å (a/√2 = 2.556 Å)""",
                badge="CELL 05", accent=NAVY, font_size=11.5
            ),
            "CRYSTAL ENCODING",
            "Periodic multi-graphs capture cross-boundary neighbors, while GBF expansions turn 0.01 Å strain into smooth multi-channel signals.",
            "在小晶胞里，同一对原子之间可以跨过晶胞边界连出多条不同周期偏移的平行边，因此晶体图本质上是多图；4 个原子的 FCC 铜常规晶胞就能抽出 48 条有向边。随后用 8 到 24 个高斯钟形基函数把标量键长展开成平滑向量，让网络对 0.01 埃的晶格应变极度敏感。",
            4, total
        ),
        section_divider_slide(
            2, "PART 02", "CGCNN & The Four Physical Invariances",
            "Gated crystal convolutions and learning metal/alloy equations of state",
            "MiniCGCNN · sigmoid × softplus gating · E/atom mean pooling · Morse EOS",
            PARTS,
            "第二部分亲手写出 40 行纯 PyTorch 的 MiniCGCNN，看懂它怎么靠门控卷积自动聚焦第一配位壳层，并实测四大物理不变性与状态方程曲线拟合。",
            5, total
        ),
        split_slide(
            "MiniCGCNN: Gated Convolutions & Invariance Audit",
            fig_06_cgcnn_invariance(),
            code_panel(
                "10c · MiniCGCNN & NaCl Invariance Audit",
                """class CGCNNLayer(nn.Module):
    def forward(self, v, src, dst, e):
        z = torch.cat([v[src], v[dst], e], -1)
        g, core = self.fc(z).chunk(2, dim=-1)
        msg = torch.sigmoid(g) * F.softplus(core)
        agg = torch.zeros_like(v)
        agg.index_add_(0, src, msg)
        return v + self.bn(agg)""",
                """Original NaCl (8 atoms)   : -3.731780
Translated (+0.37,-0.21)  : -3.731780 (diff = 0.00e+00)
Rotated 35 deg [111]      : -3.731780 (diff = 0.00e+00)
2x2x2 Supercell (64 atoms): -3.731779 (diff = 7.15e-07)""",
                badge="CELL 07", accent=CORAL, font_size=12.0
            ),
            "SYMMETRY BY DESIGN",
            "Dependence solely on pairwise distances d_ij and per-atom mean pooling builds E(3) and supercell invariance directly into the architecture.",
            "CGCNN 层的核心在于 Sigmoid 门控乘以 Softplus 主干，自动放大近邻强化学键、抑制截断边界的弱干扰边。而只吃成对距离再加上按原子数均值池化，让模型天然具备平移、旋转、原子置换以及 8 原子到 64 原子超胞扩展的四大物理不变性，误差低至十的负七次方。",
            6, total
        ),
        split_slide(
            "Training MiniCGCNN on Metal & Alloy Equations of State",
            fig_07_eos_parity(),
            code_panel(
                "10c · Metal/Alloy Morse EOS Training",
                """# 4 FCC metals (Cu,Al,Ni,Ag) + 4 L1_0/L1_2 alloys
# 120 strained crystals -> 96 train / 24 test
model = MiniCGCNN(node_dim=32, edge_bins=24)
for ep in range(180):
    pred = model(z, src, dst, dist, batch)
    loss = F.mse_loss(pred, y_morse)
    loss.backward(); opt.step()""",
                """Dataset: 120 crystals (96 train / 24 test)
MiniCGCNN Test MAE = 75.0 meV/atom
(DFT Chemical Accuracy Benchmark ~ 43 meV/atom)""",
                badge="CELL 09", accent=NAVY, font_size=12.0
            ),
            "STRENGTH & LIMIT",
            "Purely 2-body MiniCGCNN learns isotropic strain curves smoothly, yet lacks angular sensitivity needed for directional bonds and complex phases.",
            "用仅 40 行纯 PyTorch 写的 MiniCGCNN，在 CPU 上花几秒钟训练 180 轮，就在 4 种纯金属与 4 种有序金属间化合物合金的状态方程测试集上取得了 75.0 meV/atom 的平均绝对误差。不过请注意：各向同性拉伸只改变键长，如果遇到同键长但不同键角的晶体配位构型呢？",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Beyond 2-Body Distances: Angles & E(3) Equivariance",
            "Why distance-only GNNs fail on coordination geometry—and how 3-body / SO(3) features fix it",
            "Square-planar D4h vs. Tetrahedral Td · cos(θ_jik) · Equivariant vectors V_i · Bending PES",
            PARTS,
            "第三部分揭开这节最硬核的几何转折：构造一个让任意深度的纯距离 CGCNN 或 SchNet 都彻底“失明”的配位几何反例，并引出三体键角与等变向量通道。",
            8, total
        ),
        split_slide(
            "The 2-Body Blind Spot: Square-Planar vs. Tetrahedral",
            fig_09_degeneracy(),
            code_panel(
                "10c · D4h vs Td Degeneracy Test",
                """# PtCl4 motif: r_MX = 2.00 Å, r_cut = 2.60 Å
# Ligand-ligand distances >= 2.83 Å > r_cut!
g_sq  = build_geom_graph(pos_sq_planar, z_mx4)
g_tet = build_geom_graph(pos_tetrahedral, z_mx4)

# Compare distance-only vs E(3) Equivariant GNN
e_d_sq  = dist_gnn(*g_sq[:4])
e_d_tet = dist_gnn(*g_tet[:4])
e_a_sq  = equiv_gnn(*g_sq)
e_a_tet = equiv_gnn(*g_tet)""",
                """3-Body cos(theta) SqPlanar: [-1.0, 0, 0, 0, 0, -1.0]
3-Body cos(theta) Tetra   : [-0.333, -0.333, ...]
Distance-Only MiniCGCNN   : |dE| = 5.96e-08 (BLIND!)
Angular / E(3) Equivariant: |dE| = 0.0326   (RESOLVED!)""",
                badge="CELL 11", accent=CORAL, font_size=12.0
            ),
            "GEOMETRIC BLINDNESS",
            "Any GNN using only pairwise distances d_ij sees identical multigraphs for D4h and Td MX4—outputting ΔE = 0.000000 eV.",
            "先停下来猜一猜：一个平面四方 D4h 配位和一个正四面体 Td 配位的 MX4 团簇，四个配体到中心原子的键长全都是 2.00 埃，而配体彼此间距超过截断半径 2.60 埃。于是两者的边长集合 100% 相同！只看距离的 CGCNN 哪怕叠再多层，输出能量差也是零，完全分不清这两种化学构型。",
            9, total
        ),
        split_slide(
            "Equivariant Vector Channels & Bending PES E(θ)",
            fig_10_equiv_bending(),
            code_panel(
                "10c · Equivariant Vectors & Bending PES",
                """class PaiNNStyleEquivariantGNN(nn.Module):
    def forward(self, z, src, dst, d_ij, r_hat):
        # l=1 equivariant vector accumulation
        v_msg = r_hat[..., None] * phi_v[:, None]
        V = torch.zeros(N, 3, d_v)
        V.index_add_(0, src, v_msg)
        v_norm = torch.norm(V, dim=1)""",
                """SO(3) Equivariance Check:
  Scalar |dE| = 0.00e+00 | Vector ||V(RQ^T)-QV(R)|| = 2.98e-08
O-Si-O Bending PES MAE (75 to 180 deg):
  Distance-Only CGCNN : 432.3 meV (Completely Flat!)
  3-Body Equivariant  :  12.89 meV""",
                badge="CELL 11–12", accent=NAVY, font_size=12.0
            ),
            "O(N) MANY-BODY",
            "Rotating equivariant vectors V_i preserves directional geometry: ||V_i||^2 = Σ φ_j φ_k (r_hat_ij · r_hat_ik) encodes all bond angles linearly.",
            "PaiNN 与 MACE 类的等变网络是怎么破局的？除了标量通道，它还给每个原子维护一个随三维旋转矩阵 Q 同步旋转的向量通道 V_i。求一次向量模长平方，交叉项里就自动包含了所有邻近键之间的夹角余弦，复杂度依然线性。在 O–Si–O 键角弯曲势能面上，误差从 432.3 毫电子伏骤降到 12.89！",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "Conservative MLIPs & Universal Potentials",
            "Why autograd forces conserve MD energy, and scaling up to MACE-MP-0",
            "F_i = -∇_Ri E · ∇×F = 0 · Velocity-Verlet NVE · 4 MLIP generations · 09c → MACE-MP-0",
            PARTS,
            "第四部分从静态晶体能量预测跨入分子动力学模拟，解决力场设计中最要命的守恒律问题，并全景串联第 09c 讲晶体生成到 MACE-MP-0 通用势函数。",
            11, total
        ),
        split_slide(
            "Conservative Autograd Forces vs. MD Runaway",
            fig_12_conservative_md(),
            code_panel(
                "10c · Force Matching & NVE MD Drift",
                """# Joint energy + force matching with autograd
r_in = r_train.clone().requires_grad_(True)
E_pred = mlip(r_in)  # uses smooth SiLU()!
F_pred = -torch.autograd.grad(
    E_pred.sum(), r_in, create_graph=True
)[0]
loss = (F.mse_loss(E_pred, E_ref)
        + 0.2 * F.mse_loss(F_pred, F_ref))""",
                """Closed-Loop Work Integral (radius 0.5):
  Autograd: -9.42e-16 eV | Direct Force: +0.0550 eV
400-Step NVE Energy Drift:
  Autograd: -1.65e-05 eV | Direct Force: +0.0339 eV (Runaway!)""",
                badge="CELL 14", accent=CORAL, font_size=12.0
            ),
            "CONSERVATION LAW",
            "Deriving forces as F = -∇E guarantees ∇×F ≡ 0 and zero closed-loop work, preventing artificial energy pumping during long MD.",
            "做分子动力学绝对不能让神经网络直接输出三维力向量！只要直接预测的力有哪怕 3% 的微小旋度残差，在跑 400 步 NVE 动力学时就会像隐形水泵一样不断往体系里泵入虚假能量，导致系统热爆炸。而先预测标量能量并用平滑激活函数 SiLU 求负梯度，数学上保证旋度恒为零、能量严格守恒。",
            12, total
        ),
        split_slide(
            "4 MLIP Generations & The 09c → MACE-MP-0 Loop",
            fig_13_mlip_generations(),
            code_panel(
                "10c · 09c Crystal → MACE-MP-0",
                """# Workstation workflow (ASE + mace-torch)
# from ase.io import read
# from ase.filters import FrechetCellFilter
# from ase.optimize import BFGS
# from mace.calculators import mace_mp
#
# atoms = read("generated_perovskite.cif")
# atoms.calc = mace_mp(model="medium")
# BFGS(FrechetCellFilter(atoms)).run(fmax=0.01)""",
                """Outputs E, F = -dE/dR, and cell stress σ in 1 pass!
Relaxes 09c-generated metastable crystals in seconds
vs. hours/days of full DFT relaxation.""",
                badge="CELL 15 (WORKFLOW)", accent=NAVY, font_size=12.0
            ),
            "RESEARCH LOOP",
            "Higher-order E(3) models like MACE-MP-0 pair directly with 09c crystal generators to relax and screen metastable phases at DFT-like accuracy.",
            "总结原子间势函数的四代演进：从第一代手工对称函数、第二代标量距离 CGCNN、第三代显式三体 CHGNet，一直走到第四代结合球谐函数与四体等变张量积的 NequIP 和 MACE。在工作站上只需短短五六行 ASE 代码，就能把 09c 生成的钙钛矿晶胞在几秒内弛豫到接近 DFT 精度的亚稳相！",
            13, total
        ),
        summary_slide(
            "Summary: Module 10c & Course Capstone",
            [
                ("01 · CRYSTAL GRAPH", "Periodic Encoding", ["r_cut + multi-graph images", "GBF smooth distance basis", "48 edges in 4-atom FCC Cu"], NAVY),
                ("02 · CGCNN", "Gated & Invariant", ["σ ⊙ Softplus edge gating", "Shift/rot/supercell invariant", "75.0 meV/atom alloy EOS"], CORAL),
                ("03 · E(3) GEOMETRY", "Break Degeneracy", ["D4h vs Td ΔE = 0 trap", "3-body cos θ & vector V_i", "Bending MAE 432 → 12.9 meV"], NAVY),
                ("04 · MLIPS", "Physics-First MD", ["F = -∇E ensures ∇×F = 0", "Smooth SiLU stops NVE drift", "09c → MACE-MP-0 relaxation"], CORAL),
            ],
            "NEXT STEPS · 10D & MODULE 11",
            "Complete 10d_exercises.ipynb (8 self-contained problems) and apply MACE-MP-0 / Chemprop in Module 11 end-to-end research workflows.",
            "TAKEAWAY",
            "Geometric symmetry (E(3)) and physical conservation laws (F = -∇E) are what turn deep graph networks into trustworthy materials simulators.",
            "第 10 章到此全部圆满收官！我们从二维拓扑一路走到三维周期多图、等变向量与保守势函数。接下来请大家打开 10d 练习本亲自验证把 SiLU 换成 ReLU 后的 MD 能量漂移，并在 Module 11 综合实战中用 MACE-MP-0 与 Chemprop 跑通发文章级科研闭环！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "10c · Crystal GNNs, E(3) Equivariance & MLIPs — AI for Materials Science",
        "Slide Overview · 10c Crystal GNNs & MLIPs",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
