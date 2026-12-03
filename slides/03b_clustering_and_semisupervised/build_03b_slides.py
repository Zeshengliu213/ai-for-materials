#!/usr/bin/env python3
"""Build 03b · Clustering, Family Trees & Semi-Supervised Learning HTML Slide Deck."""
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
    (1, "01 · K-means"),
    (2, "02 · DBSCAN & GMM"),
    (3, "03 · Trees & Split"),
    (4, "04 · Semi-Supervised"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 03B ───────────────────────────────────────────

def fig_04_kmeans_dance() -> str:
    b = []
    # Top Card: 3-step Assign <-> Update Dance
    b.append(svg_card(12, 8, 696, 266, "K-means Mechanics: The Assign ↔ Update Two-Step Dance",
                      "Alternating centroid assignment & mean updates converges monotonically", NAVY))
    steps = [
        ("STEP 1", "k-means++ Seeds", "Spread initial centroids", NAVY),
        ("STEP 2", "Assign Nearest μ_c", "Voronoi hard partition", NAVY_MID),
        ("STEP 3", "Update μ_c = Mean", "Shift to cluster center", CORAL),
    ]
    for i, (tag, hd, sub, col) in enumerate(steps):
        x = 30 + i * 230
        b.append(f'<rect x="{x}" y="76" width="196" height="176" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+98}" y="98" text-anchor="middle" font-size="11" fill="{col}">{tag}</text>')
        b.append(f'<text x="{x+98}" y="118" text-anchor="middle" font-size="13" fill="{INK}">{hd}</text>')
        b.append(f'<text x="{x+98}" y="238" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')
        # Mini schematic inside each box
        cx, cy = x + 98, 174
        if i == 0:
            for px, py, sc in [(cx-42, cy-18, NAVY), (cx+38, cy+16, CORAL), (cx+6, cy-26, NAVY_MID)]:
                b.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{sc}"/>')
            for dx, dy in [(-24,14), (24,-6), (-12,-28), (44,-14), (-38,-6), (18,24)]:
                b.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="2.6" fill="{BORDER}"/>')
        elif i == 1:
            b.append(f'<line x1="{cx}" y1="{cy-38}" x2="{cx}" y2="{cy+38}" stroke="{BORDER}" stroke-width="1.2" stroke-dasharray="3 3"/>')
            for dx, dy in [(-34,-18), (-20,12), (-42,16), (-18,-10)]:
                b.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3" fill="{NAVY}" fill-opacity="0.7"/>')
            for dx, dy in [(26,-16), (38,10), (18,22), (44,-6)]:
                b.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3" fill="{CORAL}" fill-opacity="0.7"/>')
            b.append(f'<circle cx="{cx-30}" cy="{cy}" r="5" fill="none" stroke="{NAVY}" stroke-width="2"/>')
            b.append(f'<circle cx="{cx+30}" cy="{cy}" r="5" fill="none" stroke="{CORAL}" stroke-width="2"/>')
        else:
            b.append(f'<circle cx="{cx-34}" cy="{cy-14}" r="4" fill="none" stroke="{BORDER}" stroke-width="1.5"/>')
            b.append(f'<circle cx="{cx+14}" cy="{cy+10}" r="5.5" fill="{CORAL}"/>')
            b.append(f'<line x1="{cx-28}" y1="{cy-11}" x2="{cx+7}" y2="{cy+6}" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
            for dx, dy in [(28,-12), (34,18), (4,22), (18,-4)]:
                b.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="2.8" fill="{CORAL_MID}"/>')
        if i < 2:
            b.append(f'<line x1="{x+198}" y1="164" x2="{x+226}" y2="164" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    # Bottom Card: Objective + n_init
    b.append(svg_card(12, 290, 696, 166, "Optimization Objective: Minimizing Within-Cluster Inertia", None, CORAL))
    b.append(f'<rect x="32" y="346" width="380" height="92" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="222" y="376" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">min  Σ_c Σ_(i∈C_c) ||x_i − μ_c||²</text>')
    b.append(f'<text x="222" y="402" text-anchor="middle" font-size="11.5" fill="{INK}">Assumes roughly spherical, equal-variance clusters</text>')
    b.append(f'<text x="222" y="424" text-anchor="middle" font-size="11" fill="{MUTED}">Decreases monotonically at every Assign / Update step</text>')

    b.append(f'<rect x="428" y="346" width="260" height="92" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="558" y="376" text-anchor="middle" font-size="12.5" fill="{CORAL}">Avoiding Bad Local Optima</text>')
    b.append(f'<text x="558" y="402" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">init="k-means++", n_init=10</text>')
    b.append(f'<text x="558" y="424" text-anchor="middle" font-size="11" fill="{MUTED}">Picks lowest inertia across 10 runs</text>')
    return svg_wrap("\n".join(b))


def fig_05_elbow_sil() -> str:
    b = []
    # Top Card: Dual Chart (Inertia vs Silhouette on LKB-P)
    b.append(svg_card(12, 8, 696, 304, "Model Selection on LKB-P (348 × 28D): Inertia vs. Silhouette",
                      "Inertia always falls with k; Silhouette checks cohesion vs. separation", NAVY))

    ks = [2, 3, 4, 5, 6, 7]
    inertia = [7141.2, 5856.5, 5150.5, 4579.6, 4285.0, 4075.6]
    sil = [0.249, 0.211, 0.208, 0.219, 0.182, 0.179]

    ox, oy, pw, ph = 86, 266, 540, 178
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox+pw}" y1="{oy}" x2="{ox+pw}" y2="{oy-ph}" stroke="{CORAL}" stroke-width="1.2"/>')

    def px(k): return ox + 45 + (k - 2) * 90
    def py_in(v): return oy - ((v - 3500.0) / 4000.0) * ph
    def py_sil(v): return oy - (v / 0.34) * ph

    for iv in [4000, 5000, 6000, 7000]:
        yt = py_in(iv)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.6" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-8}" y="{yt+4:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{iv}</text>')
    for sv in [0.10, 0.15, 0.20, 0.25, 0.30]:
        yt = py_sil(sv)
        b.append(f'<text x="{ox+pw+8}" y="{yt+4:.1f}" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{sv:.2f}</text>')

    # Silhouette bars
    for k, s in zip(ks, sil):
        cx = px(k)
        ys = py_sil(s)
        bh = oy - ys
        b.append(f'<rect x="{cx-16}" y="{ys:.1f}" width="32" height="{bh:.1f}" rx="3" fill="{CORAL}" fill-opacity="0.24" stroke="{CORAL}" stroke-width="1.1"/>')
        b.append(f'<text x="{cx}" y="{ys-6:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{s:.3f}</text>')
        b.append(f'<text x="{cx}" y="{oy+18}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">k={k}</text>')

    # Inertia line
    ixs = [px(k) for k in ks]
    iys = [py_in(v) for v in inertia]
    b.append(f'<path d="{pts_to_path(ixs, iys)}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    for x, y, v in zip(ixs, iys, inertia):
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{WHITE}" stroke="{NAVY}" stroke-width="2"/>')

    b.append(f'<text x="36" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{NAVY}" transform="rotate(-90 36 {oy-ph/2})">Inertia</text>')
    b.append(f'<text x="676" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{CORAL}" transform="rotate(-90 676 {oy-ph/2})">Silhouette</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+36}" text-anchor="middle" font-size="11" fill="{MUTED}">Peaks at k=2 (0.249) and local bump at k=5 (0.219)</text>')

    # Bottom Card: Silhouette Formula
    b.append(svg_card(12, 328, 696, 128, "Sample Silhouette Coefficient: s_i = (b_i − a_i) / max(a_i, b_i) ∈ [−1, +1]", None, CORAL))
    b.append(f'<rect x="32" y="384" width="210" height="56" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="137" y="407" text-anchor="middle" font-size="12" fill="{NAVY}">a_i: Intra-cluster dist</text>')
    b.append(f'<text x="137" y="426" text-anchor="middle" font-size="10.5" fill="{MUTED}">Mean dist to own cluster</text>')

    b.append(f'<rect x="256" y="384" width="210" height="56" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="361" y="407" text-anchor="middle" font-size="12" fill="{CORAL}">b_i: Nearest-other dist</text>')
    b.append(f'<text x="361" y="426" text-anchor="middle" font-size="10.5" fill="{MUTED}">Mean dist to closest neighbor</text>')

    b.append(f'<rect x="480" y="384" width="208" height="56" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="584" y="407" text-anchor="middle" font-size="12" fill="{INK}">s_i → +1 (Crisp)</text>')
    b.append(f'<text x="584" y="426" text-anchor="middle" font-size="10.5" fill="{CORAL}">s_i &lt; 0 (Misassigned)</text>')
    return svg_wrap("\n".join(b))


def fig_07_moons_dbscan() -> str:
    b = []
    # Generate deterministic make_moons-like geometry for plotting
    t = np.linspace(0, math.pi, 45)
    m1x = np.cos(t)
    m1y = np.sin(t)
    m2x = 1.0 - np.cos(t)
    m2y = 0.5 - np.sin(t)
    outliers = [(-1.5, 1.5), (2.4, 1.4), (0.5, -1.2), (-1.3, -1.0), (2.2, -0.9)]

    def map_pt(ox, oy, pw, ph, vx, vy):
        px = ox + ((vx + 1.8) / 4.5) * pw
        py = oy - ((vy + 1.4) / 3.2) * ph
        return px, py

    # Left Card: K-means failure
    b.append(svg_card(12, 8, 340, 448, "K-means (k = 2): Fails on Moons", "ARI = 0.247 · Forces 5 outliers into clusters", CORAL))
    ox, oy, pw, ph = 32, 392, 300, 290
    b.append(f'<rect x="{ox}" y="{oy-ph}" width="{pw}" height="{ph}" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    # Vertical split boundary
    xb, _ = map_pt(ox, oy, pw, ph, 0.5, 0.0)
    b.append(f'<line x1="{xb:.1f}" y1="{oy-ph+6}" x2="{xb:.1f}" y2="{oy-6}" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    for x, y in list(zip(m1x, m1y)) + list(zip(m2x, m2y)) + outliers:
        px, py = map_pt(ox, oy, pw, ph, x, y)
        col = NAVY if x < 0.5 else CORAL
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{col}" fill-opacity="0.72"/>')
    b.append(f'<text x="182" y="422" text-anchor="middle" font-size="11.5" fill="{CORAL}">Linear Voronoi boundary slices both moons!</text>')
    b.append(f'<text x="182" y="440" text-anchor="middle" font-size="11" fill="{MUTED}">All 5 outliers falsely labeled as members</text>')

    # Right Card: DBSCAN success
    b.append(svg_card(368, 8, 340, 448, "DBSCAN (eps = 0.22): Density Wins", "ARI = 1.000 · Flags all 5 outliers as −1", NAVY))
    ox2 = 388
    b.append(f'<rect x="{ox2}" y="{oy-ph}" width="{pw}" height="{ph}" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    for x, y in zip(m1x, m1y):
        px, py = map_pt(ox2, oy, pw, ph, x, y)
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{NAVY}" fill-opacity="0.78"/>')
    for x, y in zip(m2x, m2y):
        px, py = map_pt(ox2, oy, pw, ph, x, y)
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{NAVY_MID}" fill-opacity="0.78"/>')
    for x, y in outliers:
        px, py = map_pt(ox2, oy, pw, ph, x, y)
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="none" stroke="{CORAL}" stroke-width="1.8"/>')
        b.append(f'<text x="{px+7:.1f}" y="{py+3:.1f}" font-size="9.5" font-family="Consolas, monospace" fill="{CORAL}">-1</text>')
    b.append(f'<text x="538" y="422" text-anchor="middle" font-size="11.5" fill="{NAVY}">Chains dense regions into arbitrary crescents</text>')
    b.append(f'<text x="538" y="440" text-anchor="middle" font-size="11" fill="{MUTED}">No need to guess k in advance</text>')
    return svg_wrap("\n".join(b))


def fig_08_dbscan_eps() -> str:
    b = []
    # Top 3 diagnostic panels
    panels = [
        ("eps = 0.08 (Too Small)", "22 clusters · 99 noise", "Shatters moons into fragments", CORAL),
        ("eps = 0.22 (Sweet Spot ✓)", "2 clusters · 5 noise", "Clean moons + exact 5 outliers", NAVY),
        ("eps = 0.80 (Too Large)", "1 cluster · 3 noise", "Merges distinct families into 1", CORAL),
    ]
    for i, (hd, res, desc, col) in enumerate(panels):
        x = 12 + i * 238
        b.append(svg_card(x, 8, 220, 276, hd, res, col))
        cx, cy = x + 110, 160
        r_eps = [11, 24, 50][i]
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r_eps}" fill="{col}" fill-opacity="0.10" stroke="{col}" stroke-width="1.3" stroke-dasharray="4 3"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{col}"/>')
        for dx, dy in [(-18,-10), (-10,16), (20,-14), (24,18), (-36,24), (42,-28)]:
            b.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3" fill="{NAVY_MID if i==1 else MUTED}"/>')
        b.append(f'<text x="{cx}" y="252" text-anchor="middle" font-size="11" fill="{INK}">{desc}</text>')

    # Bottom Card: Parameter Roles
    b.append(svg_card(12, 300, 696, 156, "DBSCAN Core Concepts: Core, Border & Noise (−1) Points", None, NAVY))
    items = [
        ("Core Point", "≥ min_samples within eps", NAVY),
        ("Border Point", "Within eps of a core point", NAVY_MID),
        ("Noise (−1)", "Isolated in sparse region", CORAL),
    ]
    for i, (t1, t2, col) in enumerate(items):
        x = 30 + i * 224
        b.append(f'<rect x="{x}" y="358" width="208" height="78" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+104}" y="386" text-anchor="middle" font-size="13" fill="{col}">{t1}</text>')
        b.append(f'<text x="{x+104}" y="414" text-anchor="middle" font-size="11.5" fill="{INK}">{t2}</text>')
    return svg_wrap("\n".join(b))


def fig_09_gmm_soft() -> str:
    b = []
    # Top Card: 28D Overfitting Warning + 5D PCA Elliptical Contours
    b.append(svg_card(12, 8, 696, 232, "GMM: 5D PCA Compression + Elliptical Covariance Contours",
                      "Avoids 28D overfitting (406 cov params/cluster on 348 ligands) via PCA(5)", NAVY))
    # Tilted ellipses
    b.append('<g transform="translate(195 144) rotate(-20)">')
    b.append(f'<ellipse cx="0" cy="0" rx="102" ry="42" fill="{NAVY}" fill-opacity="0.08" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<ellipse cx="0" cy="0" rx="58" ry="22" fill="none" stroke="{NAVY}" stroke-width="1" stroke-dasharray="3 3"/>')
    b.append('</g>')
    b.append('<g transform="translate(420 150) rotate(18)">')
    b.append(f'<ellipse cx="0" cy="0" rx="106" ry="44" fill="{CORAL}" fill-opacity="0.08" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<ellipse cx="0" cy="0" rx="62" ry="24" fill="none" stroke="{CORAL}" stroke-width="1" stroke-dasharray="3 3"/>')
    b.append('</g>')
    # Borderline point #302
    b.append(f'<circle cx="310" cy="146" r="6" fill="{WHITE}" stroke="{CORAL}" stroke-width="2.2"/>')
    b.append(f'<text x="310" y="106" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">#302 (NR2/NAr2)</text>')
    b.append(f'<line x1="310" y1="112" x2="310" y2="138" stroke="{CORAL}" stroke-width="1.2" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="195" y="216" text-anchor="middle" font-size="11" fill="{NAVY}">Cluster 1 (N(μ1, Σ1))</text>')
    b.append(f'<text x="420" y="216" text-anchor="middle" font-size="11" fill="{CORAL}">Cluster 2 (N(μ2, Σ2))</text>')
    # Right warning box inside Top Card
    b.append(f'<rect x="528" y="84" width="162" height="132" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="609" y="110" text-anchor="middle" font-size="11.5" fill="{CORAL}">28D Cov Trap!</text>')
    b.append(f'<text x="609" y="134" text-anchor="middle" font-size="10.5" fill="{INK}">28×29/2 = 406 params</text>')
    b.append(f'<text x="609" y="154" text-anchor="middle" font-size="10.5" fill="{INK}">per cluster vs 348 pts</text>')
    b.append(f'<text x="609" y="180" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">PCA(5) → 15/cluster</text>')
    b.append(f'<text x="609" y="202" text-anchor="middle" font-size="10.5" fill="{MUTED}">Safe &amp; 93%+ variance</text>')

    # Bottom Card: BIC Sweep (k=2..8) + 58 Transition-Zone Ligands
    b.append(svg_card(12, 256, 696, 200, "Verified 5D PCA GMM: BIC Sweep (k=2..8) &amp; 58 Transition Ligands", None, CORAL))
    # Left: BIC curve k=2..8
    bics = [(2, 6840.4), (3, 6795.1), (4, 6680.0), (5, 6688.6), (6, 6703.0), (7, 6783.2), (8, 6776.8)]
    ox, oy, pw, ph = 64, 422, 310, 100
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    bxs = [ox + 22 + i * 44 for i in range(len(bics))]
    bys = [oy - ((bv - 6650.0) / 220.0) * ph for _, bv in bics]
    b.append(f'<path d="{pts_to_path(bxs, bys)}" fill="none" stroke="{NAVY}" stroke-width="2.1"/>')
    for (kv, bv), px_i, py_i in zip(bics, bxs, bys):
        is_best = (kv == 4)
        b.append(f'<circle cx="{px_i:.1f}" cy="{py_i:.1f}" r="{5 if is_best else 3.8}" fill="{CORAL if is_best else WHITE}" stroke="{CORAL if is_best else NAVY}" stroke-width="1.8"/>')
        b.append(f'<text x="{px_i:.1f}" y="{oy+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL if is_best else INK}">k={kv}</text>')
    b.append(f'<text x="{bxs[2]:.1f}" y="{bys[2]-10:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">6680.0 (Min)</text>')
    b.append(f'<text x="38" y="{oy-ph/2}" text-anchor="middle" font-size="10.5" fill="{MUTED}" transform="rotate(-90 38 {oy-ph/2})">BIC</text>')

    # Right: Soft boundary audit summary + #302 probabilities
    b.append(f'<rect x="400" y="314" width="286" height="124" rx="7" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="543" y="338" text-anchor="middle" font-size="12" fill="{CORAL}">Soft Audit (k = 4, max P &lt; 0.80)</text>')
    b.append(f'<text x="543" y="362" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">58 / 348 transition ligands</text>')
    b.append(f'<text x="543" y="388" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">e.g. #302: [0.17, 0.49, 0.35, 0.00]</text>')
    b.append(f'<text x="543" y="414" text-anchor="middle" font-size="10.5" fill="{MUTED}">Flags hybrids sitting between families</text>')
    return svg_wrap("\n".join(b))


def fig_11_ward_dendrogram() -> str:
    b = []
    # Top Card: Ward Dendrogram with Verified Merge Heights + RDKit Icons
    b.append(svg_card(12, 8, 696, 304, "Ward Agglomerative Dendrogram: 348 LKB-P Phosphines",
                      "Tall vertical jumps expose 4 natural families [121, 115, 96, 16]", NAVY))

    # Y-axis scale 0..75
    ox, oy_bot, ph = 72, 268, 178
    def py(h): return oy_bot - (h / 75.0) * ph
    b.append(f'<line x1="{ox}" y1="{oy_bot}" x2="{ox}" y2="{oy_bot-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for hv in [0, 25, 50, 75]:
        yt = py(hv)
        b.append(f'<text x="{ox-8}" y="{yt+4:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{hv}</text>')
    b.append(f'<text x="34" y="{oy_bot-ph/2}" text-anchor="middle" font-size="11" fill="{MUTED}" transform="rotate(-90 34 {oy_bot-ph/2})">Ward Distance Δ</text>')

    # 4 family x-centers: F1 (121), F2 (115), F3 (96), F4 (16)
    xs = [164, 274, 384, 480]
    sub_hs = [24.73, 28.89, 30.53, 18.50]
    counts = ["121", "115", "96", "16"]
    for cx, sh, cnt in zip(xs, sub_hs, counts):
        y_top = py(sh)
        b.append(f'<polyline points="{cx-24},{oy_bot} {cx-24},{y_top:.1f} {cx+24},{y_top:.1f} {cx+24},{oy_bot}" fill="none" stroke="{NAVY}" stroke-width="1.6"/>')
        b.append(f'<text x="{cx}" y="{oy_bot+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">n={cnt}</text>')

    # Merge F1 + F2 at 36.98
    y_12 = py(36.98)
    m12 = (xs[0] + xs[1]) / 2
    b.append(f'<polyline points="{xs[0]},{py(sub_hs[0]):.1f} {xs[0]},{y_12:.1f} {xs[1]},{y_12:.1f} {xs[1]},{py(sub_hs[1]):.1f}" fill="none" stroke="{NAVY}" stroke-width="1.7"/>')
    # Merge (F1+F2) + F3 at 47.81
    y_123 = py(47.81)
    m123 = (m12 + xs[2]) / 2
    b.append(f'<polyline points="{m12},{y_12:.1f} {m12},{y_123:.1f} {xs[2]},{y_123:.1f} {xs[2]},{py(sub_hs[2]):.1f}" fill="none" stroke="{NAVY}" stroke-width="1.7"/>')
    # Merge All + F4 at 70.46
    y_all = py(70.46)
    b.append(f'<polyline points="{m123},{y_123:.1f} {m123},{y_all:.1f} {xs[3]},{y_all:.1f} {xs[3]},{py(sub_hs[3]):.1f}" fill="none" stroke="{NAVY}" stroke-width="1.8"/>')

    # Coral cut line at Δ = 33.5 (between 30.53 and 36.98)
    y_cut = py(33.5)
    b.append(f'<line x1="{ox}" y1="{y_cut:.1f}" x2="520" y2="{y_cut:.1f}" stroke="{CORAL}" stroke-width="1.6" stroke-dasharray="5 3"/>')
    b.append(f'<text x="518" y="{y_cut-6:.1f}" text-anchor="end" font-size="11" fill="{CORAL}">Cut → 4 families (Δ=33.5)</text>')

    # Representative RDKit phosphines on right
    b.append(f'<rect x="532" y="74" width="158" height="222" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="611" y="96" text-anchor="middle" font-size="11.5" fill="{NAVY}">Phosphine Motifs</text>')
    b.append(rdkit_svg_group("CP(C)C", 554, 102, 114, 72, bond_len=17, stroke_color=NAVY))
    b.append(f'<text x="611" y="182" text-anchor="middle" font-size="10.5" fill="{MUTED}">PMe3 (compact R)</text>')
    b.append(rdkit_svg_group("c1ccc(P(c2ccccc2)c2ccccc2)cc1", 544, 190, 134, 86, bond_len=13, stroke_color=CORAL))
    b.append(f'<text x="611" y="286" text-anchor="middle" font-size="10.5" fill="{MUTED}">PPh3 (aryl Ar)</text>')

    # Bottom Card: Ward Criterion Formula
    b.append(svg_card(12, 328, 696, 128, "Ward Linkage Criterion: Minimum Variance Growth", None, CORAL))
    b.append(f'<rect x="34" y="384" width="652" height="54" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="360" y="408" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">Δ(A, B) = [ |A|·|B| / (|A| + |B|) ] · ||μ_A − μ_B||²</text>')
    b.append(f'<text x="360" y="428" text-anchor="middle" font-size="11" fill="{MUTED}">Merges the two clusters causing the smallest jump in total within-cluster variance</text>')
    return svg_wrap("\n".join(b))


def fig_12_cluster_split() -> str:
    b = []
    # Top Card: Random KFold vs Cluster Split (GroupKFold)
    b.append(svg_card(12, 8, 696, 256, "Preventing Homolog Leakage: Random KFold vs. Cluster Split",
                      "AqSolDB (N = 8,438) · RandomForestRegressor 5-fold RMSE comparison", CORAL))

    # Left: Random KFold
    b.append(f'<rect x="30" y="76" width="316" height="170" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="188" y="98" text-anchor="middle" font-size="12.5" fill="{NAVY}">Random KFold(5): Optimistic</text>')
    b.append(f'<text x="188" y="118" text-anchor="middle" font-size="11" fill="{MUTED}">Near-identical analogs sit in both Train &amp; Val</text>')
    # Dots mixed across train/test
    for k in range(6):
        col = CORAL if k in (1, 4) else NAVY
        b.append(f'<circle cx="{76+k*44}" cy="156" r="8" fill="{col}" fill-opacity="0.75"/>')
    b.append(f'<text x="188" y="196" text-anchor="middle" font-size="11" fill="{INK}">Interpolating within same chemical family</text>')
    b.append(f'<text x="188" y="226" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{NAVY}">RMSE = 0.998 logS</text>')

    # Right: Cluster Split
    b.append(f'<rect x="374" y="76" width="316" height="170" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="532" y="98" text-anchor="middle" font-size="12.5" fill="{CORAL}">Cluster Split GroupKFold(5): Honest</text>')
    b.append(f'<text x="532" y="118" text-anchor="middle" font-size="11" fill="{MUTED}">Entire KMeans(10) clusters held out for Val</text>')
    for k in range(3):
        b.append(f'<circle cx="{430+k*26}" cy="156" r="8" fill="{NAVY}" fill-opacity="0.75"/>')
    for k in range(3):
        b.append(f'<circle cx="{560+k*26}" cy="156" r="8" fill="{CORAL}" fill-opacity="0.85"/>')
    b.append(f'<text x="532" y="196" text-anchor="middle" font-size="11" fill="{INK}">True cross-family extrapolation test</text>')
    b.append(f'<text x="532" y="226" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{CORAL}">RMSE = 1.287 (+29%)</text>')

    # Bottom Card: Homolog Leakage Example with RDKit
    b.append(svg_card(12, 280, 696, 176, "Why Random CV Leaks: Alkyl Homolog Cousins", None, NAVY))
    b.append(rdkit_svg_group("CCc1ccccc1", 52, 336, 140, 100, bond_len=18, stroke_color=NAVY))
    b.append(f'<text x="122" y="444" text-anchor="middle" font-size="11" fill="{NAVY}">Train: Ethylbenzene</text>')
    b.append(f'<line x1="208" y1="386" x2="292" y2="386" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="250" y="376" text-anchor="middle" font-size="10.5" fill="{CORAL}">Same Cluster</text>')
    b.append(rdkit_svg_group("CCCCc1ccccc1", 306, 336, 152, 100, bond_len=18, stroke_color=CORAL))
    b.append(f'<text x="382" y="444" text-anchor="middle" font-size="11" fill="{CORAL}">Val: Butylbenzene</text>')

    b.append(f'<rect x="478" y="344" width="210" height="92" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="583" y="370" text-anchor="middle" font-size="12" fill="{NAVY}">Takeaway for Mod 02/03</text>')
    b.append(f'<text x="583" y="394" text-anchor="middle" font-size="11" fill="{INK}">Cluster Split prevents</text>')
    b.append(f'<text x="583" y="414" text-anchor="middle" font-size="11" fill="{INK}">over-optimistic error bars</text>')
    return svg_wrap("\n".join(b))


def fig_14_label_spreading() -> str:
    b = []
    # Top Card: When LabelSpreading Shines (Moons: 6 labeled / 294 unlabeled)
    b.append(svg_card(12, 8, 696, 224, "When LabelSpreading Shines: Moons (6 Labeled / 294 Unlabeled)",
                      "Graph diffusion F^(t+1) = α S F^(t) + (1 − α) Y traces curved manifolds", NAVY))

    # Graph edges & nodes
    nodes = [
        (100, 134, "0", NAVY), (175, 106, "-1", BORDER), (168, 170, "-1", BORDER),
        (248, 138, "-1", BORDER), (324, 114, "-1", BORDER), (332, 178, "1", CORAL),
        (410, 146, "-1", BORDER),
    ]
    edges = [(0,1,NAVY), (0,2,NAVY), (1,2,NAVY_MID), (1,3,NAVY_MID), (2,3,NAVY_MID), (3,4,BORDER), (4,5,CORAL), (4,6,CORAL_MID), (5,6,CORAL)]
    for u, v, col in edges:
        x1, y1, _, _ = nodes[u]
        x2, y2, _, _ = nodes[v]
        b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.6" stroke-opacity="0.7"/>')
    for x, y, lbl, col in nodes:
        fill = col if lbl != "-1" else WHITE
        stroke = col if lbl != "-1" else MUTED
        tc = WHITE if lbl != "-1" else MUTED
        b.append(f'<circle cx="{x}" cy="{y}" r="15" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        b.append(f'<text x="{x}" y="{y+4}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{tc}">{lbl}</text>')

    b.append(f'<rect x="462" y="80" width="226" height="136" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="575" y="104" text-anchor="middle" font-size="12" fill="{NAVY}">Moons Manifold (6 Seeds)</text>')
    b.append(f'<text x="575" y="128" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">LogReg (6 pts): 0.847</text>')
    b.append(f'<text x="575" y="152" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">LabelSpread k=7: 1.000!</text>')
    b.append(f'<text x="575" y="178" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">k=3→0.541 | k=100→0.507</text>')
    b.append(f'<text x="575" y="200" text-anchor="middle" font-size="10.5" fill="{MUTED}">Fragment vs. bridge collapse</text>')

    # Bottom Card: 17D AqSolDB Honest Inductive Split vs Leakage Trap
    b.append(svg_card(12, 248, 696, 208, "17D AqSolDB Inductive Test (200 Blind) vs. Leaky Graph Trap", None, CORAL))
    bars = [
        ("Clean LogReg (50 lab)",   0.810, NAVY),
        ("Clean LabelSpread (k=15)",0.780, NAVY_MID),
        ("LEAKY Graph (30% test!)", 0.865, CORAL),
    ]
    for i, (lbl, acc, col) in enumerate(bars):
        y = 312 + i * 38
        bw = (acc - 0.5) * 620
        b.append(f'<text x="208" y="{y+16}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="220" y="{y+2}" width="{bw:.1f}" height="20" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{228+bw:.1f}" y="{y+16}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{acc:.3f}</text>')
    b.append(f'<rect x="514" y="310" width="174" height="122" rx="7" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="601" y="336" text-anchor="middle" font-size="11.5" fill="{CORAL}">Split &amp; Leakage Rule</text>')
    b.append(f'<text x="601" y="360" text-anchor="middle" font-size="10.5" fill="{INK}">50 lab + 750 pool</text>')
    b.append(f'<text x="601" y="378" text-anchor="middle" font-size="10.5" fill="{INK}">+ 200 blind test set</text>')
    b.append(f'<text x="601" y="400" text-anchor="middle" font-size="10.5" fill="{CORAL}">Leaking test labels</text>')
    b.append(f'<text x="601" y="418" text-anchor="middle" font-size="10.5" fill="{CORAL}">inflates 0.780→0.865!</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 03B",
            "Clustering, Family Trees & Semi-Supervised Learning",
            "K-means, DBSCAN, GMM, Hierarchical Trees, Cluster Split & Graph Label Spreading",
            "Companion Notebook: 03b_clustering_and_semisupervised.ipynb",
            "欢迎进入 03b 节《聚类、家族树与图半监督学习》。上一节我们用 PCA 和 t-SNE 画好了化学空间地图；这一节，我们教机器自动把分子划分成不同的化学家族，利用聚类防近亲泄漏检验，并挑战“只测 50 个实验标签、染遍 1,000 个分子”的图半监督学习。",
            total
        ),
        roadmap_slide(
            "Lecture 03b Roadmap: Four Unsupervised & Graph Engines",
            [
                ("PART 01", "K-means", ["k-means++ init & loop", "Inertia monotonic drop", "Silhouette Score k=2..7", "Spherical Voronoi limits"], NAVY),
                ("PART 02", "DBSCAN & GMM", ["Crescents ARI 0.25 vs 1.0", "Outlier flagging (-1)", "eps radius sensitivity", "GMM soft probabilities"], CORAL),
                ("PART 03", "Trees & Split", ["Ward linkage dendrogram", "4 LKB-P ligand families", "Cluster Split GroupKFold", "Exposing +29% extrap RMSE"], NAVY),
                ("PART 04", "Semi-Supervised", ["Moons 6 labels: 0.847→1.00", "AqSolDB clean vs leaky", "Ex 03b-1/2: eps, GMM, ARI", "Ex 03b-3: Cluster Split k"], CORAL),
            ],
            "GOAL",
            "Group unlabeled materials reliably, prevent analog leakage via Cluster Split, and leverage unlabeled geometry under tight budgets.",
            "03b 节按四大核心引擎展开：第一部分剖析 K-means 的两步舞与轮廓系数选 k；第二部分用 DBSCAN 征服弯月簇与抓噪点、用 GMM 输出软概率；第三部分用 Ward 层次树切出配体家族并用 Cluster Split 检验外推误差；第四部分实战图半监督 LabelSpreading。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "K-means: The Assign–Update Two-Step Dance",
            "Centroid-based partitioning and selecting k with Silhouette Score",
            "k-means++ init · Voronoi assign · Mean update · Inertia vs Silhouette",
            PARTS,
            "第一部分我们先看最经典也最快的聚类算法 K-means：它是怎么跳“认大哥、移中心”两步舞的，以及为什么选簇数 k 不能只看误差越来越小。",
            3, total
        ),
        split_slide(
            "K-means Mechanics: k-means++ Initialization & Convergence",
            fig_04_kmeans_dance(),
            code_panel(
                "03b · K-means on 348 LKB-P Ligands",
                '''from sklearn.cluster import KMeans

km = KMeans(
    n_clusters=4, init="k-means++",
    n_init=10, random_state=42
).fit(X_lkb)

print("Inertia:", round(km.inertia_, 1))
print("Counts :", np.bincount(km.labels_))''',
                '''Inertia: 5150.5
Counts : [111  87 129  21]''',
                badge="CONCEPT · K-MEANS", accent=NAVY, font_size=12.5
            ),
            "TWO-STEP DANCE",
            "Alternating nearest-centroid assignment and mean updates lowers inertia monotonically; k-means++ and n_init=10 guard against poor seeds.",
            "K-means 的流程就像跳两步舞：先用 k-means++ 把 k 个初始质心尽量撒开，然后不断循环“每个分子归顺离自己最近的质心 ↔ 把质心移动到簇内所有分子的平均位置”，直到质心不再挪窝。加上 n_init=10 重启十次挑最低惯性，就能稳稳避开糟糕的局部最优。",
            4, total
        ),
        split_slide(
            "Choosing k: Inertia Elbow vs. Silhouette Score on LKB-P",
            fig_05_elbow_sil(),
            code_panel(
                "03b · Sweeping k = 2..7 on LKB-P",
                '''from sklearn.metrics import (
    silhouette_score,
)

for k in range(2, 8):
    km = KMeans(
        n_clusters=k, n_init=10,
        random_state=42).fit(X_lkb)
    sil = silhouette_score(X_lkb, km.labels_)
    print(f"k={k} | In={km.inertia_:6.1f} "
          f"| Sil={sil:.3f}")''',
                '''k=2 | In=7141.2 | Sil=0.249
k=3 | In=5856.5 | Sil=0.211
k=4 | In=5150.5 | Sil=0.208
k=5 | In=4579.6 | Sil=0.219''',
                badge="SEC 01 · CODE", accent=NAVY, font_size=12.5
            ),
            "MODEL SELECTION",
            "Inertia drops strictly as k grows, whereas Silhouette Score balances tight cohesion (a_i) against inter-cluster separation (b_i).",
            "怎么挑簇数 k？注意千万别选 Inertia 最小的——k 等于样本数时惯性直接归零！我们把肘部法则和轮廓系数结合起来看：轮廓系数在 k=2 时最高（0.249），在 k=5 处还有一个局部小高峰（0.219），结合领域先验就能选出最合理的分簇粒度。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Beyond Spheres: DBSCAN & Gaussian Mixtures",
            "Density-connected manifolds, outlier flagging, and soft probability ellipses",
            "DBSCAN (eps, min_samples, -1 noise) · Make-moons ARI · GMM predict_proba()",
            PARTS,
            "K-means 天生只擅长画圆球形硬边界。第二部分请出两位高手：按密度连片且能抓噪点的 DBSCAN，以及能画椭圆、给软概率的高斯混合模型 GMM。",
            6, total
        ),
        split_slide(
            "DBSCAN vs. K-means: Non-Convex Crescents & Outliers",
            fig_07_moons_dbscan(),
            code_panel(
                "03b · Moons + Outliers Benchmark",
                '''from sklearn.cluster import DBSCAN
from sklearn.metrics import (
    adjusted_rand_score as ari,
)
km = KMeans(
    2, n_init=10, random_state=42
).fit_predict(X_all)
db = DBSCAN(eps=0.22,
            min_samples=5).fit_predict(X_all)
print("ARI KM:", round(ari(y_m, km[:300]), 3))
print("ARI DB:", round(ari(y_m, db[:300]), 3))
print("Noise :", int((db == -1).sum()))''',
                '''ARI KM: 0.247
ARI DB: 1.000
Noise : 5''',
                badge="SEC 02 · PART 1", accent=CORAL, font_size=12.5
            ),
            "DENSITY WINS",
            "DBSCAN discovers curved non-convex manifolds without needing k and isolates all 5 sparse anomalies cleanly with label -1.",
            "看双半月加 5 个孤立噪点的经典对照：K-means 一刀竖直劈过去，把上下两个弯月全劈乱了，还原率 ARI 只有 0.247；而 DBSCAN 顺着高密度近邻链条一路连通，不仅以 ARI = 1.000 完美还原两条弯月，还把混进来的 5 个实验异常点全部精准打上了 -1 噪声标签。",
            7, total
        ),
        split_slide(
            "DBSCAN Sensitivity: Tuning Neighborhood Radius eps",
            fig_08_dbscan_eps(),
            code_panel(
                "03b · Sweeping DBSCAN eps (Sec 2.3)",
                '''for eps in [0.08, 0.22, 0.80]:
    lbl = DBSCAN(
        eps=eps, min_samples=5
    ).fit_predict(X_all)
    n_c = len(set(lbl) - {-1})
    n_n = int((lbl == -1).sum())
    print(f"eps={eps:.2f} -> c={n_c:2d}, "
          f"noise={n_n}")''',
                '''eps=0.08 -> c=22, noise=99
eps=0.22 -> c= 2, noise= 5
eps=0.80 -> c= 1, noise= 3''',
                badge="SEC 02 · EPS", accent=NAVY, font_size=12.5
            ),
            "EPS TRADEOFF",
            "Too small an eps shatters clusters into noise (22 clusters, 99 noise); too large merges distinct chemical families into one blob.",
            "看第 2.3 节对 DBSCAN 最核心超参数 eps（邻域半径）的敏感性扫描：当 eps 小到 0.08 时，原本一体的弯月碎成了 22 个小碎片、99 个点被当成噪点；当 eps 大到 0.80 时，两条弯月直接融合成了 1 大坨。只有选在密度尺度恰当的 0.22，才能稳稳锁住 2 个簇和 5 个噪点。",
            8, total
        ),
        split_slide(
            "GMM: 5D PCA + BIC Selection & Soft Boundary Probabilities",
            fig_09_gmm_soft(),
            code_panel(
                "03b · 5D PCA + BIC GMM on LKB-P",
                '''from sklearn.mixture import GaussianMixture
Z5 = PCA(5, random_state=42).fit_transform(
    X_lkb)
bics = [GaussianMixture(
    k, n_init=5, random_state=42
).fit(Z5).bic(Z5) for k in range(2, 9)]
gmm = GaussianMixture(
    4, n_init=5, random_state=42).fit(Z5)
probs = gmm.predict_proba(Z5)
unc = int((probs.max(1) < 0.80).sum())
print("Best k:", np.argmin(bics) + 2,
      "| <80%:", unc)''',
                '''Best k: 4 | <80%: 58
BIC(k=4) = 6680.0 (avoids 28D overfit!)''',
                badge="SEC 02 · PART 2", accent=CORAL, font_size=12.5
            ),
            "SOFT ASSIGNMENT",
            "Compress 28D → 5D PCA before full-covariance GMM (avoiding 406 params/cluster on 348 ligands); BIC selects k=4 and flags 58 transition ligands (<80%).",
            "有些过渡区分子天生跨界，但注意维度陷阱：在 28 维空间拟合全协方差 GMM，每簇要估 406 个协方差参数，348 个配体极易过拟合！因此先用 PCA 降到 5 维，再通过 BIC 扫描（k=2..8）在 k=4 取得极小值 6680.0，并用 predict_proba() 揪出 58 个最大置信度低于 80% 的过渡区配体（如 #302）。",
            9, total
        ),
        section_divider_slide(
            3, "PART 03", "Hierarchical Family Trees & Cluster Split",
            "Ward-linkage dendrograms and leakage-free cross-family validation",
            "AgglomerativeClustering · Ward Δ(A,B) · GroupKFold Cluster Split",
            PARTS,
            "第三部分进入“不用提前猜簇数”的凝聚层次家族树，同时展示无监督聚类如何反哺监督学习，筑起一道防止近亲数据泄漏的防线。",
            10, total
        ),
        split_slide(
            "Agglomerative Clustering: Ward-Linkage Ligand Dendrogram",
            fig_11_ward_dendrogram(),
            code_panel(
                "03b · Ward Linkage on 348 LKB-P Ligands",
                '''from sklearn.cluster import (
    AgglomerativeClustering,
)

agg = AgglomerativeClustering(
    n_clusters=4, linkage="ward"
).fit_predict(X_lkb)

print("4 family counts:", np.bincount(agg))''',
                '''4 family counts: [121 115  96  16]''',
                badge="SEC 03 · PART 1", accent=NAVY, font_size=12.5
            ),
            "FAMILY TREE",
            "Ward linkage merges the pair minimizing variance growth Δ(A,B); tall vertical jumps in the dendrogram reveal natural family boundaries.",
            "凝聚层次聚类从 348 个配体各自为战起步，每一步合并“方差增量代价最小”的一对簇，自底向上长出一棵家族谱系树。看树状图纵轴合并高度，在 30.53 到 36.98 之间跨出一大截，横切一刀自然分出 121、115、96 和 16 个配体四大化学家族。",
            11, total
        ),
        split_slide(
            "Cluster Split (GroupKFold): Exposing Extrapolation Error",
            fig_12_cluster_split(),
            code_panel(
                "03b · Random KFold vs. Cluster Split",
                '''clus = KMeans(
    10, n_init=10, random_state=42
).fit_predict(X_sol_s)
m = "neg_root_mean_squared_error"
kf = KFold(5, shuffle=True, random_state=42)
s_r = -cross_val_score(
    rf, X_sol, y_sol, scoring=m, cv=kf)
s_c = -cross_val_score(
    rf, X_sol, y_sol, scoring=m,
    cv=GroupKFold(5), groups=clus)
print(f"Rand={s_r.mean():.3f} "
      f"| Clus={s_c.mean():.3f}")''',
                '''Rand=0.998 | Clus=1.287''',
                badge="SEC 03 · PART 2", accent=CORAL, font_size=12.5
            ),
            "HONEST VALIDATION",
            "Random KFold leaks structural homologs across folds (RMSE 0.998); GroupKFold on KMeans clusters reveals true cross-family RMSE (1.287).",
            "这一页把第二章和第三章打通了：如果只用普通随机 5 折交叉验证，乙苯和丁苯这类结构近亲会分散在训练集和验证集里，随机森林 RMSE 只有 0.998；可一旦先用 K-means 把近亲打包成 10 个簇，再按簇做 GroupKFold 整家族留出测试，RMSE 立刻飙升到 1.287——这才是不欺骗自己的真实外推误差。",
            12, total
        ),
        section_divider_slide(
            4, "PART 04", "Graph Semi-Supervised Learning (LabelSpreading)",
            "Leveraging 950 unlabeled molecules when budget covers only 50",
            "k-NN affinity graph · F^(t+1) = α S F^(t) + (1-α) Y · n_neighbors tuning",
            PARTS,
            "第四部分面对新课题启动时的“小预算窘境”：1,000 个候选分子里实验经费只够测 50 个，剩下的 950 个无标签数据，难道只能扔掉吗？",
            13, total
        ),
        split_slide(
            "LabelSpreading: Manifold Wins vs. 17D Inductive & Leakage Traps",
            fig_14_label_spreading(),
            code_panel(
                "03b · Moons (6) & 17D Inductive Split",
                '''# Moons: 6 labeled / 294 unlabeled
ls_m = LabelSpreading(
    kernel="knn", n_neighbors=7, alpha=0.8
).fit(X_m, y_m_mask)
# AqSolDB: 50 lab + 750 pool | 200 blind test
sc = StandardScaler().fit(X_tr)
ls = LabelSpreading(
    kernel="knn", n_neighbors=15, alpha=0.2
).fit(sc.transform(X_tr), y_pool_m)
acc = accuracy_score(
    y_te, ls.predict(sc.transform(X_te)))''',
                '''Moons : LogReg=0.847 | LabelSpread(k=7)=1.000
17D Clean Test: LogReg=0.810 | LS(k=15)=0.780
LEAKY Graph (30% test leaked) = 0.865 (FAKE!)''',
                badge="SEC 04 · CODE", accent=NAVY, font_size=12.5
            ),
            "GEOMETRY & LEAKAGE",
            "LabelSpreading hits 1.000 on curved Moons with 6 labels, loses to LogReg (0.780 vs 0.810) on linear 17D AqSolDB, and fakes 0.865 if test labels leak.",
            "LabelSpreading 什么时候封神、什么时候翻车？看这两组严格实验：在弯曲双半月流形上，每簇仅给 3 个点（共 6 个标签），逻辑回归只有 0.847，而图扩散顺着 k-NN 桥梁（k=7）直接拿到 1.000！但换到偏线性的 17 维 AqSolDB 严格盲测（50 已标 + 750 无标池 + 200 测试），干净的 LabelSpreading 只有 0.780、输给逻辑回归 0.810；一旦误把 30% 测试标签泄进图里，准确率会虚高到 0.865——这条泄漏红线千万不能踩！",
            14, total
        ),
        summary_slide(
            "Summary: Lecture 03b — Clustering & Semi-Supervised",
            [
                ("01 · K-MEANS", "Fast Centroids", ["k-means++ + n_init=10", "Spherical Voronoi clusters", "Select k via Silhouette Score"], NAVY),
                ("02 · DBSCAN/GMM", "Shapes & Softness", ["DBSCAN handles moons & -1", "Tune eps radius carefully", "5D PCA + BIC(k=4): 58 hybrids"], CORAL),
                ("03 · TREES/SPLIT", "Hierarchy & CV", ["Ward linkage dendrogram", "No preset k needed upfront", "GroupKFold stops analog leaks"], NAVY),
                ("04 · GRAPH SSL", "LabelSpreading", ["Moons 6 pts: 0.847 → 1.000", "17D clean: LR 0.810 vs LS 0.780", "Never leak test into graph"], CORAL),
            ],
            "NEXT LECTURE · 03c",
            "03c_pd_dimer_discovery.ipynb — Reproducing Science (2021) Consensus Clustering for Dinuclear Pd(I) Catalysts",
            "PRACTICE",
            "Complete Exercises 03b-1 (DBSCAN eps & GMM), 03b-2 (LKB-P 4-family blind ARI), and 03b-3 (Cluster Split granularity) before starting 03c.",
            "总结一下 03b：球状分簇选 K-means、弯曲带噪点选 DBSCAN、软概率先降 5D 再用 BIC 跑 GMM、家族谱系和防泄漏检验靠层次树与 Cluster Split，图半监督注意区分流形与泄漏陷阱。做完练习 03b-1 到 03b-3，下一节 03c 走进 Science 2021 顶刊实战！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "03b · Clustering, Family Trees & Semi-Supervised Learning — AI for Materials Science",
        "Slide Overview · 03b Clustering & Semi-Supervised",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
