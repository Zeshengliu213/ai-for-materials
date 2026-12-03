#!/usr/bin/env python3
"""Build 05c · 3D Conformers, Geometry & Molecular Databases HTML Slide Deck (oe-course-slides style)."""
import sys
import math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · 3D Conformers"),
    (2, "02 · 3D Descriptors"),
    (3, "03 · SE(3) & ACSF"),
    (4, "04 · DBs & Yalkowsky"),
]


# ── BESPOKE VECTOR FIGURES FOR 05C ───────────────────────────────────────────

def fig_04_etkdg_pipeline() -> str:
    b = []
    # Top Card: 3-step 2D -> 3D conformer generation
    b.append(svg_card(12, 8, 696, 232, "2D Molecular Graph  ->  Relaxed 3D Geometry (ETKDGv3 + MMFF94)",
                      "Explicit hydrogens are mandatory before distance-geometry embedding", NAVY))

    steps = [
        ("1. Chem.AddHs(mol)", "Explicit H atoms!", "Prevents steric collapse", CORAL, 28),
        ("2. AllChem.ETKDGv3()", "Distance + Torsions", "CSD crystal angle priors", NAVY, 256),
        ("3. MMFF94 / UFF", "Force-Field Relax", "Relieves bond/angle strain", NAVY_MID, 484),
    ]
    for i, (cmd, sub, desc, col, x) in enumerate(steps):
        fill = CORAL_TINT if col == CORAL else (NAVY_TINT if col == NAVY else WHITE)
        b.append(f'<rect x="{x}" y="78" width="208" height="114" rx="8" fill="{fill}" fill-opacity="0.45" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+104}" y="104" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{cmd}</text>')
        b.append(f'<text x="{x+104}" y="132" text-anchor="middle" font-size="12" fill="{INK}">{sub}</text>')
        b.append(f'<text x="{x+104}" y="158" text-anchor="middle" font-size="11" fill="{MUTED}">{desc}</text>')
        if i < 2:
            b.append(f'<line x1="{x+210}" y1="135" x2="{x+226}" y2="135" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')

    b.append(f'<text x="360" y="218" text-anchor="middle" font-size="11.5" fill="{CORAL}">Warning: Omitting AddHs() distorts ring planarity &amp; H-bond clash distances!</text>')

    # Bottom Card: Aspirin vs Ibuprofen rotatable bonds
    b.append(svg_card(12, 256, 696, 200, "Rigid vs. Flexible Rotatable Torsions: Aspirin vs. Ibuprofen", None, CORAL))

    b.append(f'<rect x="28" y="312" width="320" height="128" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("CC(=O)Oc1ccccc1C(=O)O", 42, 316, 178, 100, bond_len=18, stroke_color=NAVY))
    b.append(f'<text x="276" y="352" text-anchor="middle" font-size="12.5" fill="{NAVY}">Aspirin</text>')
    b.append(f'<text x="276" y="376" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">2 conformer basins</text>')
    b.append(f'<text x="276" y="398" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">ΔE = 0.00 / 1.92 kcal/mol</text>')

    b.append(f'<rect x="372" y="312" width="320" height="128" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("CC(C)Cc1ccc(C(C)C(=O)O)cc1", 384, 316, 184, 100, bond_len=17, stroke_color=CORAL))
    b.append(f'<text x="622" y="352" text-anchor="middle" font-size="12.5" fill="{CORAL}">Ibuprofen</text>')
    b.append(f'<text x="622" y="376" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">4 rotatable bonds</text>')
    b.append(f'<text x="622" y="398" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Rich low-E ensemble</text>')
    return svg_wrap("\n".join(b))


def fig_05_boltzmann() -> str:
    b = []
    # Top Card: Ibuprofen 30-conformer Boltzmann distribution at 298 K (Cell 07)
    b.append(svg_card(12, 8, 696, 250, "Ibuprofen 30-Conformer Ensemble & Boltzmann Weights at 298 K",
                      "kB*T = 0.593 kcal/mol | pruneRmsThresh=-1.0 keeps all 30 states (ΔE_max = 1.50 kcal/mol)", NAVY))

    # 8 representative conformer ranks across the 30-state ensemble (SEED=42)
    confs = [
        ("#1 c19",  0.000, 4.7, NAVY),
        ("#2 c9",   0.000, 4.7, NAVY),
        ("#6 c27",  0.001, 4.7, NAVY),
        ("#11 c22", 0.004, 4.7, NAVY),
        ("#16 c16", 0.274, 3.0, NAVY_MID),
        ("#21 c29", 0.276, 2.9, NAVY_MID),
        ("#26 c15", 0.943, 1.0, CORAL_MID),
        ("#30 c10", 1.496, 0.4, CORAL),
    ]
    ox, oy, ph = 52, 224, 126
    for i, (cid, de, pct, col) in enumerate(confs):
        x = ox + i * 80
        bh = max(8.0, (pct / 5.5) * ph)
        b.append(f'<rect x="{x}" y="{oy-bh:.1f}" width="52" height="{bh:.1f}" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{x+26}" y="{oy-bh-7:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{pct:.1f}%</text>')
        b.append(f'<text x="{x+26}" y="{oy+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{cid}</text>')
        b.append(f'<text x="{x+26}" y="{oy+30}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">+{de:.2f}</text>')

    b.append(f'<line x1="40" y1="{oy}" x2="684" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')

    # Bottom Card: Conformer sensitivity & DBP descriptor drift
    b.append(svg_card(12, 274, 696, 182, "Why Single Conformers Mislead: Ensemble Descriptor Drift", None, CORAL))
    b.append(f'<rect x="28" y="330" width="320" height="110" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="188" y="354" text-anchor="middle" font-size="12" fill="{NAVY}">Ibuprofen (30 confs, 298 K)</text>')
    b.append(f'<text x="188" y="382" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Rg range: [3.150, 3.374] A</text>')
    b.append(f'<text x="188" y="406" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Mean 3.324 | Boltz 3.327 A</text>')
    b.append(f'<text x="188" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">Near-degenerate low-E states (max 4.7%)</text>')

    b.append(f'<rect x="372" y="330" width="320" height="110" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="532" y="354" text-anchor="middle" font-size="12" fill="{CORAL}">Dibutyl Phthalate (40 confs)</text>')
    b.append(f'<text x="532" y="382" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Rg   range: 3.245 – 3.928 A</text>')
    b.append(f'<text x="532" y="406" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">NPR1 range: 0.291 – 0.576</text>')
    b.append(f'<text x="532" y="428" text-anchor="middle" font-size="10.5" fill="{CORAL}">PBF spans 0.936 – 1.915 A across folds!</text>')
    return svg_wrap("\n".join(b))


def fig_07_pmi_triangle() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Normalized Principal Moments of Inertia (PMI) Shape Triangle & PBF",
                      "NPR1 = I1/I3 vs. NPR2 = I2/I3 maps molecules from Rod (0,1) to Disc (0.5,0.5) to Sphere (1,1)", NAVY))

    # Triangle coordinates:
    # (NPR1, NPR2): Rod=(0, 1.0), Disc=(0.5, 0.5), Sphere=(1.0, 1.0)
    ox, oy, pw, ph = 94, 344, 520, 240
    def px(npr1): return ox + npr1 * pw
    def py(npr2): return oy - ((npr2 - 0.45) / 0.60) * ph

    p_rod = (px(0.0), py(1.0))
    p_disc = (px(0.5), py(0.5))
    p_sph = (px(1.0), py(1.0))

    b.append(f'<polygon points="{p_rod[0]:.1f},{p_rod[1]:.1f} {p_disc[0]:.1f},{p_disc[1]:.1f} {p_sph[0]:.1f},{p_sph[1]:.1f}" fill="{NAVY_TINT}" fill-opacity="0.22" stroke="{NAVY}" stroke-width="1.6"/>')
    b.append(f'<text x="{p_rod[0]:.1f}" y="{p_rod[1]-10:.1f}" text-anchor="middle" font-size="12" fill="{NAVY}">Rod (0, 1)</text>')
    b.append(f'<text x="{p_disc[0]:.1f}" y="{p_disc[1]+18:.1f}" text-anchor="middle" font-size="12" fill="{CORAL}">Disc (0.5, 0.5)</text>')
    b.append(f'<text x="{p_sph[0]:.1f}" y="{p_sph[1]-10:.1f}" text-anchor="middle" font-size="12" fill="{NAVY}">Sphere (1, 1)</text>')

    # Verified molecules (ETKDGv3 randomSeed=42)
    pts = [
        ("Hexane",     0.078, 0.964, "PBF=0.530", NAVY, +12, +14),
        ("Pentacene",  0.080, 0.920, "PBF=0.000 (flat)", CORAL, +14, +32),
        ("Ibuprofen",  0.132, 0.992, "PBF=0.888", NAVY_MID, +12, -12),
        ("Aspirin",    0.463, 0.658, "Asph=0.197", CORAL, +12, +4),
        ("Adamantane", 1.000, 1.000, "PBF=1.127", NAVY, -12, +20),
    ]
    for nm, n1, n2, note, col, dx, dy in pts:
        cx, cy = px(n1), py(n2)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" fill="{col}" stroke="{WHITE}" stroke-width="1.5"/>')
        anchor = "end" if dx < 0 else "start"
        b.append(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anchor}" font-size="11" font-family="Consolas, monospace" fill="{col}">{nm} ({note})</text>')

    # RDKit mini structures at corners
    b.append(rdkit_svg_group("c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", 28, 250, 160, 74, bond_len=13, stroke_color=CORAL))
    b.append(rdkit_svg_group("C1C2CC3CC1CC(C2)C3", 538, 178, 146, 96, bond_len=18, stroke_color=NAVY))

    # Bottom honest audit bar
    b.append(f'<rect x="28" y="372" width="664" height="68" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="360" y="396" text-anchor="middle" font-size="12" fill="{CORAL}">SASA, MolVolume, R/S Chirality &amp; Honest AqSolDB Audit</text>')
    b.append(f'<text x="360" y="420" text-anchor="middle" font-size="11" fill="{INK}">3D descriptors quantify sterics &amp; flatness, yet gas-phase conformers miss crystal lattice energy!</text>')
    return svg_wrap("\n".join(b))


