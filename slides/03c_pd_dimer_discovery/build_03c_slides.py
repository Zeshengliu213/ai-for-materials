#!/usr/bin/env python3
"""Build 03c · Dinuclear Pd(I) Catalyst Discovery HTML Slide Deck."""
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
    (1, "01 · Discovery Crisis"),
    (2, "02 · Consensus Kernel"),
    (3, "03 · Two-Stage Funnel"),
    (4, "04 · Robustness & Lab"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 03C ───────────────────────────────────────────

def fig_04_pd_crisis() -> str:
    b = []
    # Top Card: [Pd(mu-I)(PR3)]2 Structure + Competing Speciation
    b.append(svg_card(12, 8, 696, 232, "Target Motif: Dinuclear [Pd(μ-I)(PR₃)]₂ vs. Speciation Wall",
                      "Competing Pd(0) / monomer / Pd(II) pathways make ΔG_dimerization hard to rank alone", NAVY))

    # Dimer vector schematic on left
    b.append(f'<rect x="30" y="72" width="320" height="150" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    # L1 - Pd1 == Pd2 - L2 with top/bottom mu-I
    b.append(f'<line x1="88" y1="147" x2="144" y2="147" stroke="{INK}" stroke-width="2"/>')
    b.append(f'<line x1="144" y1="147" x2="236" y2="147" stroke="{NAVY}" stroke-width="2.6"/>')
    b.append(f'<line x1="236" y1="147" x2="292" y2="147" stroke="{INK}" stroke-width="2"/>')
    # Bridging iodides
    b.append(f'<line x1="144" y1="147" x2="190" y2="104" stroke="{CORAL}" stroke-width="1.6"/>')
    b.append(f'<line x1="236" y1="147" x2="190" y2="104" stroke="{CORAL}" stroke-width="1.6"/>')
    b.append(f'<line x1="144" y1="147" x2="190" y2="190" stroke="{CORAL}" stroke-width="1.6"/>')
    b.append(f'<line x1="236" y1="147" x2="190" y2="190" stroke="{CORAL}" stroke-width="1.6"/>')
    # Atoms
    for cx, cy, lbl, col in [
        (72, 147, "PR₃", NAVY), (144, 147, "Pd", NAVY), (236, 147, "Pd", NAVY),
        (308, 147, "PR₃", NAVY), (190, 104, "μ-I", CORAL), (190, 190, "μ-I", CORAL),
    ]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="{WHITE}" stroke="{col}" stroke-width="1.6"/>')
        b.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')
    b.append(f'<text x="190" y="138" text-anchor="middle" font-size="10" fill="{NAVY}">Pd–Pd</text>')

    # Right explanation box inside top card
    b.append(f'<rect x="370" y="72" width="318" height="150" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="529" y="96" text-anchor="middle" font-size="12.5" fill="{NAVY}">Why Pure DFT Screening Struggles</text>')
    b.append(f'<text x="388" y="124" font-size="11.5" fill="{INK}">· Hundreds of ligands × multiple isomers</text>')
    b.append(f'<text x="388" y="148" font-size="11.5" fill="{INK}">· Off-cycle Pd(0) / Pd(II) overlaps ΔG</text>')
    b.append(f'<text x="388" y="172" font-size="11.5" fill="{INK}">· Full dimer DFT too costly for 348 ligands</text>')
    b.append(f'<text x="388" y="198" font-size="11.5" fill="{CORAL}">→ Need data-driven 2-stage triage!</text>')

    # Bottom Card: 4 Positives + 0 Negatives + RDKit phosphines
    b.append(svg_card(12, 256, 696, 200, "Extreme Label Scarcity: 4 Positives, 344 Unlabeled, 0 Negatives", None, CORAL))
    # Bar showing 4 vs 344
    b.append(f'<rect x="32" y="314" width="24" height="32" rx="4" fill="{CORAL}"/>')
    b.append(f'<rect x="58" y="314" width="380" height="32" rx="4" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="44" y="362" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">4</text>')
    b.append(f'<text x="248" y="335" text-anchor="middle" font-size="11.5" fill="{NAVY}">344 Unlabeled Ligands (0 confirmed negatives!)</text>')
    b.append(f'<text x="248" y="362" text-anchor="middle" font-size="11" fill="{MUTED}">Positives: #16, #41, #54, #113 (all Type = "R")</text>')
    b.append(f'<rect x="32" y="380" width="406" height="58" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="235" y="404" text-anchor="middle" font-size="12" fill="{CORAL}">Supervised Binary Classification Impossible!</text>')
    b.append(f'<text x="235" y="424" text-anchor="middle" font-size="11" fill="{INK}">No negative class → RandomForest / LogReg cannot train</text>')

    # RDKit phosphine icons on right
    b.append(f'<rect x="454" y="308" width="112" height="130" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(rdkit_svg_group("CC(C)(C)P(C(C)(C)C)C(C)(C)C", 460, 314, 100, 90, bond_len=14, stroke_color=CORAL))
    b.append(f'<text x="510" y="426" text-anchor="middle" font-size="10.5" fill="{CORAL}">PtBu3 (bulky R)</text>')

    b.append(f'<rect x="578" y="308" width="112" height="130" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(rdkit_svg_group("c1ccc(P(c2ccccc2)c2ccccc2)cc1", 584, 314, 100, 90, bond_len=12, stroke_color=NAVY))
    b.append(f'<text x="634" y="426" text-anchor="middle" font-size="10.5" fill="{NAVY}">PPh3 (aryl Ar)</text>')
    return svg_wrap("\n".join(b))


def fig_05_lkb_2d_vs_28d() -> str:
    b = []
    # Left Card: 2D PCA of LKB-P with verified positive coordinates
    b.append(svg_card(12, 8, 340, 448, "2D PCA Map of LKB-P (N = 348)", "Captures 65.1% variance — positives look spread", NAVY))
    ox, oy, pw, ph = 56, 392, 274, 286
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')

    def px(v): return ox + ((v + 7.5) / 15.0) * pw
    def py(v): return oy - ((v + 6.5) / 13.0) * ph

    # Zero axes
    b.append(f'<line x1="{ox}" y1="{py(0):.1f}" x2="{ox+pw}" y2="{py(0):.1f}" stroke="{BORDER}" stroke-width="0.9" stroke-dasharray="3 3"/>')
    b.append(f'<line x1="{px(0):.1f}" y1="{oy-ph}" x2="{px(0):.1f}" y2="{oy}" stroke="{BORDER}" stroke-width="0.9" stroke-dasharray="3 3"/>')

    rng = np.random.default_rng(11)
    # Background LKB-P cloud
    c1x = rng.normal(2.2, 2.2, 60).clip(-6.5, 6.8)
    c1y = rng.normal(0.0, 2.1, 60).clip(-5.5, 5.5)
    c2x = rng.normal(-2.5, 1.8, 50).clip(-6.5, 4.0)
    c2y = rng.normal(-0.5, 2.0, 50).clip(-5.5, 5.5)
    for xv, yv in zip(c1x, c1y):
        b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="2.6" fill="{NAVY_MID}" fill-opacity="0.45"/>')
    for xv, yv in zip(c2x, c2y):
        b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="2.6" fill="{BORDER}" fill-opacity="0.75"/>')

    # Verified positives & PCy3
    pts = [
        (5.55, 2.69, "#16", CORAL),
        (5.14, 2.74, "#41", CORAL),
        (4.33, -0.06, "#54", CORAL),
        (2.94, 0.68, "#113", CORAL),
        (3.60, -1.72, "#21 PCy3", NAVY),
    ]
    for xv, yv, lbl, col in pts:
        cx, cy = px(xv), py(yv)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" fill="{col}" stroke="{WHITE}" stroke-width="1.5"/>')
        dy = -10 if lbl != "#41" else 15
        b.append(f'<text x="{cx-6:.1f}" y="{cy+dy:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+36}" text-anchor="middle" font-size="11.5" fill="{INK}">PC1 (40.7% variance)</text>')
    b.append(f'<text x="32" y="{oy-ph/2}" text-anchor="middle" font-size="11.5" fill="{INK}" transform="rotate(-90 32 {oy-ph/2})">PC2 (24.4% variance)</text>')

    # Right Card: Why Full 28D Clustering Beats 2D Eyeballing
    b.append(svg_card(368, 8, 340, 448, "Why Cluster in Full 28D Space?", "34.9% of DFT physics hides in PC3–PC28", CORAL))
    # Variance stacked bar
    b.append(f'<text x="392" y="96" font-size="12" fill="{INK}">Variance Captured vs. Lost in 2D PCA:</text>')
    b.append(f'<rect x="392" y="110" width="190" height="32" rx="4" fill="{NAVY}" fill-opacity="0.82"/>')
    b.append(f'<rect x="584" y="110" width="102" height="32" rx="4" fill="{CORAL}" fill-opacity="0.82"/>')
    b.append(f'<text x="487" y="131" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{WHITE}">PC1–2: 65.1%</text>')
    b.append(f'<text x="635" y="131" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{WHITE}">34.9% lost</text>')

    reasons = [
        ("Guilt by Association", "Cluster in 28D scaled DFT space,", "not compressed 2D PCA plots.", NAVY),
        ("Electronic &amp; Steric Subtlety", "Higher PCs encode bite angles,", "orbital gaps &amp; He8 sterics.", CORAL),
        ("LKB-P Type Breakdown", "R: 154 | OR/OAr: 66 | Ar: 62", "NR2/NAr2: 36 | Hal: 18 | Other: 12", NAVY),
    ]
    for i, (hd, d1, d2, col) in enumerate(reasons):
        y = 172 + i * 88
        b.append(f'<rect x="388" y="{y}" width="300" height="72" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="404" y="{y+22}" font-size="12.5" fill="{col}">{hd}</text>')
        b.append(f'<text x="404" y="{y+43}" font-size="11" fill="{INK}">{d1}</text>')
        b.append(f'<text x="404" y="{y+60}" font-size="11" fill="{INK}">{d2}</text>')
    return svg_wrap("\n".join(b))


def fig_07_consensus_kernel() -> str:
    b = []
    # Top Card: 3 Mini-Runs Showing Voronoi Jitter
    b.append(svg_card(12, 8, 696, 248, "Ensemble Voting: Turning Fragile Single Runs into Consensus S(i)",
                      "Single k=8 runs fluctuate (90/79/106, Jaccard 0.80–0.84); consensus averages them", NAVY))
    runs = [
        ("Run r = 1",  175, True,  NAVY),
        ("Run r = 2",  150, False, CORAL),
        ("Run r = N",  168, True,  NAVY),
    ]
    for i, (rlbl, bx, y_in, col) in enumerate(runs):
        x = 30 + i * 230
        b.append(f'<rect x="{x}" y="76" width="196" height="162" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="{x+98}" y="98" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{rlbl}</text>')
        # Jittering Voronoi boundary
        bx_loc = x + (bx - 60)
        b.append(f'<line x1="{bx_loc}" y1="108" x2="{bx_loc-14}" y2="224" stroke="{col}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        # Positive #16 (coral star/dot) + Core #A + Border #Y + Far #Z
        b.append(f'<circle cx="{x+44}" cy="150" r="6" fill="{CORAL}"/>')
        b.append(f'<text x="{x+44}" y="138" text-anchor="middle" font-size="10" fill="{CORAL}">#16</text>')
        b.append(f'<circle cx="{x+64}" cy="186" r="5" fill="{NAVY}"/>')
        b.append(f'<text x="{x+64}" y="204" text-anchor="middle" font-size="10" fill="{NAVY}">Core</text>')
        yc = NAVY if y_in else MUTED
        b.append(f'<circle cx="{x+106}" cy="156" r="5" fill="{yc}"/>')
        b.append(f'<text x="{x+106}" y="144" text-anchor="middle" font-size="10" fill="{yc}">Border</text>')
        b.append(f'<circle cx="{x+164}" cy="182" r="5" fill="{BORDER}" stroke="{MUTED}" stroke-width="1"/>')
        b.append(f'<text x="{x+164}" y="204" text-anchor="middle" font-size="10" fill="{MUTED}">Far</text>')
        if i < 2:
            b.append(f'<line x1="{x+198}" y1="158" x2="{x+226}" y2="158" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    # Bottom Card: Formula + Consensus Bars
    b.append(svg_card(12, 272, 696, 184, "Consensus Score: S(i) = (1/N) Σ I( c^(r)(i) ∈ {c^(r)(p) : p ∈ P} )", None, CORAL))
    bars = [
        ("Core Neighbor (e.g. #310)",  1.00, NAVY),
        ("Borderline Ligand",          0.45, NAVY_MID),
        ("PCy3 #21 (k=8, 200 runs)",   0.235, CORAL),
    ]
    for i, (lbl, val, col) in enumerate(bars):
        y = 334 + i * 38
        bw = max(16.0, val * 320)
        b.append(f'<text x="234" y="{y+16}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="248" y="{y+2}" width="{bw:.1f}" height="20" rx="4" fill="{col}" fill-opacity="0.84"/>')
        b.append(f'<text x="{258+bw:.1f}" y="{y+16}" font-size="12" font-family="Consolas, monospace" fill="{col}">S(i) = {val:.3f}</text>')
    return svg_wrap("\n".join(b))


def fig_08_round1_screening() -> str:
    b = []
    # Top Card: Ranked Consensus Decay Curve across 348 Ligands
    b.append(svg_card(12, 8, 696, 262, "Round 1 Coarse Screening: 348 Ligands Sorted by S_r1 (28D)",
                      "k=8, n_runs=200, S &gt; 0.75 keeps 78 candidates and prunes 78% of library", NAVY))

    ox, oy, pw, ph = 86, 236, 574, 152
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for yv in [0.0, 0.5, 0.75, 1.0]:
        yt = oy - yv * ph
        b.append(f'<text x="{ox-8}" y="{yt+4:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{yv:.2f}</text>')

    # Shaded kept zone (first 78 / 348 = 22.4% width)
    x_keep = ox + (78.0 / 348.0) * pw
    b.append(f'<rect x="{ox}" y="{oy-ph}" width="{x_keep-ox:.1f}" height="{ph}" fill="{NAVY_TINT}" fill-opacity="0.48"/>')
    b.append(f'<line x1="{x_keep:.1f}" y1="{oy-ph}" x2="{x_keep:.1f}" y2="{oy}" stroke="{NAVY}" stroke-width="1.2" stroke-dasharray="4 3"/>')

    # Threshold S=0.75 horizontal line
    y75 = oy - 0.75 * ph
    b.append(f'<line x1="{ox}" y1="{y75:.1f}" x2="{ox+pw}" y2="{y75:.1f}" stroke="{CORAL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{ox+pw-6}" y="{y75-6:.1f}" text-anchor="end" font-size="10.5" fill="{CORAL}">Cutoff S &gt; 0.75</text>')

    # Verified quantile-matched decay curve (348 ligands, k=8, n_runs=200, n_init=10)
    ranks = np.array([1, 35, 54, 73, 78, 86, 95, 107, 140, 200, 260, 348], dtype=float)
    vals = np.array([1.0, 1.0, 0.99, 0.91, 0.81, 0.53, 0.325, 0.235, 0.03, 0.0, 0.0, 0.0])
    rxs = [ox + (r / 348.0) * pw for r in ranks]
    rys = [oy - v * ph for v in vals]
    b.append(f'<path d="{pts_to_path(rxs, rys)}" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')
    b.append(f'<text x="{(ox+x_keep)/2:.1f}" y="{oy-ph+20}" text-anchor="middle" font-size="11.5" fill="{NAVY}">78 kept (22.4%)</text>')
    b.append(f'<text x="{ox+pw*0.64:.1f}" y="{oy-28}" text-anchor="middle" font-size="11.5" fill="{MUTED}">270 pruned (78% DFT saved!)</text>')
    b.append(f'<circle cx="{ox+(107/348)*pw:.1f}" cy="{oy-0.235*ph:.1f}" r="4.5" fill="{CORAL}"/>')
    b.append(f'<text x="{ox+(115/348)*pw:.1f}" y="{oy-0.235*ph-10:.1f}" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">PCy3 (#21): 0.235 (pruned)</text>')

    # Bottom Card: Cheap 28D DFT + RDKit examples
    b.append(svg_card(12, 286, 696, 170, "Round 1 Advantage: Cheap 28D Monomer DFT Prunes Unlikely Ligands", None, CORAL))
    b.append(rdkit_svg_group("CP(C)C", 32, 340, 110, 92, bond_len=17, stroke_color=NAVY))
    b.append(f'<text x="87" y="442" text-anchor="middle" font-size="10.5" fill="{NAVY}">PMe3</text>')
    b.append(rdkit_svg_group("C1CCC(P(C2CCCCC2)C2CCCCC2)CC1", 154, 336, 134, 96, bond_len=13, stroke_color=CORAL))
    b.append(f'<text x="221" y="442" text-anchor="middle" font-size="10.5" fill="{CORAL}">PCy3 (#21)</text>')
    b.append(f'<rect x="306" y="344" width="382" height="94" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="322" y="370" font-size="12" fill="{NAVY}">Why 28D General DFT First?</text>')
    b.append(f'<text x="322" y="394" font-size="11" fill="{INK}">· HOMO/LUMO, PA, He8_steric, BE(Pd) precomputed</text>')
    b.append(f'<text x="322" y="416" font-size="11" fill="{INK}">· k=8, S &gt; 0.75 (200 or 1,000 runs): 78 / 348 kept</text>')
    return svg_wrap("\n".join(b))


def fig_10_two_stage_funnel() -> str:
    b = []
    # Top Card: 4-Stage Discovery Funnel
    b.append(svg_card(12, 8, 696, 210, "Science (2021) Two-Stage Funnel: Cheap Triage → Dimer Physics",
                      "Focusing expensive dimer DFT calculations only where Round 1 sees promise", NAVY))
    stages = [
        ("348 Ligands", "LKB-P (28D)", NAVY),
        ("66 Subset", "Dimer_LKB_P", NAVY_MID),
        ("21 Finalists", "Clean 52D (k=6)", CORAL),
        ("8 / 10 Active", "4 New Pd(I) Motifs", CORAL),
    ]
    for i, (t1, t2, col) in enumerate(stages):
        x = 28 + i * 170
        b.append(f'<rect x="{x}" y="86" width="146" height="98" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+73}" y="124" text-anchor="middle" font-size="14" fill="{col}">{t1}</text>')
        b.append(f'<text x="{x+73}" y="152" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{t2}</text>')
        if i < 3:
            b.append(f'<line x1="{x+148}" y1="135" x2="{x+167}" y2="135" stroke="{col}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    # Bottom Card: Feature Leakage Fix + Mechanistic Attribution
    b.append(svg_card(12, 234, 696, 222, "Round 2 Clean 52D Pipeline &amp; Mechanistic NBO_P Attribution", None, CORAL))
    b.append(f'<rect x="32" y="294" width="316" height="142" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="190" y="318" text-anchor="middle" font-size="12" fill="{CORAL}">56 Leaky → 52 Clean DFT (Cell 17)</text>')
    b.append(f'<text x="48" y="344" font-size="11" fill="{INK}">· Drop PC1–PC4 &amp; PC1&#39;–PC4&#39; (no leak!)</text>')
    b.append(f'<text x="48" y="366" font-size="11" fill="{INK}">· 10 Monomer + 42 Dimer = 52 DFT cols</text>')
    b.append(f'<text x="48" y="388" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">· MinMax (k=6): 21 finalists</text>')
    b.append(f'<text x="48" y="412" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">· Std    (k=6): 24 (21/21 core)</text>')

    b.append(f'<rect x="368" y="294" width="320" height="142" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="528" y="318" text-anchor="middle" font-size="12" fill="{NAVY}">Top Discriminating Features (Cell 23)</text>')
    b.append(f'<text x="384" y="344" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">B_NBO_P: 1.585 | C_NBO_P: 1.574</text>')
    b.append(f'<text x="384" y="366" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">D_NBO_P: 1.561 | F_NBO_P: 1.508</text>')
    b.append(f'<text x="384" y="388" font-size="11" font-family="Consolas, monospace" fill="{INK}">G_NBO_P: 1.351 | B_NBO_Pd: 1.217</text>')
    b.append(f'<text x="384" y="412" font-size="10.5" fill="{MUTED}">Electronic P charge governs dimerization!</text>')
    return svg_wrap("\n".join(b))


def fig_12_robustness_audits() -> str:
    b = []
    # Top Card: Threshold Sensitivity (Ex 03c-1)
    b.append(svg_card(12, 8, 696, 222, "Threshold Sensitivity Audit (Ex 03c-1, k=8): Smooth Plateau",
                      "Candidate count varies smoothly (86 → 54), safely above PCy3 (0.235 / 0.247)", NAVY))
    ths = [(0.50, 86), (0.75, 78), (0.90, 73), (0.99, 54)]
    ox, oy, pw, ph = 96, 198, 564, 114
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    xs = [ox + 60 + i * 148 for i in range(4)]
    ys = [oy - (cnt / 100.0) * ph for _, cnt in ths]
    b.append(f'<path d="{pts_to_path(xs, ys)}" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')
    for (th, cnt), x, y in zip(ths, xs, ys):
        b.append(f'<circle cx="{x}" cy="{y:.1f}" r="5" fill="{WHITE}" stroke="{CORAL if th==0.75 else NAVY}" stroke-width="2.2"/>')
        b.append(f'<text x="{x}" y="{y-10:.1f}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">{cnt}</text>')
        b.append(f'<text x="{x}" y="{oy+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">S&gt;{th:.2f}</text>')

    # Bottom Left Card: k Robustness (Ex 03c-2)
    b.append(svg_card(12, 246, 340, 210, "Cluster-Count k Audit (Ex 03c-2)", "52D MinMax: k=4,6,8 all preserve 21 / 21 core", CORAL))
    kbars = [("k=4", 34, "34 (21/21)", NAVY_MID), ("k=6", 21, "21 (21/21)", NAVY), ("k=8", 21, "21 (21/21)", NAVY), ("k=10", 12, "12 (11/21)", CORAL)]
    for i, (kl, cnt, lbl, col) in enumerate(kbars):
        y = 314 + i * 32
        bw = (cnt / 40.0) * 140
        b.append(f'<text x="72" y="{y+15}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{kl}</text>')
        b.append(f'<rect x="84" y="{y+2}" width="{bw:.1f}" height="18" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{92+bw:.1f}" y="{y+15}" font-size="11" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')

    # Bottom Right Card: Scaler Boundary Audit (Ex 03c-3)
    b.append(svg_card(368, 246, 340, 210, "Scaler Boundary Audit (Ex 03c-3)", "MinMaxScaler vs. StandardScaler at k=6", NAVY))
    b.append(f'<rect x="392" y="318" width="292" height="54" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="340" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">MinMaxScaler  → 21 finalists</text>')
    b.append(f'<text x="538" y="360" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">StandardScaler → 24 finalists</text>')
    b.append(f'<rect x="392" y="384" width="292" height="56" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="538" y="408" text-anchor="middle" font-size="11.5" fill="{NAVY}">21 / 21 core overlap identical!</text>')
    b.append(f'<text x="538" y="428" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Std extras: [40, 111, 112]</text>')
    return svg_wrap("\n".join(b))


def fig_13_four_lessons() -> str:
    b = []
    cards = [
        (12,  8,   "1. Domain Compute Funnel", "Cheap 28D → Expensive Dimer DFT",
         ["Screen 348 ligands cheaply first", "Compute heavy Pd–Pd DFT on 66", "Saves >80% quantum compute"], NAVY),
        (368, 8,   "2. Ensemble Stability", "1,000 Restarts > 1 Random Seed",
         ["Single K-means fluctuates wildly", "Averaging yields smooth S(i) ∈ [0,1]", "Audited across k, threshold &amp; scaler"], CORAL),
        (12,  240, "3. 4 Positives Suffice", "Discovery Without Negative Labels",
         ["Supervised ML fails with 0 negatives", "Co-clustering exploits neighborhood", "Guilt-by-association finds analogs"], CORAL),
        (368, 240, "4. Chemist-in-the-Loop", "21 Finalists → 8 Active Dimers",
         ["8 dimers (D3..D23) confirmed", "Spanning 4 novel structural motifs", "80% hit rate in Science (2021)"], NAVY),
    ]
    for x, y, hd, sub, bullets, col in cards:
        b.append(svg_card(x, y, 340, 216, hd, sub, col))
        for j, ln in enumerate(bullets):
            b.append(f'<text x="{x+24}" y="{y+92+j*38}" font-size="12.5" fill="{INK}">· {ln}</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 03C",
            "Dinuclear Pd(I) Catalyst Discovery",
            "Reproducing Hueffel et al. (Science 2021) via 1,000-Run Consensus K-means",
            "Companion Notebook: 03c_pd_dimer_discovery.ipynb",
            "欢迎来到第三讲的压轴实战 03c：复现 2021 年 Science 顶刊《用共识聚类发现新型双核钯(I)催化剂》。在仅有 4 个已知正例、连一个明确负例都没有的极限低数据困境下，看科学家如何用两阶段共识聚类漏斗，一举命中 8 个全新催化剂。",
            total
        ),
        roadmap_slide(
            "Lecture 03c Roadmap: Extreme Low-Data Catalyst Discovery",
            [
                ("PART 01", "Discovery Crisis", ["Pd(I) dimer speciation", "4 positives, 0 negatives", "sep=';' European CSV trap", "2D PCA (65%) vs 28D"], NAVY),
                ("PART 02", "Consensus Kernel", ["Single-seed fragility (k=8)", "N=200–1,000 restarts", "Co-cluster score S(i)", "348 → 78 (78% pruned)"], CORAL),
                ("PART 03", "Two-Stage Funnel", ["66 Dimer_LKB_P subset", "56 leaky vs 52 clean DFT", "MinMax(21) vs Std(24)", "NBO_P physics & 8 dimers"], NAVY),
                ("PART 04", "Robustness & Lab", ["Ex 03c-1 threshold sweep", "Ex 03c-2 k=4..10 stability", "Ex 03c-3 scaler boundaries", "4 novel motifs (80% hit)"], CORAL),
            ],
            "GOAL",
            "Bridge cheap general DFT descriptors, ensemble consensus clustering, and domain-specific dimer physics to guide wet-lab synthesis.",
            "03c 节按科研实战四步展开：第一部分看清“4 正例、0 负例”与二维降维丢信息的双重困境；第二部分构造 200 到 1,000 次共识聚类概率内核（k=8 筛出 78/348）；第三部分对比 56 维泄漏与 52 维纯净二聚体 DFT 漏斗，找出 21 个终选并归因 NBO_P；第四部分完成练习 03c-1/2/3 三重稳健性体检，复盘 4 种全新结构基元与 8 个双核钯催化剂。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "The 4-Positive Catalyst Discovery Crisis",
            "When DFT thermodynamics and supervised classifiers both hit a wall",
            "[Pd(μ-I)(PR3)]2 · LKB-P (N=348) · Positives [16, 41, 54, 113] · Zero negatives",
            PARTS,
            "第一部分直面问题现场：为什么纯靠量子化学热力学计算和传统监督机器学习，在这道催化剂发现题上双双失灵？",
            3, total
        ),
        split_slide(
            "Why Standard DFT & Supervised ML Fail on Pd(I) Dimers",
            fig_04_pd_crisis(),
            code_panel(
                "03c · Loading LKB-P & 4 Positives",
                '''lkb = pd.read_csv(
    "data/LKB_P.csv", sep=";", index_col=0)
POS = [16, 41, 54, 113]  # known Pd(I)

drop_c = ["Type", "PC1", "PC2", "PC3", "PC4"]
dft = [c for c in lkb.columns
       if c not in drop_c]
X_r1 = StandardScaler().fit_transform(
    lkb[dft])
print("Ligands:", len(lkb), "DFT:", len(dft))
print("Pos:", lkb.loc[POS, "Type"].to_dict())''',
                '''Ligands: 348 | DFT: 28
Pos: {16: 'R', 41: 'R', 54: 'R', 113: 'R'}''',
                badge="SEC 01 · CODE", accent=NAVY, font_size=12.5
            ),
            "NO NEGATIVES",
            "With only 4 known positives ([16, 41, 54, 113]) and 0 confirmed negatives, supervised classifiers cannot train; always pass sep=';' for European CSVs.",
            "读取 LKB_P.csv 时注意第一个实战坑：欧洲团队整理的 CSV 常以分号分隔，必须写 sep=';'。文献里真正被证实能生成双核钯(I)二聚体的只有 16、41、54、113 这 4 个烷基膦正例，剩下 344 个全是没有做过实验的未知配体——连一个负例都没有，监督学习根本无从下手。",
            4, total
        ),
        split_slide(
            "Guilt-by-Association: Why 2D PCA Is Not Enough",
            fig_05_lkb_2d_vs_28d(),
            code_panel(
                "03c · LKB-P Space & 28D Variance",
                '''from sklearn.decomposition import PCA

counts = lkb["Type"].value_counts().head(4)
print("R/OR/Ar/NR2:", counts.values)

pca2 = PCA(n_components=2).fit(X_r1)
evr_2 = pca2.explained_variance_ratio_.sum()
print("2D PCA EVR sum:", round(evr_2, 3))''',
                '''R/OR/Ar/NR2: [154  66  62  36]
2D PCA EVR sum: 0.651 (34.9% in PC3-PC28!)''',
                badge="CONCEPT · 28D", accent=CORAL, font_size=12.5
            ),
            "HIGH-D PHYSICS",
            "Four known positives look scattered in 2D PCA (65.1% variance) because 34.9% of steric/electronic signal lives in PC3–PC28—cluster in full 28D.",
            "把 4 个正例投到二维 PCA 图上，你会发现 54 号和 113 号跟 16、41 号离得似乎有点远！千万别被二维投影骗了：二维 PCA 只保留了 65.1% 的方差，还有近百分之三十五的立体位阻和电子信息藏在更高维。因此聚类必须在完整的 28 维标准化空间里进行。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Consensus K-means Mathematical Kernel",
            "Turning stochastic single-run K-means into a smooth co-clustering probability",
            "N = 200–1,000 random restarts · S(i) ∈ [0, 1] · Ensemble stability",
            PARTS,
            "第二部分揭晓这篇 Science 的数学内核：如何把最怕初始随机种子的单次 K-means，改造成对种子完全免疫的平滑共现概率打分器。",
            6, total
        ),
        split_slide(
            "From Fragile Single Runs to Consensus Score S(i)",
            fig_07_consensus_kernel(),
            code_panel(
                "03c · consensus_score() Implementation",
                '''def consensus_score(X, ids, refs, k, n=200):
    pos = [list(ids).index(r) for r in refs]
    hits = np.zeros(len(ids), dtype=float)
    for seed in range(n):
        lbl = KMeans(
            n_clusters=k, n_init=10,
            random_state=seed).fit_predict(X)
        ref_c = np.unique(lbl[pos])
        hits += np.isin(lbl, ref_c)
    s = pd.Series(hits / n, index=ids)
    return s.sort_values(ascending=False)''',
                '''Returns continuous S(i) in [0.0, 1.0]:
  1.00 = always co-clusters with positives''',
                badge="SEC 02 · KERNEL", accent=NAVY, font_size=12.5
            ),
            "ENSEMBLE VOTING",
            "Single k=8 (n_init=1) runs fluctuate (90/79/106, Jaccard 0.80–0.84); repeating 200–1,000 runs averages jitter into S(i) ∈ [0, 1].",
            "反例实验表明，单次 k=8（n_init=1）在不同随机种子下会抖动出 90、79、106 个共聚配体，Jaccard 重合度只有 0.837 和 0.798。于是科学家把 K-means 用不同随机种子重复跑 200 到 1,000 次，统计每个未知配体与正例同簇的平均概率，把脆弱的 0/1 硬标签平滑成稳健得分 S(i)。",
            7, total
        ),
        split_slide(
            "Round 1 Coarse Screening: 348 Ligands in 28D Space",
            fig_08_round1_screening(),
            code_panel(
                "03c · Round 1 Screening (28D, k=8)",
                '''s_r1 = consensus_score(
    X_r1, lkb.index, POS, k=8, n=200)
c_r1 = s_r1[s_r1 > 0.75]

cut = 1 - len(c_r1) / len(lkb)
print(f"Kept: {len(c_r1)}/{len(lkb)} "
      f"({cut:.0%} cut)")
print("PCy3 (#21):", round(s_r1.loc[21], 3))''',
                '''Kept: 78/348 (78% cut)
PCy3 (#21): 0.235''',
                badge="SEC 02 · CODE", accent=NAVY, font_size=12.5
            ),
            "COARSE TRIAGE",
            "Cheap 28D general DFT features (k=8, n_runs=200, S > 0.75) prune 78% of 348 ligands (78 kept), cleanly rejecting PCy3 (#21, S = 0.235).",
            "第一轮只用廉价的 28 维通用 DFT 描述符跑 k=8 共识聚类（200 次重启、n_init=10），设阈值 S 大于 0.75，一下子把 348 个配体砍到只剩 78 个，直接省掉了百分之七十八的昂贵算力！像著名的三环己基膦 PCy3（编号 21）得分只有 0.235，被干脆淘汰出局。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "The Two-Stage Discovery Funnel",
            "Adding dimer-specific DFT physics to isolate 21 finalists and 8 new Pd(I) dimers",
            "348 ligands → 66 Dimer DFT subset → 21 finalists → 8 active dimers (4 novel motifs)",
            PARTS,
            "第三部分交棒给第二轮精筛：为什么必须剔除 PC1'..PC4' 防泄漏，并补算专门的二聚体 DFT 描述符？",
            9, total
        ),
        split_slide(
            "Round 2 Fine Screening: Dimer-Specific DFT Physics",
            fig_10_two_stage_funnel(),
            code_panel(
                "03c · Clean 52D Round 2 (No Leakage)",
                '''dim = pd.read_csv("data/Dimer_LKB_P.csv",
                  sep=";", index_col=0)
drop_c = ["Type", "PC1", "PC2", "PC3", "PC4",
          "PC1'", "PC2'", "PC3'", "PC4'"]
dc = [c for c in dim.columns
      if c not in drop_c]  # 52 clean DFT!
X_mm = MinMaxScaler().fit_transform(dim[dc])
X_s = StandardScaler().fit_transform(dim[dc])
sm = consensus_score(X_mm, dim.index, POS, 6)
ss = consensus_score(X_s, dim.index, POS, 6)
cm = sm.drop(POS)[sm.drop(POS) > 0.5]
cs = ss.drop(POS)[ss.drop(POS) > 0.5]
print(f"52D | MM={len(cm)} | SS={len(cs)}")''',
                '''52D | MM=21 | SS=24 (21/21 core overlap!)
Top: [61, 42, 44, 43, 46, 45, 55, 123]''',
                badge="SEC 03 · CODE", accent=CORAL, font_size=12.5
            ),
            "CLEAN 52D PHYSICS",
            "Dropping PC1..4 and PC1'..4' removes 56-col leakage to leave 52 true DFT descriptors; k=6 yields 21 MinMax finalists (21/21 inside StandardScaler's 24) driven by NBO_P.",
            "第二轮一个极其隐蔽的数据泄漏大坑（Cell 17）：如果只删 PC1..PC4 会留下 56 列（混入二聚体表格自带的 PC1'..PC4' 主成分坐标泄漏！），必须连同 PC1'..PC4' 一起剔除，才得到纯净的 52 维 DFT 矩阵（10 个单核 + 42 个二聚体特征）。在 k=6 下，MinMaxScaler 精准锁定 21 个终选，与 StandardScaler 的 24 个候选实现 21/21 核心重合，物理归因指向 P 原子电荷 NBO_P（B_NBO_P 效应量 1.585）。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "Robustness Audits & Lab Validation",
            "Testing threshold, k & scaler sensitivity before committing expensive wet-lab synthesis",
            "Ex 03c-1 Threshold sweep · Ex 03c-2 k-stability · Ex 03c-3 Scaler audit · 4 new motifs",
            PARTS,
            "第四部分教你进实验室做合成前最重要的一道程序：三重参数敏感性与稳健性自检，确保结论不是调参碰出来的运气。",
            11, total
        ),
        split_slide(
            "Auditing Stability: Thresholds, Cluster Count k & Scalers",
            fig_12_robustness_audits(),
            code_panel(
                "03c · Audits (Ex 03c-1, 03c-2 & 03c-3)",
                '''# Ex 03c-1 (k=8, 1000 runs): threshold sweep
for t in [0.50, 0.75, 0.90, 0.99]:
    print(t, "->", int((s1 > t).sum()))
# Ex 03c-2 (52D MinMax): k = 4, 6, 8, 10
for k in [4, 6, 8, 10]:
    sk = consensus_score(X_mm, ids, POS, k)
    ck = set(sk[sk > 0.5].index) - set(POS)
    print(k, len(ck), "ov=", len(ck & c6))
# Ex 03c-3: Std(24) vs MinMax(21) extras
print("Std extras:", sorted(c_ss - c_mm))''',
                '''03c-1: 0.50->86, 0.75->78, 0.90->73, 0.99->54
03c-2: k=4/6/8/10 -> 34/21/21/12 (ov 21..11)
03c-3: Std extras = [40, 111, 112]''',
                badge="EX 03C-1/2/3", accent=NAVY, font_size=12.5
            ),
            "ROBUST DISCOVERY",
            "Round 1 stays stable across 0.50..0.99 (86→54); Round 2 k=4,6,8 preserve 21/21 core; StandardScaler adds only 3 boundary ligands [40, 111, 112].",
            "看随堂练习 03c-1、03c-2、03c-3 的三重自检结果：第一轮门槛从 0.50 拉到 0.99（1,000 次重启），候选数平稳落在 86 到 54，远高于反例 PCy3（0.235/0.247）；第二轮把簇数从 k=4 扫到 k=8，核心 21 个终选居然 21/21 百分之百重合（k=10 缩至 12 个仍保留 11 个）；第三题对比缩放器边界，StandardScaler 多出的 3 个配体恰好是 [40, 111, 112]。",
            12, total
        ),
        split_slide(
            "Four Research Lessons from Science (2021)",
            fig_13_four_lessons(),
            code_panel(
                "03c · End-to-End Discovery Checklist",
                '''# 1. Scale 28D general DFT -> R1 (78 kept)
# 2. Clean 52D dimer DFT (no PC1..PC4')
# 3. R2 consensus + Ex 03c-1/2/3 audits
# 4. Lab SC-XRD & 31P NMR -> 4 novel motifs

paper_stats = {
    "library": 348, "r1_dimer_dft": 66,
    "r2_finalists": 21, "synthesized": 10,
    "active_Pd_dimers": 8, "new_motifs": 4,
}''',
                '''8 dimers (D3,D4,D6,D8,D9,D10,D11,D23)
Hueffel et al., Science 374, 1134 (2021)''',
                badge="WORKFLOW", accent=CORAL, font_size=12.5
            ),
            "80% HIT RATE",
            "Combining a cheap-to-expensive DFT funnel, ensemble consensus, and chemist synthesis selection yielded 8 Pd(I) dimers (D3..D23) across 4 novel structural motifs.",
            "把整篇 Science 浓缩成四条科研方法论：第一，先用廉价描述符粗筛再算昂贵二聚体特征；第二，用 200 到 1,000 次共识投票消除单次聚类随机性；第三，只有 4 个正例、零负例时靠无监督近邻同样能破局；第四，AI 缩出 21 个终选后交由化学家合成，通过单晶衍射和 31P 核磁确认 8 个全新 Pd(I) 二聚体（D3, D4, D6, D8, D9, D10, D11, D23），涵盖 4 种全新结构基元！",
            13, total
        ),
        summary_slide(
            "Summary: Module 03 Complete — Unsupervised to Active Design",
            [
                ("01 · 03a MAPS", "PCA & t-SNE", ["StandardScaler before PCA", "PC1=size, PC2=polarity", "t-SNE: local islands only"], NAVY),
                ("02 · 03b CLUSTERS", "5 Engines", ["K-means, DBSCAN (-1), GMM", "Ward tree & GroupKFold CV", "Moons vs 17D & leak trap"], CORAL),
                ("03 · 03c KERNEL", "Consensus Vote", ["4 positives, 0 negatives", "k=8 R1: 78/348 (PCy3=0.235)", "52 clean DFT (no PC1'..4')"], NAVY),
                ("04 · LAB AUDIT", "80% Science Hit", ["03c-1/2/3: k=4..8 → 21/21", "Std extras: [40, 111, 112]", "8 Pd(I) dimers, 4 new motifs"], CORAL),
            ],
            "NEXT MODULE · 04",
            "Module 04 · Bayesian Optimization — Gaussian Processes, Uncertainty Quantification & Active Experimental Design",
            "MODULE 03 COMPLETE",
            "Complete Exercises 03c-1, 03c-2, and 03c-3 in the notebook, then bridge from unsupervised similarity to uncertainty-driven Bayesian Optimization.",
            "恭喜！到这里第三讲《无监督学习》03a–03c 全部贯通！我们从画出无标签化学星图，一路走到无负例顶刊催化剂发现。请完成练习 03c-1、03c-2 和 03c-3，下一讲第四章我们将进入《贝叶斯优化与主动学习》！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "03c · Dinuclear Pd(I) Catalyst Discovery — AI for Materials Science",
        "Slide Overview · 03c Pd(I) Dimer Discovery",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