def fig_09_xyz_failure() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 266, "Three Physical Symmetries Every 3D Molecular Model Must Obey",
                      "Energy & electronic gap remain invariant — raw (x, y, z) coordinates scramble!", NAVY))

    panels = [
        ("1. Translation", "R -> R + shift [-5, 5]", "Shift molecule in space", NAVY, 24),
        ("2. Rotation SO(3)", "R -> R @ Q (random SO(3))", "Spin in lab frame", CORAL, 252),
        ("3. Atom Permutation", "Atom #0 &lt;-&gt; Atom #5", "Arbitrary SMILES order", NAVY_MID, 480),
    ]
    for title, eq, sub, col, x in panels:
        b.append(f'<rect x="{x}" y="78" width="212" height="176" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+106}" y="102" text-anchor="middle" font-size="12.5" fill="{col}">{title}</text>')
        b.append(f'<line x1="{x+16}" y1="112" x2="{x+196}" y2="112" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="{x+106}" y="142" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">{eq}</text>')
        # Simple 3-atom visual motif
        cx, cy = x + 106, 188
        b.append(f'<circle cx="{cx-22}" cy="{cy+8}" r="7" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<circle cx="{cx}" cy="{cy-14}" r="9" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
        b.append(f'<circle cx="{cx+22}" cy="{cy+8}" r="7" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<line x1="{cx-16}" y1="{cy+2}" x2="{cx-5}" y2="{cy-8}" stroke="{INK}" stroke-width="1.4"/>')
        b.append(f'<line x1="{cx+16}" y1="{cy+2}" x2="{cx+5}" y2="{cy-8}" stroke="{INK}" stroke-width="1.4"/>')
        b.append(f'<text x="{x+106}" y="236" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')

    # Bottom Card: Empirical proof on Aspirin (30 confs -> 60 rigid poses)
    b.append(svg_card(12, 290, 696, 166, "Empirical Failure Check on Aspirin (30 Confs -> 60 Rigid Poses)", None, CORAL))
    b.append(f'<rect x="34" y="348" width="306" height="90" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="187" y="374" text-anchor="middle" font-size="12" fill="{CORAL}">Raw XYZ Ridge (E0 = 18.91 kcal/mol)</text>')
    b.append(f'<text x="187" y="403" text-anchor="middle" font-size="16.5" font-family="Consolas, monospace" fill="{CORAL}">Pred std = 2.295 kcal/mol</text>')
    b.append(f'<text x="187" y="425" text-anchor="middle" font-size="10.2" font-family="Consolas, monospace" fill="{INK}">[13.70, 24.82] | max |ΔR| = 13.86 A</text>')

    b.append(f'<rect x="366" y="348" width="320" height="90" rx="8" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="526" y="374" text-anchor="middle" font-size="12" fill="{NAVY}">True Physical Energy &amp; Bandgap</text>')
    b.append(f'<text x="526" y="403" text-anchor="middle" font-size="16.5" font-family="Consolas, monospace" fill="{NAVY}">E0 = 18.91 (ΔE = 0.000)</text>')
    b.append(f'<text x="526" y="425" text-anchor="middle" font-size="10.5" fill="{INK}">True physics ignores frame &amp; labels</text>')
    return svg_wrap("\n".join(b))


def fig_10_coulomb() -> str:
    b = []
    # Left Card: Coulomb Matrix + Distance Matrix invariance
    b.append(svg_card(12, 8, 344, 448, "Coulomb Matrix & Sorted Eigenspectrum",
                      "Rupp et al., PRL 108, 058301 (2012)", NAVY))

    b.append(f'<rect x="28" y="76" width="312" height="106" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="184" y="102" text-anchor="middle" font-size="12" fill="{NAVY}">Pairwise Electrostatic Matrix C_ij</text>')
    b.append(f'<text x="184" y="128" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">C_ii = 0.5 * Z_i ^ 2.4</text>')
    b.append(f'<text x="184" y="152" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">C_ij = Z_i*Z_j / ||R_i - R_j||</text>')
    b.append(f'<text x="184" y="172" text-anchor="middle" font-size="10.5" fill="{MUTED}">Distance ||R_i - R_j|| locks SE(3) invariance</text>')

    b.append(f'<line x1="184" y1="184" x2="184" y2="216" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="246" y="205" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">eigvalsh()[::-1]</text>')

    b.append(f'<rect x="28" y="220" width="312" height="114" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="184" y="244" text-anchor="middle" font-size="12" fill="{NAVY}">Sorted Eigenvalues λ_1 >= λ_2 >= ...</text>')
    b.append(f'<text x="184" y="272" text-anchor="middle" font-size="11.5" fill="{INK}">Sorting eliminates atom-index</text>')
    b.append(f'<text x="184" y="292" text-anchor="middle" font-size="11.5" fill="{INK}">permutation dependence cleanly!</text>')
    b.append(f'<text x="184" y="318" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">Pad smaller mols with zeros</text>')

    b.append(f'<rect x="28" y="352" width="312" height="86" rx="8" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="184" y="382" text-anchor="middle" font-size="12" fill="{NAVY}">Aspirin SE(3) + Perm Error</text>')
    b.append(f'<text x="184" y="414" text-anchor="middle" font-size="18" font-family="Consolas, monospace" fill="{NAVY}">1.14 × 10^-13  ✓</text>')

    # Right Card: Positional Isomer Resolution
    b.append(svg_card(372, 8, 336, 448, "Resolves Positional Isomers in 3D",
                      "Salicylic acid (ortho) vs. p-Hydroxybenzoic acid", CORAL))

    b.append(f'<rect x="388" y="76" width="304" height="134" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="98" text-anchor="middle" font-size="12" fill="{NAVY}">Salicylic Acid (ortho-OH)</text>')
    b.append(rdkit_svg_group("O=C(O)c1ccccc1O", 442, 102, 196, 98, bond_len=18, stroke_color=NAVY))

    b.append(f'<rect x="388" y="226" width="304" height="134" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="248" text-anchor="middle" font-size="12" fill="{CORAL}">p-Hydroxybenzoic Acid (para-OH)</text>')
    b.append(rdkit_svg_group("O=C(O)c1ccc(O)cc1", 442, 252, 196, 98, bond_len=18, stroke_color=CORAL))

    b.append(f'<rect x="388" y="376" width="304" height="62" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="402" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">||λ_ortho - λ_para||_2 = 20.857</text>')
    b.append(f'<text x="540" y="424" text-anchor="middle" font-size="10.5" fill="{INK}">Same formula C7H6O3, cleanly separated!</text>')
    return svg_wrap("\n".join(b))


def fig_11_acsf_soap() -> str:
    b = []
    # Left Card: Radial & Angular cutoff sphere around atom i
    b.append(svg_card(12, 8, 348, 448, "Local Atomic Environment within r_cut",
                      "Behler–Parrinello ACSF (PRL 2007) & SOAP", NAVY))

    cx, cy, rc = 186, 206, 114
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{rc}" fill="{NAVY_TINT}" fill-opacity="0.24" stroke="{NAVY}" stroke-width="1.4" stroke-dasharray="6 4"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="66" fill="none" stroke="{CORAL_MID}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    # Central atom i and neighbors j, k
    b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+58}" y2="{cy-32}" stroke="{INK}" stroke-width="1.6"/>')
    b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx-52}" y2="{cy-36}" stroke="{INK}" stroke-width="1.6"/>')
    b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+18}" y2="{cy+64}" stroke="{NAVY_MID}" stroke-width="1.2" stroke-dasharray="3 2"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="11" fill="{CORAL}"/>')
    b.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="11" fill="{WHITE}">i</text>')
    b.append(f'<circle cx="{cx+58}" cy="{cy-32}" r="9" fill="{NAVY}"/>')
    b.append(f'<text x="{cx+58}" y="{cy-28}" text-anchor="middle" font-size="10.5" fill="{WHITE}">j</text>')
    b.append(f'<circle cx="{cx-52}" cy="{cy-36}" r="9" fill="{NAVY}"/>')
    b.append(f'<text x="{cx-52}" y="{cy-32}" text-anchor="middle" font-size="10.5" fill="{WHITE}">k</text>')
    b.append(f'<circle cx="{cx+18}" cy="{cy+64}" r="7" fill="{NAVY_MID}"/>')
    b.append(f'<circle cx="{cx+128}" cy="{cy-76}" r="7" fill="{BORDER}"/>')
    b.append(f'<text x="{cx+128}" y="{cy-90}" text-anchor="middle" font-size="10" fill="{MUTED}">f_c = 0</text>')

    b.append(f'<text x="{cx}" y="346" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">r_cut = 5.0 A  (smooth cosine f_c)</text>')
    b.append(f'<text x="{cx}" y="370" text-anchor="middle" font-size="11" fill="{INK}">G2(R_ij): radial shells, shape (21, 4)</text>')
    b.append(f'<text x="{cx}" y="392" text-anchor="middle" font-size="11" fill="{CORAL}">G4(θ_ijk): 3-body angles (sp / sp2 / sp3)</text>')
    b.append(f'<text x="{cx}" y="422" text-anchor="middle" font-size="10.5" fill="{MUTED}">Local descriptors transfer across molecule sizes!</text>')

    # Right Card: G2 + G4 Hybridization, Extensivity & SOAP/MLIP Bridge
    b.append(svg_card(374, 8, 334, 448, "ACSF G2 / G4, Extensivity & SOAP",
                      "To Crystals (Mod 06) & MLIPs (Mod 10)", CORAL))

    b.append(f'<rect x="390" y="74" width="302" height="112" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="541" y="96" text-anchor="middle" font-size="12" fill="{NAVY}">Radial G2 &amp; Angular G4 (r_cut = 5.0 A)</text>')
    b.append(f'<text x="541" y="118" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">G2 (21, 4) SO(3) err = 4.44e-15 ✓</text>')
    b.append(f'<text x="541" y="142" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">G4(z=1,+1): Acetylene sp = 0.601</text>')
    b.append(f'<text x="541" y="164" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">Benzene sp2 = 4.413 | Methane sp3 = 1.709</text>')

    b.append(f'<rect x="390" y="200" width="302" height="102" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="541" y="224" text-anchor="middle" font-size="12" fill="{CORAL}">Total Energy Extensivity</text>')
    b.append(f'<text x="541" y="256" text-anchor="middle" font-size="16" font-family="Consolas, monospace" fill="{INK}">E_total = Σ_i  E_i(G_i)</text>')
    b.append(f'<text x="541" y="284" text-anchor="middle" font-size="10.5" fill="{MUTED}">Train on 20-atom mols -> predict 10,000-atom slabs</text>')

    b.append(f'<rect x="390" y="318" width="302" height="120" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="541" y="344" text-anchor="middle" font-size="12" fill="{NAVY}">SOAP &amp; Modern Equivariant GNNs</text>')
    b.append(f'<text x="406" y="370" font-size="11" fill="{INK}">· SOAP: smooth density + spherical Y_lm</text>')
    b.append(f'<text x="406" y="394" font-size="11" fill="{INK}">· Mod 06: Periodic crystals &amp; XRD</text>')
    b.append(f'<text x="406" y="418" font-size="11" fill="{INK}">· Mod 10: SchNet / MACE / NequIP MLIPs</text>')
    return svg_wrap("\n".join(b))


def fig_13_dbs_cliffs_ad() -> str:
    b = []
    # Top Card: 5 Public Databases table
    b.append(svg_card(12, 8, 696, 232, "Public Molecular & Materials Data Ecosystem",
                      "Know where to query structures, bioactivity, DFT geometries & benchmarks", NAVY))

    dbs = [
        ("PubChem",     "118M+ compounds",    "PUG-REST / PUG-View (Tm, density)", NAVY),
        ("ChEMBL",      "~2.4M bioactivities","IC50 / Ki / target assays", NAVY_MID),
        ("ZINC",        "3D purchasable",     "Ready-to-dock screening libraries", NAVY_MID),
        ("QM9",         "134k DFT 3D mols",   "B3LYP/6-31G(2df,p) HOMO/LUMO/U0", CORAL),
        ("MoleculeNet", "ML Benchmark Suite", "ESOL, Lipophilicity, BACE (Scaffold)", CORAL),
    ]
    for i, (nm, sz, use, col) in enumerate(dbs):
        y = 74 + i * 31
        b.append(f'<rect x="28" y="{y}" width="664" height="26" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="0.9"/>')
        b.append(f'<text x="42" y="{y+17}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{nm}</text>')
        b.append(f'<text x="172" y="{y+17}" font-size="11.5" fill="{INK}">{sz}</text>')
        b.append(f'<text x="348" y="{y+17}" font-size="11" fill="{MUTED}">{use}</text>')

    # Bottom Left: Activity Cliff (Phenol vs Catechol)
    b.append(svg_card(12, 254, 340, 202, "Activity Cliff (High Tanimoto, Huge ΔProp)",
                      "Adding 1 -OH breaks crystal / H-bond behavior", CORAL))
    b.append(rdkit_svg_group("Oc1ccccc1", 26, 314, 128, 78, bond_len=17, stroke_color=NAVY))
    b.append(f'<text x="90" y="408" text-anchor="middle" font-size="11" fill="{NAVY}">Phenol</text>')
    b.append(f'<text x="90" y="426" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">Tm=42.8°C | logS=-0.04</text>')

    b.append(rdkit_svg_group("Oc1ccccc1O", 198, 314, 134, 78, bond_len=17, stroke_color=CORAL))
    b.append(f'<text x="265" y="408" text-anchor="middle" font-size="11" fill="{CORAL}">Catechol</text>')
    b.append(f'<text x="265" y="426" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Tm=105.0°C | logS=+0.61</text>')

    # Bottom Right: Applicability Domain (AD)
    b.append(svg_card(368, 254, 340, 202, "Applicability Domain (AD) Gate",
                      "Never trust extrapolations outside training support", NAVY))
    b.append(f'<rect x="386" y="318" width="304" height="54" rx="7" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="340" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">max_Tanimoto(x_new, X_train) &gt;= 0.4</text>')
    b.append(f'<text x="538" y="360" text-anchor="middle" font-size="10.5" fill="{INK}">In-Domain: reliable prediction ✓</text>')

    b.append(f'<rect x="386" y="384" width="304" height="54" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="406" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Tanimoto &lt; 0.3 or High Leverage h_i</text>')
    b.append(f'<text x="538" y="426" text-anchor="middle" font-size="10.5" fill="{CORAL}">Out-of-Domain: flag &amp; abstain!</text>')
    return svg_wrap("\n".join(b))


def fig_14_yalkowsky_tm() -> str:
    b = []
    # Left Card: Yalkowsky equation + Anthracene vs Caffeine
    b.append(svg_card(12, 8, 356, 448, "Yalkowsky General Solubility Equation",
                      "Crystal Lattice Term (Tm) + Solvation Term (logP)", NAVY))

    b.append(f'<rect x="28" y="76" width="324" height="72" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="190" y="106" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">logS ≈ 0.5 - 0.01*max(Tm-25, 0) - logP</text>')
    b.append(f'<text x="190" y="132" text-anchor="middle" font-size="11" fill="{CORAL}">-0.01*max(Tm - 25, 0): Crystal fusion term!</text>')

    b.append(f'<rect x="28" y="164" width="324" height="128" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("c1ccc2cc3ccccc3cc2c1", 40, 174, 162, 88, bond_len=17, stroke_color=CORAL))
    b.append(f'<text x="272" y="200" text-anchor="middle" font-size="12.5" fill="{CORAL}">Anthracene</text>')
    b.append(f'<text x="272" y="224" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">Tm = 216.9 °C</text>')
    b.append(f'<text x="272" y="244" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">logS = -6.44</text>')
    b.append(f'<text x="190" y="278" text-anchor="middle" font-size="10.5" fill="{MUTED}">Tight π-π lattice resists water dissolution</text>')

    b.append(f'<rect x="28" y="308" width="324" height="128" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(rdkit_svg_group("Cn1c(=O)c2c(ncn2C)n(C)c1=O", 44, 316, 154, 92, bond_len=17, stroke_color=NAVY))
    b.append(f'<text x="272" y="344" text-anchor="middle" font-size="12.5" fill="{NAVY}">Caffeine</text>')
    b.append(f'<text x="272" y="368" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">Tm = 237.8 °C</text>')
    b.append(f'<text x="272" y="388" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">logS = -0.91</text>')
    b.append(f'<text x="190" y="422" text-anchor="middle" font-size="10.5" fill="{MUTED}">High Tm penalized, but LogP=-1.03 rescues!</text>')

    # Right Card: RMSE drop on 79 compounds (KFold(5, shuffle=True, random_state=42), Ridge(1.0))
    b.append(svg_card(382, 8, 326, 448, "5-Fold CV & LOO on melting_points.csv",
                      "N = 79 compounds with real PubChem experimental Tm", CORAL))

    bars = [
        ("2D MolLogP only",    1.131, CORAL,    108),
        ("Yalkowsky (0-param)",0.946, NAVY_MID, 168),
        ("MolLogP + Tm_C",     0.862, NAVY,     228),
    ]
    for lbl, rmse, col, y in bars:
        bw = (rmse / 1.35) * 240
        b.append(f'<text x="404" y="{y}" font-size="11.5" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="404" y="{y+10}" width="{bw:.1f}" height="24" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{412+bw:.1f}" y="{y+27}" font-size="12" font-family="Consolas, monospace" fill="{col}">{rmse:.3f}</text>')

    b.append(f'<rect x="400" y="294" width="290" height="142" rx="8" fill="{NAVY_TINT}" fill-opacity="0.38" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="545" y="320" text-anchor="middle" font-size="12.5" fill="{NAVY}">23.7% Error Drop with 1 Physical Feature!</text>')
    b.append(f'<text x="545" y="346" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">Tm &gt; 100°C (N=35): 1.421 -&gt; 0.984 (-30.8%)</text>')
    b.append(f'<text x="545" y="368" text-anchor="middle" font-size="10.2" font-family="Consolas, monospace" fill="{MUTED}">LOO (N=79): 2-feat Lin 0.866 vs 8-feat RF 0.869</text>')
    b.append(f'<text x="545" y="398" text-anchor="middle" font-size="11" fill="{CORAL}">Rigid high-melting crystals gain -30.8%!</text>')
    b.append(f'<text x="545" y="420" text-anchor="middle" font-size="10.5" fill="{INK}">Closes Module 02 crystal-lattice cliffhanger ✓</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 05C",
            "3D Conformers, Geometry & Molecular Databases",
            "ETKDGv3 Ensembles, SE(3)-Invariant Representations & Yalkowsky Melting Point",
            "Companion Notebook: 05c_3d_conformers_geometry_and_databases.ipynb",
            "欢迎来到第五章最后一节 05c《3D 构象、几何表征与分子数据库》。今天我们要解决 2D 分子图的两大盲区：第一，如何生成热力学合理的 3D 构象并构造满足物理对称性的表征；第二，如何从公开数据库引入实验熔点 Tm，破解第二章留下的晶格能伏笔！",
            total
        ),
        roadmap_slide(
            "Lecture 05c Roadmap: From 3D Geometry to Crystal Bridges",
            [
                ("PART 01", "3D Conformers", ["Mandatory Chem.AddHs()", "ETKDGv3 + MMFF94/UFF", "30-conf ensemble (ΔE=1.50)", "Boltzmann 298 K weights"], NAVY),
                ("PART 02", "3D Shape Space", ["PMI triangle (NPR1, NPR2)", "Planarity (PBF) & Asph", "SASA, MolVolume & R/S", "Honest 3D solubility audit"], CORAL),
                ("PART 03", "SE(3) & ACSF", ["Why raw XYZ fails (std 2.295)", "Coulomb eigenspectrum", "ACSF G2 & G4 (sp/sp2/sp3)", "SOAP -> Mod 06 & Mod 10"], NAVY),
                ("PART 04", "DBs & Yalkowsky", ["PubChem/ChEMBL/QM9", "PUG-REST + local cache", "Activity cliffs & AD gate", "Tm: -23.7% / -30.8% RMSE"], CORAL),
            ],
            "GOAL",
            "Bridge single-molecule 3D symmetry representations and real experimental crystal properties toward inorganic crystals (Module 06) and MLIPs (Module 10).",
            "05c 节由四大模块组成：先掌握 3D 构象生成与 298 K 玻尔兹曼系综平均；再用 PMI 三角形与 PBF 量化三维形状；接着用库仑矩阵、径向 G2 和角向 G4 对称函数满足 SE(3) 物理对称性；最后对接公开数据库、警惕活性悬崖，并用 Yalkowsky 方程把全库误差降低 23.7%、高熔点刚性分子降低 30.8%，完美兑现晶格能伏笔。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "3D Conformers & Boltzmann Ensembles",
            "Generating physically realistic 3D geometries and statistical populations",
            "Chem.AddHs · ETKDGv3 · MMFF94 / UFF · 30-Conf Ensemble · Boltzmann 298 K",
            PARTS,
            "第一部分进入三维空间的第一步：SMILES 字符串里没有任何 XYZ 坐标，RDKit 如何从零生成能量低、键角合理的 3D 构象系综？",
            3, total
        ),
        split_slide(
            "2D Graphs → 3D Conformers: ETKDGv3 & MMFF94",
            fig_04_etkdg_pipeline(),
            code_panel(
                "05c · ETKDGv3 + MMFF94 Setup",
                '''from rdkit import Chem
from rdkit.Chem import AllChem

# 1. Always add explicit H before 3D embedding!
mol = Chem.AddHs(Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O"))

# 2. Distance geometry + CSD torsion priors (ETKDGv3)
params = AllChem.ETKDGv3()
params.randomSeed = 42
cids = AllChem.EmbedMultipleConfs(
    mol, numConfs=10, params=params
)

# 3. Force-field relaxation (MMFF94 or UFF fallback)
res = AllChem.MMFFOptimizeMoleculeConfs(mol, numThreads=0)''',
                '''Embedded 10 Aspirin conformers (21 atoms incl. H)
MMFF94 converged: ΔE spans 0.00 – 1.92 kcal/mol
Tip: use UFFOptimizeMoleculeConfs() if metal atoms lack MMFF params''',
                badge="§1.1 · ETKDGV3 + MMFF94", accent=NAVY, font_size=11.5
            ),
            "EXPLICIT HYDROGENS",
            "Always call Chem.AddHs(mol) before ETKDGv3 embedding, then relax with MMFF94 (or UFF fallback) to eliminate unphysical steric clashes.",
            "生成 3D 构象的第一条铁律是必须先显式加氢 Chem.AddHs——如果不加氢，碳骨架缺少氢原子的空间位阻撑托，嵌入时会折叠成畸形几何！接着调用引入剑桥晶体库扭转角先验的 ETKDGv3 生成多构象，再用 MMFF94 力场（含金属时改用 UFF）消除局部张力。",
            4, total
        ),
        split_slide(
            "Conformer Ensembles, RMSD Pruning & Boltzmann 298 K",
            fig_05_boltzmann(),
            code_panel(
                "05c · 30-Conformer Ensemble & Boltzmann",
                '''mol = Chem.AddHs(Chem.MolFromSmiles("CC(C)Cc1ccc(cc1)C(C)C(=O)O"))
p = AllChem.ETKDGv3(); p.randomSeed = 42
p.pruneRmsThresh = -1.0  # keep all 30 initial conformers
cids = AllChem.EmbedMultipleConfs(mol, numConfs=30, params=p)
res = AllChem.MMFFOptimizeMoleculeConfs(mol)
energies = np.array([e for _, e in res])

# 298 K Boltzmann weights (k_B * T = 0.593 kcal/mol)
dE = energies - energies.min()
w = np.exp(-dE / 0.593); w /= w.sum()
rgs = np.array([Descriptors3D.RadiusOfGyration(mol, confId=c)
                for c in cids])
print(f"Rg [{rgs.min():.3f}, {rgs.max():.3f}] | "
      f"Boltz = {np.sum(w*rgs):.3f}")''',
                '''coords_all.shape = (30, 33, 3) | ΔE_max = 1.50 kcal/mol | max w = 4.7%
Rg [3.150, 3.374] A | Simple mean = 3.324 A | Boltz 298K = 3.327 A
Note: DBP (40 confs) Rg drifts 3.245–3.928 A across folds!''',
                badge="§1.1 · CELL 08", accent=CORAL, font_size=11.0
            ),
            "STATISTICAL MECHANICS",
            "Flexible molecules populate 298 K thermal ensembles (Ibuprofen's 30 states span Rg 3.150–3.374 A, max weight 4.7%); Boltzmann-weight by exp(-ΔE/0.593).",
            "柔性分子在室温下不是静止的单一构象：在布洛芬的 30 个构象采样（pruneRmsThresh=-1.0，坐标张量 30×33×3）中，能量跨度 1.50 千卡每摩尔，最高单构象权重仅 4.7%，回转半径 Rg 在 3.150 到 3.374 埃之间波动；而邻苯二甲酸二丁酯更剧烈漂移到 3.928 埃。按 298 K 玻尔兹曼分布加权平均才真实反映统计系综。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "3D Geometry Descriptors & Shape Space",
            "Quantifying rod-disc-sphere morphology, planarity, volume & sterics",
            "PMI Triangle (NPR1, NPR2) · Asphericity · PBF · SASA · MolVolume · Chirality",
            PARTS,
            "第二部分介绍如何把三维坐标浓缩成有物理意义的几何指标：分子像棍子、圆盘还是圆球？立体位阻和平面度有多大？以及它们对水溶解度到底帮了多少忙。",
            6, total
        ),
        split_slide(
            "PMI Shape Triangle, PBF, Volume & Honest 3D Audit",
            fig_07_pmi_triangle(),
            code_panel(
                "05c · Descriptors3D & PBF",
                '''from rdkit.Chem import Descriptors3D, rdMolDescriptors

for nm, smi in [
    ("Hexane",     "CCCCCC"),
    ("Pentacene",  "c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1"),
    ("Adamantane", "C1C2CC3CC1CC(C2)C3"),
    ("Ibuprofen",  "CC(C)Cc1ccc(cc1)C(C)C(=O)O"),
]:
    m = Chem.AddHs(Chem.MolFromSmiles(smi))
    p = AllChem.ETKDGv3(); p.randomSeed = 42
    AllChem.EmbedMolecule(m, p)
    AllChem.MMFFOptimizeMolecule(m)
    n1, n2 = Descriptors3D.NPR1(m), Descriptors3D.NPR2(m)
    pbf = rdMolDescriptors.CalcPBF(m)
    print(f"{nm:10s} ({n1:.3f},{n2:.3f}) PBF={pbf:.3f}")''',
                '''Hexane     (0.078,0.964) PBF=0.530 (rod-like)
Pentacene  (0.080,0.920) PBF=0.000 (flat ribbon!)
Adamantane (1.000,1.000) PBF=1.127 (sphere, Asph=0.000)
Ibuprofen  (0.132,0.992) PBF=0.888 | Aspirin (0.463,0.658)''',
                badge="§1.2 · CELL 10", accent=NAVY, font_size=11.0
            ),
            "SHAPE & HONESTY",
            "PMI ratios and PBF quantify rod-disc-sphere morphology, volume, and chirality, yet gas-phase 3D shapes barely improve aqueous solubility alone.",
            "归一化主惯性矩比 NPR1 和 NPR2 把所有分子映射到棍-盘-球三角形中：全平面的并五苯到最佳拟合平面的平均距离 PBF 精确等于 0.000 埃，正己烷像细棍，布洛芬落在 (0.132, 0.992)、PBF=0.888，而金刚烷精准落在球体顶点 (1.000, 1.000)、PBF=1.127。但诚实审计显示，孤立气相 3D 描述符对水溶解度提升微弱——因为瓶颈在固态晶格！",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Physical Symmetries, Coulomb Matrix & ACSF",
            "Enforcing SE(3) & permutation invariance for quantum & MLIP models",
            "Why XYZ Fails · Distance Matrix · Coulomb Matrix · ACSF G2 / G4 · SOAP",
            PARTS,
            "第三部分进入量子化学机器学习和原子间势函数（MLIP）的铁律：任何模型都必须严格遵守空间平移、旋转和原子重编号不变性。",
            8, total
        ),
        split_slide(
            "Why Raw (x, y, z) Coordinates Fail Machine Learning",
            fig_09_xyz_failure(),
            code_panel(
                "05c · Raw XYZ Ridge Failure (Cell 12 & 14)",
                '''# Train Ridge(1.0) on 30 Aspirin conformers (30, 63)
m_raw = Ridge(alpha=1.0).fit(X_confs, energies_asp)

# Apply 60 random SO(3) Q + shifts to E0=18.91 kcal/mol
for _ in range(60):
    Q, _ = np.linalg.qr(rng_3d.standard_normal((3, 3)))
    if np.linalg.det(Q) < 0: Q[:, 0] *= -1
    shift = rng_3d.uniform(-5.0, 5.0, size=3)
    X_rot.append((R_asp @ Q.T + shift).ravel())

pred = m_raw.predict(np.array(X_rot))
lo, hi = pred.min(), pred.max()
print(f"std={pred.std():.3f} [{lo:.2f}, {hi:.2f}]")''',
                '''X_confs=(30, 63) | Conformer energy std = 0.960 kcal/mol
60 rigid poses of E0=18.91 -> Raw XYZ Ridge:
  Pred std = 2.295 kcal/mol  (range [13.70, 24.82]!)
Cell 14 rigid+perm transform: max |ΔR| = 13.86 A''',
                badge="§2.1 · CELL 12 & 14", accent=CORAL, font_size=11.0
            ),
            "SYMMETRY LAW",
            "Translations, rotations, and atom re-indexing leave molecular energy unchanged; Ridge on raw XYZ fluctuates wildly (std = 2.295 kcal/mol, max |ΔR| = 13.86 A).",
            "在物理世界中，把阿司匹林做三维刚体旋转、平移并打乱原子编号，真实能量严格恒定在 18.91 千卡每摩尔。但如果在 30 个阿司匹林构象坐标矩阵 (30, 63)（构象能跨度 std=0.960）上训练标准 Ridge(alpha=1.0)，对同一最低能量构象施加 60 次随机 SO(3) 旋转与平移后，Raw XYZ 预测波动 std 高达 2.295 千卡每摩尔（范围 [13.70, 24.82]），Cell 14 刚体置换下坐标最大偏移更达 13.86 埃！",
            9, total
        ),
        split_slide(
            "Global 3D Invariance: Distance & Coulomb Matrices",
            fig_10_coulomb(),
            code_panel(
                "05c · coulomb_eigen_spectrum()",
                '''def coulomb_eigen_spectrum(Z, coords, max_atoms=25):
    Z = np.asarray(Z, dtype=float)
    diff = coords[:, None, :] - coords[None, :, :]
    dist = np.linalg.norm(diff, axis=-1)
    np.fill_diagonal(dist, 1.0)
    C = np.outer(Z, Z) / dist
    np.fill_diagonal(C, 0.5 * (Z ** 2.4))
    eig = np.sort(np.linalg.eigvalsh(C))[::-1]
    out = np.zeros(max_atoms)
    out[:len(eig)] = eig
    return out''',
                '''Coulomb eigenspectrum max error: 1.14e-13 ✓
Positional isomers (Salicylic vs p-Hydroxybenzoic):
  ||lambda_ortho - lambda_para||_2 = 20.857 ✓''',
                badge="§2.2–2.3 · CELL 14–16", accent=NAVY
            ),
            "GLOBAL INVARIANCE",
            "The Coulomb matrix uses pairwise distances to guarantee SE(3) invariance, and sorting its eigenvalues removes atom-indexing permutation.",
            "Rupp 等人在 PRL 提出的库仑矩阵极其优雅：非对角元用核电荷乘积除以原子间欧氏距离，天然锁死平移与旋转不变性；再对实对称矩阵求特征值并降序排列，彻底消除原子编号顺序的影响。经过刚体变换与打乱重排后，阿司匹林的库仑特征值谱最大误差仅为 1.14 乘十的负十三次方，还能清晰分辨邻位与对位羟基苯甲酸异构体！",
            10, total
        ),
        split_slide(
            "Local 3D Environments: ACSF (G2 / G4) & SOAP",
            fig_11_acsf_soap(),
            code_panel(
                "05c · Hand-Coded ACSF G2 & G4",
                '''def compute_acsf_g2(coords, r_cut=5.0,
                    rs_grid=(1.1, 1.5, 2.2, 3.0), eta=4.0):
    diff = coords[:, None] - coords[None, :]
    dist = np.linalg.norm(diff, axis=-1)
    fc = np.where(
        dist < r_cut,
        0.5 * (np.cos(np.pi * dist / r_cut) + 1.0), 0.0
    )
    np.fill_diagonal(fc, 0.0)
    return np.column_stack([
        np.sum(np.exp(-eta * (dist - rs)**2) * fc, axis=1)
        for rs in rs_grid
    ])
# + compute_acsf_g4(coords, r_cut=5.0, zetas=(1.0, 4.0))''',
                '''G2 shape = (21, 4) | SO(3)+shift max err = 4.44e-15 ✓
G4(zeta=1, lam=+1) separates carbon hybridization:
  Acetylene (sp, 180°)=0.601 | Benzene (sp2)=4.413 | Methane (sp3)=1.709''',
                badge="§3.1–3.2 · CELL 19–21", accent=NAVY, font_size=11.0
            ),
            "LOCAL EXTENSIVITY",
            "Cutoff-bounded ACSF G2/G4 and SOAP encode radial shells and sp/sp2/sp3 bond angles while keeping total energy additive E = Σ E_i.",
            "库仑矩阵是全局固定的，小分子训完没法直接外推到大体系。Behler-Parrinello 对称函数 ACSF 和 SOAP 换了思路：在截断半径 r_cut=5.0 埃内，径向函数 G2 给出 (21, 4) 维张量（刚体变换误差仅 4.44e-15），而三体角向函数 G4(z=1,+1) 清晰区分出乙炔 sp（0.601）、苯 sp2（4.413）和甲烷 sp3（1.709）碳杂化，再把原子局域能量相加，直接搭起通往第 06 章晶体与第 10 章 MLIP 的桥梁。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "Databases, Activity Cliffs & Yalkowsky Tm",
            "Public benchmarks, API retrieval, domain boundaries & crystal packing",
            "PubChem · ChEMBL · ZINC · QM9 · MoleculeNet · Activity Cliffs · AD · Yalkowsky GSE",
            PARTS,
            "第四部分回到真实材料科研闭环：认识五大公开数据库并学会抓包缓存物理量，警惕活性悬崖和适用域边界，最后用实验熔点打通溶解度预测的最后一公里。",
            12, total
        ),
        split_slide(
            "Public Databases, APIs, Activity Cliffs & Applicability Domain",
            fig_13_dbs_cliffs_ad(),
            code_panel(
                "05c · PubChem PUG-REST / PUG-View + AD",
                '''import time, requests

# 1. Fetch CID via PUG-REST & Tm via PUG-View (cached CSV)
url_cid = ("https://pubchem.ncbi.nlm.nih.gov/rest/pug/"
           f"compound/smiles/{smi}/cids/JSON")
# time.sleep(0.25)  # respect <= 5 req/sec + local cache!

# 2. Applicability Domain (AD) Tanimoto gate on test mol
sims = [DataStructs.TanimotoSimilarity(fp_new, fp)
        for fp in fps_tr]
status = "IN-DOMAIN" if max(sims) >= 0.40 else "OUT-OF-DOMAIN"''',
                '''Offline cache loaded: data/melting_points.csv (79 compounds)
Activity Cliff: Phenol (Tm=42.8 C) vs Catechol (Tm=105.0 C)
AD Gate: max_sim >= 0.40 -> allow prediction; < 0.30 -> abstain!''',
                badge="§4.1 · DATA & AD", accent=CORAL, font_size=11.0
            ),
            "DATA & BOUNDARIES",
            "Query physical measurements via throttled APIs with local caching, audit steep activity cliffs, and enforce Applicability Domain gates before deployment.",
            "在科研中我们要熟悉 PubChem、ChEMBL、ZINC、QM9 和 MoleculeNet 五大公开库。调用 PubChem API 抓取熔点时务必限速并缓存到本地 CSV。同时要像审稿人一样盯紧两大边界：一是活性悬崖——苯酚和邻苯二酚只差一个羟基，熔点却从 42.8 度暴跳到 105 度；二是适用域 AD——新分子与训练集最高相似度过低时必须主动拒答。",
            13, total
        ),
        split_slide(
            "Closing the Cliffhanger: Yalkowsky Equation with Real Tm",
            fig_14_yalkowsky_tm(),
            code_panel(
                "05c · Yalkowsky & 5-Fold Ridge(alpha=1.0)",
                '''cv5 = KFold(n_splits=5, shuffle=True, random_state=42)
for tr_i, te_i in cv5.split(mp):
    p2d[te_i] = Ridge(1.0).fit(
        X2d[tr_i], y[tr_i]).predict(X2d[te_i])
    ptm[te_i] = Ridge(1.0).fit(
        Xtm[tr_i], y[tr_i]).predict(Xtm[te_i])

# Zero-parameter Yalkowsky General Solubility Equation:
Tm_eff = np.maximum(mp["Tm_C"].values - 25.0, 0.0)
y_yalk = 0.5 - 0.01 * Tm_eff - mp["MolLogP"].values''',
                '''melting_points.csv (N = 79 real PubChem + AqSolDB):
  2D MolLogP only   5-fold RMSE = 1.131
  Yalkowsky (0-prm)        RMSE = 0.946
  MolLogP + Tm_C    5-fold RMSE = 0.862  (-23.7% drop!)
  Tm > 100°C (N=35): 1.421 -> 0.984 (-30.8%) | LOO: 0.866 vs RF 0.869''',
                badge="§4.2 · CELL 25", accent=NAVY, font_size=11.0
            ),
            "PHYSICS BEATS COMPLEXITY",
            "Adding just one crystal-lattice feature (experimental Tm) cuts 5-fold RMSE by 23.7% (1.131 -> 0.862) and by 30.8% on rigid Tm > 100°C solids (1.421 -> 0.984).",
            "终于到了揭晓第二章伏笔的时刻！固体溶进水里必须先破坏晶格，晶格能正好藏在实验熔点 Tm 里！在 79 个真实化合物上，使用 KFold(5, random_state=42) 和 Ridge(1.0)，仅仅加上 Tm_C 一列，5 折 RMSE 就从 1.131 降到 0.862（降幅 23.7%）；在 Tm 大于 100 度的刚性高熔点子集（N=35）上更从 1.421 暴降到 0.984（-30.8%），留一法下双变量线性模型（0.866）也击败了 8 特征随机森林（0.869）！",
            14, total
        ),
        summary_slide(
            "Summary: Module 05 Complete — Bridge to Crystals",
            [
                ("01 · CONFORMERS", "ETKDGv3 & Boltzmann", ["Mandatory Chem.AddHs()", "30-conf ensemble (ΔE=1.50)", "Boltzmann 298 K Rg (3.327 A)"], NAVY),
                ("02 · 3D GEOMETRY", "PMI, PBF & Honesty", ["Rod-disc-sphere PMI triangle", "PBF, SASA, MolVol, chirality", "3D shapes miss lattice term"], CORAL),
                ("03 · INVARIANCE", "SE(3) & Extensivity", ["Raw XYZ Ridge std=2.295 (13.86 A)", "Coulomb eigenspectrum (1e-13)", "ACSF G2/G4 & SOAP bridge"], NAVY),
                ("04 · DATABASES", "APIs & Yalkowsky Tm", ["PubChem/QM9/ChEMBL + AD", "Activity cliff awareness", "Tm cuts RMSE 23.7% (-30.8% rigid)"], CORAL),
            ],
            "NEXT MODULE · 06",
            "Module 06 · Materials Informatics — Periodic Crystals, Pymatgen, XRD, Phase Diagrams & Alloy Machine Learning",
            "MODULE COMPLETE",
            "You now master molecular representations from SMILES and SHAP to SE(3)-invariant 3D physics—ready to enter periodic inorganic crystals in Module 06!",
            "至此第五章《特征工程与分子信息学》圆满收官！我们从 SMILES 和数据卫生出发，走过了无量纲特征构造、Pipeline 防泄漏、博弈论 SHAP、ETKDGv3 构象、SE(3) 对称性直到晶格熔点闭环（引入 Tm 误差降低 23.7%，高熔点刚性分子降低 30.8%）。下一章 Module 06，我们将正式踏入周期性无机晶体材料的广阔世界！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "05c · 3D Conformers, Geometry & Molecular Databases — AI for Materials Science",
        "Slide Overview · 05c 3D Conformers, Geometry & Databases",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
