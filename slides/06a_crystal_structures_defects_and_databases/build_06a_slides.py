#!/usr/bin/env python3
"""Build 06a · Crystal Structures, Defects & Databases HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · PBC & Lattices"),
    (2, "02 · Space Groups & Prim"),
    (3, "03 · symprec & Defects"),
    (4, "04 · CIF, Matching & DBs"),
]


# ── BESPOKE VECTOR FIGURES FOR 06A ───────────────────────────────────────────

def fig_04_pbc_mic() -> str:
    b = []
    # Top Card: SMILES vs Periodic Lattice Matrix L & Fractional Coordinates f
    b.append(svg_card(12, 8, 696, 206, "Why SMILES Fails: Lattice Matrix L & Fractional Basis f",
                      "Infinite periodic crystals require lattice vectors a, b, c and f in [0, 1)^3", NAVY))

    # Left sub-box: Molecule (SMILES) vs Crystal
    b.append(f'<rect x="30" y="74" width="290" height="122" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="175" y="98" text-anchor="middle" font-size="12" fill="{CORAL}">SMILES / SDF (Molecules)</text>')
    b.append(f'<text x="175" y="118" text-anchor="middle" font-size="11" fill="{MUTED}">Finite covalent graph · discrete bonds</text>')
    b.append(f'<line x1="48" y1="130" x2="302" y2="130" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="175" y="152" text-anchor="middle" font-size="12" fill="{NAVY}">Lattice + Basis (Crystals)</text>')
    b.append(f'<text x="175" y="172" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">r = L·f = u·a + v·b + w·c</text>')
    b.append(f'<text x="175" y="188" text-anchor="middle" font-size="10.5" fill="{MUTED}">f in [0,1)^3 invariant under strain</text>')

    # Right sub-box: Parallelepiped unit cell vectors a, b, c
    b.append(f'<rect x="340" y="74" width="348" height="122" rx="8" fill="{NAVY_TINT}" fill-opacity="0.22" stroke="{NAVY}" stroke-width="1.1"/>')
    ox, oy = 406, 174
    # Parallelogram cell
    b.append(f'<polygon points="{ox},{oy} {ox+150},{oy} {ox+195},{oy-72} {ox+45},{oy-72}" fill="{WHITE}" fill-opacity="0.7" stroke="{NAVY_MID}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    # Basis vectors a, b, c
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+144}" y2="{oy}" stroke="{NAVY}" stroke-width="2.0" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="{ox+75}" y="{oy+15}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">a</text>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+43}" y2="{oy-68}" stroke="{NAVY}" stroke-width="2.0" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="{ox+12}" y="{oy-42}" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">b</text>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox-24}" y2="{oy-32}" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{ox-36}" y="{oy-30}" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">c</text>')
    # Atom at fractional f
    ax, ay = ox + 96, oy - 36
    b.append(f'<circle cx="{ax}" cy="{ay}" r="6.5" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.5"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ax-6}" y2="{ay+3}" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="3 2" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{ax+14}" y="{ay+4}" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">r = L·f</text>')
    b.append(f'<text x="674" y="98" text-anchor="end" font-size="11" fill="{NAVY}">SrTiO3: a = 3.905 Å</text>')
    b.append(f'<text x="674" y="116" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">Ti f = [0.5, 0.5, 0.5]</text>')

    # Bottom Card: Minimum Image Convention (MIC)
    b.append(svg_card(12, 228, 696, 228, "Minimum Image Convention (MIC): Cross-Boundary Neighbors",
                      "Never subtract raw Cartesian coordinates—use Structure.get_distance()", CORAL))

    # Main cell [0,1) and periodic image [1,2)
    cx0, cy0, cw, ch = 56, 304, 286, 102
    b.append(f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="6" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<rect x="{cx0+cw}" y="{cy0}" width="{cw}" height="{ch}" rx="6" fill="{WHITE}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{cx0+cw/2}" y="{cy0-8}" text-anchor="middle" font-size="11" fill="{NAVY}">Unit Cell [0, 1)</text>')
    b.append(f'<text x="{cx0+1.5*cw}" y="{cy0-8}" text-anchor="middle" font-size="11" fill="{MUTED}">Periodic Image [1, 2)</text>')

    # Atoms: A at u=0.05 (and image u=1.05), B at u=0.95
    xa0 = cx0 + 0.08 * cw
    xb  = cx0 + 0.92 * cw
    xa1 = cx0 + 1.08 * cw
    ym = cy0 + 52

    # Wrong naive distance (0.90 a)
    b.append(f'<line x1="{xa0+9}" y1="{ym+14}" x2="{xb-9}" y2="{ym+14}" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{(xa0+xb)/2}" y="{ym+33}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Naive |0.95 − 0.05| = 0.90 a (WRONG!)</text>')

    # True MIC distance (0.10 a) across boundary
    b.append(f'<line x1="{xb+9}" y1="{ym}" x2="{xa1-9}" y2="{ym}" stroke="{NAVY}" stroke-width="2.4"/>')
    b.append(f'<text x="{cx0+cw}" y="{ym-30}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">MIC = 0.10 a (TRUE!)</text>')

    b.append(f'<circle cx="{xa0}" cy="{ym}" r="8" fill="{NAVY}" stroke="{WHITE}" stroke-width="1.5"/>')
    b.append(f'<text x="{xa0}" y="{ym-14}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">u=0.05</text>')
    b.append(f'<circle cx="{xb}" cy="{ym}" r="8" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.5"/>')
    b.append(f'<text x="{xb-14}" y="{ym-14}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">u=0.95</text>')
    b.append(f'<circle cx="{xa1}" cy="{ym}" r="8" fill="{NAVY_MID}" stroke="{NAVY}" stroke-width="1.4" stroke-dasharray="3 2"/>')
    b.append(f'<text x="{xa1+12}" y="{ym-14}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">u=1.05</text>')

    b.append(f'<text x="360" y="438" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Verified MIC bonds: NaCl = 2.820 Å (a/2)  ·  GaAs = 2.448 Å (√3·a/4)</text>')
    return svg_wrap("\n".join(b))


def fig_06_spacegroups() -> str:
    b = []
    cards = [
        ("ROCKSALT · #225", "NaCl (Fm-3m)", "Cubic · a = 5.640 Å",
         ["2 Wyckoff sites -> 8 atoms", "Na (0,0,0) · Cl (0.5,0,0)", "Octahedral CN = 6", "Prim reduces 8 -> 2 atoms"], NAVY),
        ("PEROVSKITE · #221", "SrTiO3 (Pm-3m)", "Cubic · a = 3.905 Å",
         ["3 Wyckoff sites -> 5 atoms", "Sr (0,0,0) · Ti (0.5,0.5,0.5)", "O face-center (0.5,0.5,0)", "Already primitive (5 sites)"], NAVY),
        ("POLYMORPH A · #141", "TiO2 Anatase (I4_1/amd)", "Tetragonal · a=3.785, c=9.514",
         ["2 Wyckoff sites -> 12 atoms", "Body-centered I-lattice", "Edge-sharing TiO6 octahedra", "Higher photocatalytic activity"], CORAL),
        ("POLYMORPH B · #136", "TiO2 Rutile (P4_2/mnm)", "Tetragonal · a=4.594, c=2.959",
         ["2 Wyckoff sites -> 6 atoms", "Primitive P-lattice", "Corner + edge TiO6 chains", "Ground-state TiO2 phase"], CORAL),
    ]
    for idx, (tag, title, sub, pts, col) in enumerate(cards):
        col_i = idx % 2
        row_i = idx // 2
        x = 12 + col_i * 356
        y = 8 + row_i * 228
        b.append(svg_card(x, y, 340, 214, title, sub, col))
        b.append(f'<rect x="{x+96}" y="{y+64}" width="148" height="20" rx="10" fill="{WHITE}" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="{x+170}" y="{y+78}" text-anchor="middle" font-size="10" fill="{col}">{tag}</text>')
        for j, pt in enumerate(pts):
            b.append(f'<text x="{x+24}" y="{y+110 + j*25}" font-size="12" fill="{INK}">· {pt}</text>')
    return svg_wrap("\n".join(b))


def fig_07_primitive_speedup() -> str:
    b = []
    # Top Card: Conventional -> Primitive Reduction
    b.append(svg_card(12, 8, 696, 186, "Same Infinite Crystal, Fewer Atoms: Conventional → Primitive",
                      "SpacegroupAnalyzer(s, symprec=1e-2).get_primitive_standard_structure()", NAVY))

    # Left: NaCl Conventional (8 atoms)
    b.append(f'<rect x="34" y="76" width="268" height="100" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="168" y="100" text-anchor="middle" font-size="12.5" fill="{CORAL}">Conventional Cell (Fm-3m)</text>')
    b.append(f'<text x="168" y="124" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{INK}">8 atoms (4 Na + 4 Cl)</text>')
    b.append(f'<text x="168" y="148" text-anchor="middle" font-size="11.5" fill="{MUTED}">100% DFT compute cost (8³ = 512)</text>')

    # Arrow
    b.append(f'<line x1="308" y1="126" x2="404" y2="126" stroke="{NAVY}" stroke-width="2.0" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="356" y="114" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">64× speedup</text>')
    b.append(f'<text x="356" y="146" text-anchor="middle" font-size="10.5" fill="{MUTED}">O(N³) scaling</text>')

    # Right: NaCl Primitive (2 atoms)
    b.append(f'<rect x="412" y="76" width="274" height="100" rx="8" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="549" y="100" text-anchor="middle" font-size="12.5" fill="{NAVY}">Primitive Cell (60° Rhombohedral)</text>')
    b.append(f'<text x="549" y="124" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{INK}">2 atoms (1 Na + 1 Cl)</text>')
    b.append(f'<text x="549" y="148" text-anchor="middle" font-size="11.5" fill="{NAVY}">1.56% DFT cost (2³ = 8 · identical physics!)</text>')

    # Bottom Card: Quantitative Speedup Bar Chart
    b.append(svg_card(12, 208, 696, 248, "Theoretical Kohn-Sham DFT Speedup: (N_conv / N_prim)³",
                      "Centered lattices (F, I) yield massive primitive savings; primitive P lattices stay 1.0x", CORAL))
    rows = [
        ("NaCl (F #225)",       "8 → 2",  64.0, NAVY),
        ("GaAs (F #216)",       "8 → 2",  64.0, NAVY),
        ("TiO2 Anatase (#141)", "12 → 6",  8.0, CORAL),
        ("TiO2 Rutile (#136)",  "6 → 6",   1.0, MUTED),
        ("SrTiO3 (P #221)",     "5 → 5",   1.0, MUTED),
    ]
    for i, (nm, red, sp, col) in enumerate(rows):
        y = 278 + i * 33
        bw = max(8.0, (sp / 64.0) * 340.0)
        b.append(f'<text x="176" y="{y+16}" text-anchor="end" font-size="11.5" fill="{INK}">{nm}</text>')
        b.append(f'<text x="238" y="{y+16}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{red}</text>')
        b.append(f'<rect x="252" y="{y+2}" width="{bw:.1f}" height="18" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{260+bw:.1f}" y="{y+16}" font-size="12" font-family="Consolas, monospace" fill="{col}">{sp:.1f}x</text>')
    return svg_wrap("\n".join(b))


def fig_09_symprec_trap() -> str:
    b = []
    # Left Card: Tetragonal BaTiO3 Distortion
    b.append(svg_card(12, 8, 316, 448, "Ferroelectric BaTiO3 Distortion",
                      "Tiny 0.06 Å Ti shift creates spontaneous P", NAVY))
    # Draw tetragonal cage
    ux, uy, uw, uh = 76, 114, 188, 224
    b.append(f'<rect x="{ux}" y="{uy}" width="{uw}" height="{uh}" rx="4" fill="{NAVY_TINT}" fill-opacity="0.22" stroke="{NAVY}" stroke-width="1.4"/>')
    # Corner Ba atoms
    for bx in (ux, ux + uw):
        for by in (uy, uy + uh):
            b.append(f'<circle cx="{bx}" cy="{by}" r="10" fill="{NAVY}" stroke="{WHITE}" stroke-width="1.5"/>')
    b.append(f'<text x="{ux-14}" y="{uy+4}" text-anchor="end" font-size="11" fill="{NAVY}">Ba</text>')
    # Geometric center (dashed cross)
    cx, cy = ux + uw / 2, uy + uh / 2
    b.append(f'<line x1="{cx-16}" y1="{cy}" x2="{cx+16}" y2="{cy}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 2"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="none" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="2 2"/>')
    # Displaced Ti atom upward by Δz
    ty = cy - 26
    b.append(f'<circle cx="{cx}" cy="{ty}" r="12" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.8"/>')
    b.append(f'<text x="{cx}" y="{ty+4}" text-anchor="middle" font-size="10.5" fill="{WHITE}">Ti</text>')
    # Polarization arrow P
    b.append(f'<line x1="{cx+36}" y1="{cy+16}" x2="{cx+36}" y2="{ty-14}" stroke="{CORAL}" stroke-width="2.2" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{cx+46}" y="{ty-2}" font-size="12" fill="{CORAL}">Polar P</text>')
    b.append(f'<text x="{cx}" y="{uy+uh+28}" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Δz = +0.015 c ≈ 0.06 Å</text>')
    b.append(f'<text x="{cx}" y="{uy+uh+48}" text-anchor="middle" font-size="11" fill="{MUTED}">a = 3.992 Å · c = 4.036 Å (c/a = 1.011)</text>')
    b.append(f'<text x="{cx}" y="{uy+uh+72}" text-anchor="middle" font-size="11.5" fill="{NAVY}">True symmetry: P4mm (#99, polar)</text>')

    # Right Card: symprec Tolerance Ruler
    b.append(svg_card(344, 8, 364, 448, "symprec Sensitivity Ruler",
                      "Loose tolerance erases real polar symmetry!", CORAL))
    tols = [
        ("1e-3 Å", "P4mm (#99)",  "Tetragonal · Polar ✓",   NAVY,  NAVY_TINT),
        ("1e-2 Å", "P4mm (#99)",  "Standard DFT tol ✓",     NAVY,  NAVY_TINT),
        ("0.10 Å", "P4mm (#99)",  "Still resolves 0.06 Å",  NAVY_MID, WHITE),
        ("0.25 Å", "Pm-3m (#221)","FALSE Cubic! (Trap ✗)", CORAL, CORAL_TINT),
    ]
    for i, (tol, sg, desc, col, bg) in enumerate(tols):
        y = 86 + i * 76
        b.append(f'<rect x="366" y="{y}" width="320" height="58" rx="8" fill="{bg}" fill-opacity="0.48" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="384" y="{y+25}" font-size="12.5" font-family="Consolas, monospace" fill="{col}">symprec = {tol}</text>')
        b.append(f'<text x="668" y="{y+25}" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{sg}</text>')
        b.append(f'<text x="384" y="{y+45}" font-size="11.5" fill="{col if col==CORAL else MUTED}">{desc}</text>')

    b.append(f'<rect x="366" y="394" width="320" height="44" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="526" y="413" text-anchor="middle" font-size="11.5" fill="{INK}">Rule of thumb: use symprec = 1e-2 Å</text>')
    b.append(f'<text x="526" y="430" text-anchor="middle" font-size="10" fill="{MUTED}">Too tight fails on DFT noise; too loose hides polar P</text>')
    return svg_wrap("\n".join(b))


def fig_10_supercell_defects() -> str:
    b = []
    # Top Card: 1x1x1 vs 2x2x2 Supercell Vacancy
    b.append(svg_card(12, 8, 696, 266, "Why Point Defects Need Supercells: Diluting Periodic Images",
                      "Removing 1 O atom from SrTiO3: 1x1x1 (33% fake) vs. 2x2x2 supercell (4.2% dilute)", CORAL))

    # Left: 1x1x1 fake vacancy
    b.append(f'<rect x="32" y="76" width="308" height="178" rx="8" fill="{CORAL_TINT}" fill-opacity="0.48" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="186" y="100" text-anchor="middle" font-size="12.5" fill="{CORAL}">1×1×1 Primitive Cell (✗ Fake Defect)</text>')
    b.append(f'<rect x="148" y="114" width="76" height="76" rx="4" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.4"/>')
    b.append(f'<circle cx="186" cy="152" r="9" fill="none" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="3 2"/>')
    b.append(f'<text x="186" y="156" text-anchor="middle" font-size="9.5" fill="{CORAL}">V_O</text>')
    b.append(f'<text x="186" y="214" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">5 → 4 atoms (1/3 = 33.3% O lost!)</text>')
    b.append(f'<text x="186" y="236" text-anchor="middle" font-size="11" fill="{CORAL}">Vacancy touches its own image every 3.9 Å</text>')

    # Right: 2x2x2 supercell
    b.append(f'<rect x="364" y="76" width="322" height="178" rx="8" fill="{NAVY_TINT}" fill-opacity="0.38" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="525" y="100" text-anchor="middle" font-size="12.5" fill="{NAVY}">2×2×2 Supercell (✓ Dilute V_O••)</text>')
    gx, gy, gs = 477, 112, 46
    for r in range(2):
        for c in range(2):
            b.append(f'<rect x="{gx+c*gs}" y="{gy+r*gs}" width="{gs}" height="{gs}" fill="{WHITE}" stroke="{NAVY_MID}" stroke-width="1.1"/>')
    b.append(f'<circle cx="{gx+23}" cy="{gy+23}" r="8" fill="none" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="3 2"/>')
    b.append(f'<text x="{gx+23}" y="{gy+27}" text-anchor="middle" font-size="9" fill="{CORAL}">V_O</text>')
    b.append(f'<text x="525" y="222" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">40 → 39 atoms (1/24 = 4.2% V_O)</text>')
    b.append(f'<text x="525" y="242" text-anchor="middle" font-size="11" fill="{NAVY}">Symmetry drops: Pm-3m (#221) → P4/mmm (#123)</text>')

    # Bottom Card: O(N^3) Scaling Wall + La doping contrast
    b.append(svg_card(12, 290, 696, 166, "The Supercell Cost Wall & Site-Symmetry Contrast", None, NAVY))
    b.append(f'<rect x="34" y="346" width="318" height="92" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="193" y="370" text-anchor="middle" font-size="12.5" fill="{CORAL}">2×2×2 Supercell = 512× DFT Cost</text>')
    b.append(f'<text x="193" y="394" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">8× atoms  ⇒  8³ = 512× compute</text>')
    b.append(f'<text x="193" y="418" text-anchor="middle" font-size="11" fill="{MUTED}">Direct motivation for Ch10 MLIPs (O(N))</text>')

    b.append(f'<rect x="368" y="346" width="318" height="92" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="527" y="370" text-anchor="middle" font-size="12.5" fill="{NAVY}">Contrast: La_Sr Doping (12.5%)</text>')
    b.append(f'<text x="527" y="394" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Replace corner Sr (0,0,0) → 40 atoms</text>')
    b.append(f'<text x="527" y="418" text-anchor="middle" font-size="11" fill="{NAVY}">Cubic corner site preserves Pm-3m (#221)</text>')
    return svg_wrap("\n".join(b))


def fig_12_cif_matcher() -> str:
    b = []
    # Top Card: CIF Lossless Round-Trip
    b.append(svg_card(12, 8, 696, 198, "CIF Standardization: Lossless Crystal Exchange Format",
                      "Crystallographic Information File (CIF) stores cell parameters, symmetry & fractional sites", NAVY))

    b.append(f'<rect x="32" y="82" width="166" height="96" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="115" y="110" text-anchor="middle" font-size="12.5" fill="{NAVY}">pymatgen Structure</text>')
    b.append(f'<text x="115" y="132" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">SrTiO3 (Pm-3m)</text>')
    b.append(f'<text x="115" y="154" text-anchor="middle" font-size="11" fill="{MUTED}">In-memory object</text>')

    b.append(f'<line x1="202" y1="130" x2="262" y2="130" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="232" y="118" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">.to("cif")</text>')

    b.append(f'<rect x="268" y="76" width="184" height="108" rx="8" fill="{NAVY_TINT}" fill-opacity="0.3" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="360" y="98" text-anchor="middle" font-size="11.5" fill="{INK}">Standard CIF Text</text>')
    b.append(f'<text x="282" y="120" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">_cell_length_a 3.905</text>')
    b.append(f'<text x="282" y="138" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">_space_group_IT 221</text>')
    b.append(f'<text x="282" y="156" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">_atom_site_fract_x</text>')
    b.append(f'<text x="282" y="172" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">_formula Sr1 Ti1 O3</text>')

    b.append(f'<line x1="456" y1="130" x2="516" y2="130" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="486" y="118" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">from_str</text>')

    b.append(f'<rect x="522" y="82" width="166" height="96" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="605" y="110" text-anchor="middle" font-size="12.5" fill="{NAVY}">Reloaded Structure</text>')
    b.append(f'<text x="605" y="132" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Lossless Round-Trip</text>')
    b.append(f'<text x="605" y="154" text-anchor="middle" font-size="11" fill="{NAVY}">fit() == True ✓</text>')

    # Bottom Card: StructureMatcher Deduplication Matrix
    b.append(svg_card(12, 222, 696, 234, "StructureMatcher().fit(): Preventing Train/Test Leakage",
                      "Shifted origins, rotated axes, and supercells look different as numbers yet represent the SAME crystal", CORAL))

    cases = [
        ("SrTiO3 vs. CIF Reload",     "True ✓",  "Identical crystal verified", NAVY,  NAVY_TINT),
        ("SrTiO3 vs. 2×1×1 Supercell","True ✓",  "Catches hidden supercell duplicate!", CORAL, CORAL_TINT),
        ("Anatase vs. Rutile TiO2",   "False ✗", "Distinct polymorphs kept separate", NAVY, WHITE),
    ]
    for i, (pair, res, note, col, bg) in enumerate(cases):
        y = 292 + i * 50
        b.append(f'<rect x="34" y="{y}" width="652" height="40" rx="7" fill="{bg}" fill-opacity="0.45" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="52" y="{y+25}" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{pair}</text>')
        b.append(f'<text x="408" y="{y+25}" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{res}</text>')
        b.append(f'<text x="670" y="{y+25}" text-anchor="end" font-size="11.5" fill="{MUTED}">{note}</text>')
    return svg_wrap("\n".join(b))


def fig_13_crystal_dbs() -> str:
    b = []
    # Top 3 Repository Pillars
    pillars = [
        ("EXPERIMENTAL", "COD", "&gt; 500,000 CIFs",
         ["Real XRD crystal structures", "Published crystallography", "Often lacks DFT energies", "Contains disorder / partial occ"], NAVY),
        ("DFT HIGH-THROUGHPUT", "MP / AFLOW / OQMD", "150k – 3.5M entries",
         ["Materials Project (&gt;150k)", "Relaxed cells, Eg &amp; Ehull", "Query via mp-api MPRester", "Consistent PBE functional"], NAVY_MID),
        ("AI + ACTIVE LEARNING", "DeepMind GNoME", "2.2M new / 380k stable",
         ["GNN-guided discovery (2023)", "380k below-hull predictions", "Expanded known stable space", "Still needs lab synthesis"], CORAL),
    ]
    for i, (tag, name, count, pts, col) in enumerate(pillars):
        x = 12 + i * 236
        b.append(svg_card(x, 8, 224, 294, name, count, col))
        b.append(f'<rect x="{x+44}" y="68" width="136" height="20" rx="10" fill="{WHITE}" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="{x+112}" y="82" text-anchor="middle" font-size="10" fill="{col}">{tag}</text>')
        for j, pt in enumerate(pts):
            b.append(f'<text x="{x+18}" y="{118 + j*42}" font-size="11.5" fill="{INK}">· {pt}</text>')

    # Bottom Card: PBE Bandgap Underestimation Warning
    b.append(svg_card(12, 318, 696, 138, "Critical Database Caveat: Never Mix DFT-PBE & Experimental Band Gaps", None, CORAL))
    b.append(f'<rect x="34" y="372" width="320" height="66" rx="8" fill="{CORAL_TINT}" fill-opacity="0.52" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="194" y="397" text-anchor="middle" font-size="12.5" fill="{CORAL}">PBE Band-Gap Underestimation</text>')
    b.append(f'<text x="194" y="420" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Eg(PBE) ≈ 0.6–0.7 × Eg(exp)</text>')

    b.append(f'<rect x="370" y="372" width="316" height="66" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="528" y="397" text-anchor="middle" font-size="12.5" fill="{NAVY}">Best Practice for ML</text>')
    b.append(f'<text x="528" y="420" text-anchor="middle" font-size="11.5" fill="{INK}">Keep functionals consistent; calibrate targets</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 06A",
            "Crystal Structures, Defects & Databases",
            "Periodic Lattices, Space-Group Symmetry, Supercell Vacancies & Crystal Repositories",
            "Companion Notebook: 06a_crystal_structures_defects_and_databases.ipynb",
            "欢迎来到第六讲第一节 06a。前五讲我们研究的是孤立的有机分子，从今天起正式进入向三维无限延伸的无机周期性晶体世界。本节将解决有限数字编码无限晶体、原始胞算力加速、超胞缺陷建模与晶体数据库检索四大问题。",
            total
        ),
        roadmap_slide(
            "Lecture 06a Roadmap: Finite Code for Infinite Crystals",
            [
                ("PART 01", "PBC & Lattices", ["SMILES vs. 3D periodic lattice", "r = L·f fractional basis", "Minimum Image Convention", "NaCl & GaAs bond checks"], NAVY),
                ("PART 02", "Space Groups & Prim", ["230 space groups & Wyckoff", "TiO2 Anatase vs. Rutile", "Primitive vs. conventional", "O(N³) DFT 64x speedup"], CORAL),
                ("PART 03", "symprec & Defects", ["BaTiO3 symprec=0.25 trap", "2x2x2 supercell dilution", "Symmetry drop 221 -> 123", "512x DFT cost wall"], NAVY),
                ("PART 04", "CIF, Matching & DBs", ["CIF lossless round-trip", "StructureMatcher deduplication", "COD, MP, AFLOW & GNoME", "PBE bandgap caveat"], CORAL),
            ],
            "GOAL",
            "Encode infinite 3D crystals with symmetry-compressed unit cells, model dilute defects safely, and query open crystal databases.",
            "本节学习路线分为四部分：先用周期性边界条件与分数坐标表达晶体；再利用空间群和原始胞给 DFT 计算提速 64 倍；接着避开对称容差 symprec 陷阱并学会扩建超胞制造氧空位；最后掌握 CIF 规范读写、防泄漏去重和全球晶体数据库。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Periodic Boundary Conditions & Fractional Basis",
            "Representing 10^22 atoms with one lattice matrix and fractional sites",
            "Lattice matrix L · Fractional f in [0,1)^3 · r = Lf · Minimum Image Convention",
            PARTS,
            "第一部分解决无机晶体建模的首要难题：一立方厘米晶体包含十的二十二次方个原子，计算机如何只用几行数字精确描述？答案就是晶格矩阵、分数坐标和周期性边界条件。",
            3, total
        ),
        split_slide(
            "Lattice Matrix L, Fractional Coords & MIC Distance",
            fig_04_pbc_mic(),
            code_panel(
                "06a · Lattice Basis & MIC Distance",
                '''from pymatgen.core import Structure, Lattice

sto = Structure.from_spacegroup("Pm-3m",
    Lattice.cubic(3.905), ["Sr","Ti","O"],
    [[0,0,0], [.5,.5,.5], [.5,.5,0]])
nacl = Structure.from_spacegroup("Fm-3m",
    Lattice.cubic(5.640), ["Na","Cl"],
    [[0,0,0], [.5,0,0]])
gaas = Structure.from_spacegroup("F-43m",
    Lattice.cubic(5.653), ["Ga","As"],
    [[0,0,0], [.25,.25,.25]])
print("Ti frac:", sto[1].frac_coords)
d1 = nacl.get_distance(0, 4)
d2 = gaas.get_distance(0, 4)
print(f"Na-Cl: {d1:.3f} A | Ga-As: {d2:.3f} A")''',
                '''Ti frac: [0.5 0.5 0.5]
Na-Cl: 2.820 A | Ga-As: 2.448 A''',
                badge="CELL 03 / EX 1", accent=NAVY, font_size=12.0
            ),
            "LATTICE + MIC",
            "Pair lattice matrix L with fractional f in [0,1)^3, and always call get_distance() so periodic images are checked across cell boundaries.",
            "SMILES 只能画有限共价图，无法表达无限晶体。用分数坐标搭配晶格矩阵后，晶胞拉伸时原子相对位置依然不变；算键长时绝对不能直接坐标相减，必须调用 get_distance 执行最小镜像约定，否则会漏掉跨边界的最近邻。",
            4, total
        ),
        section_divider_slide(
            2, "PART 02", "Space Groups & Primitive-Cell Speedup",
            "Compressing full crystals via 230 space groups and accelerating DFT by 64x",
            "Wyckoff sites · Structure.from_spacegroup · TiO2 polymorphs · O(N^3) scaling",
            PARTS,
            "第二部分看晶体对称性如何帮我们省力又省钱：230 种空间群能把整胞原子压缩成两三个非等价 Wyckoff 位点，而把常规胞化简为原始胞更能给第一性原理计算提速 64 倍。",
            5, total
        ),
        split_slide(
            "Building Polymorphs & Prototypes from 230 Space Groups",
            fig_06_spacegroups(),
            code_panel(
                "06a · Prototypes & TiO2 Polymorphs",
                '''anatase = Structure.from_spacegroup(
    "I4_1/amd", Lattice.tetragonal(3.785, 9.514),
    ["Ti", "O"], [[0, 0, 0], [0, 0, 0.208]])

rutile = Structure.from_spacegroup(
    "P4_2/mnm", Lattice.tetragonal(4.594, 2.959),
    ["Ti", "O"], [[0, 0, 0], [0.305, 0.305, 0]])

phases = [("NaCl", nacl), ("SrTiO3", sto),
          ("Anatase", anatase), ("Rutile", rutile)]
for nm, s in phases:
    sym, num = s.get_space_group_info()
    print(f"{nm:7s}: {sym:8s} (#{num}), {len(s):2d} sites")''',
                '''NaCl   : Fm-3m    (#225),  8 sites
SrTiO3 : Pm-3m    (#221),  5 sites
Anatase: I4_1/amd (#141), 12 sites
Rutile : P4_2/mnm (#136),  6 sites''',
                badge="CELL 03", accent=NAVY, font_size=12.0
            ),
            "SYMMETRY COMPRESSION",
            "One call to Structure.from_spacegroup() expands 2–3 Wyckoff sites into the full periodic crystal, cleanly separating polymorphs.",
            "锐钛矿和金红石的化学式都是二氧化钛，但空间群和晶格常数不同，光催化活性也截然不同。借助空间群对称操作，我们只需填入两三个非等价 Wyckoff 坐标，就能一键自动铺满整个晶胞并精确区分同分多晶型。",
            6, total
        ),
        split_slide(
            "Primitive vs. Conventional Cell: O(N^3) DFT Speedup",
            fig_07_primitive_speedup(),
            code_panel(
                "06a · Primitive Reduction & Speedup",
                '''from pymatgen.symmetry.analyzer import (
    SpacegroupAnalyzer as SGA,
)

structs = [("NaCl", nacl), ("SrTiO3", sto),
           ("Anatase", anatase), ("Rutile", rutile)]
for nm, s in structs:
    sga = SGA(s, symprec=1e-2)
    p = sga.get_primitive_standard_structure()
    sp = (len(s) / len(p)) ** 3
    r = f"{len(s):2d} -> {len(p):2d}"
    print(f"{nm:7s}: {r} ({sp:.1f}x)")''',
                '''NaCl   :  8 ->  2 (64.0x)
SrTiO3 :  5 ->  5 ( 1.0x)
Anatase: 12 ->  6 ( 8.0x)
Rutile :  6 ->  6 ( 1.0x)''',
                badge="CELL 03", accent=CORAL, font_size=12.0
            ),
            "ALWAYS REDUCE BEFORE DFT",
            "Primitive and conventional cells describe the same crystal, yet Kohn-Sham DFT scales as O(N^3)—reducing NaCl from 8 to 2 atoms cuts compute 64x.",
            "标准 Kohn–Sham DFT 求解波函数特征值的计算复杂度近似按原子数的三次方增长。常规胞 8 原子的 NaCl 和 GaAs 在物理上完全等价于 2 原子的原始胞，算前调用一次原始胞化简，算力直接省下 64 倍！",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Tolerance Traps, Supercells & Point Defects",
            "Why symprec breaks ferroelectric detection and why defects need 2x2x2 supercells",
            "BaTiO3 symprec=0.25 trap · 2x2x2 supercell · V_O•• & La doping · O(N^3) cost wall",
            PARTS,
            "第三部分聚焦材料模拟中最常踩的两个实战深坑：铁电微小畸变下的对称性容差 symprec 陷阱，以及为什么建造氧空位点缺陷必须先扩建超胞。",
            8, total
        ),
        split_slide(
            "The symprec Trap: Detecting Ferroelectric BaTiO3 Distortion",
            fig_09_symprec_trap(),
            code_panel(
                "06a · symprec Sensitivity in BaTiO3",
                '''lat = Lattice.tetragonal(3.992, 4.036)
pos = [[0,0,0],[.5,.5,.515],[.5,.5,.02],[.5,0,.51]]
bto = Structure.from_spacegroup(
    "P4mm", lat, ["Ba", "Ti", "O", "O"], pos)

for tol in [1e-3, 1e-2, 0.1, 0.25]:
    sga = SGA(bto, symprec=tol)
    sym = sga.get_space_group_symbol()
    num = sga.get_space_group_number()
    cs = sga.get_crystal_system()
    s_id = f"#{num:3d}, {cs}"
    print(f"tol={tol:<5} -> {sym:6s} ({s_id})")''',
                '''tol=0.001 -> P4mm   (# 99, tetragonal)
tol=0.01  -> P4mm   (# 99, tetragonal)
tol=0.1   -> P4mm   (# 99, tetragonal)
tol=0.25  -> Pm-3m  (#221, cubic)''',
                badge="CELL 04A", accent=CORAL, font_size=12.0
            ),
            "TOLERANCE DISCIPLINE",
            "Too loose a symprec erases real distortions (~0.06 Å ferroelectricity); too tight fails on DFT noise—standardize around symprec = 1e-2 Å.",
            "铁电钛酸钡的极化全靠中心 Ti 原子沿 c 轴偏移那短短 0.06 埃。如果把对称性识别容差 symprec 调得太松（比如 0.25 埃），程序就会把极性四方相误判成没有铁电性的高对称立方相，物理性质直接判错。",
            9, total
        ),
        split_slide(
            "2x2x2 Supercell Vacancies & Symmetry Breaking",
            fig_10_supercell_defects(),
            code_panel(
                "06a · Supercell Vacancy & Symmetry Drop",
                '''sto_sup = sto.copy()
sto_sup.make_supercell([2, 2, 2])
sg0 = SGA(sto_sup, 1e-2).get_space_group_number()
print(f"Full: {len(sto_sup)} atoms, SG #{sg0}")

o_idx = next(i for i, s in enumerate(sto_sup)
             if s.species_string == "O")
sto_vac = sto_sup.copy()
sto_vac.remove_sites([o_idx])
sg1 = SGA(sto_vac, 1e-2).get_space_group_number()
print(f"V_O : {len(sto_vac)} atoms, SG #{sg1}")''',
                '''Full: 40 atoms, SG #221  # Pm-3m (0.0% vac)
V_O : 39 atoms, SG #123  # P4/mmm (4.2% vac)''',
                badge="CELL 04B", accent=NAVY, font_size=12.0
            ),
            "DILUTE DEFECTS NEED SUPERCELLS",
            "Never remove an atom from a 5-atom cell—build a 2x2x2 supercell first (~4% V_O), accepting symmetry breaking and the 512x DFT cost.",
            "在五原子原胞里删掉一个氧等于丢失三分之一氧，且相邻周期镜像的空位会隔墙打架。必须先扩建 2×2×2 超胞将浓度稀释到 4.2%，此时 V_O 近邻钛原子局部配位数由 CN = 6 降至 CN = 5、空间群降维为 123 号，且 DFT 算力暴增 512 倍，这正是第十章引入机器学习势函数的直接动因。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "CIF Standardization, Crystal DBs & Deduplication",
            "Lossless CIF round-trips, StructureMatcher, and the COD / MP / GNoME ecosystem",
            "CIF format · StructureMatcher · COD (>500k) · MP (>150k) · AFLOW · GNoME (380k stable)",
            PARTS,
            "第四部分打通晶体数据工程闭环：怎么用国际标准 CIF 格式无损交换结构？怎么防止等价晶胞混入导致训练集泄漏？主流实验库与计算库又有哪些坑？",
            11, total
        ),
        split_slide(
            "CIF Round-Trip & StructureMatcher Deduplication",
            fig_12_cif_matcher(),
            code_panel(
                "06a · CIF Export & StructureMatcher",
                '''from pymatgen.analysis.structure_matcher import (
    StructureMatcher,
)

cif_txt = sto.to(fmt="cif")
reloaded = Structure.from_str(cif_txt, fmt="cif")
sto_211 = sto * [2, 1, 1]

m = StructureMatcher()
print("CIF round-trip :", m.fit(sto, reloaded))
print("2x1x1 supercell:", m.fit(sto, sto_211))
print("Anatase=Rutile :", m.fit(anatase, rutile))''',
                '''CIF round-trip : True
2x1x1 supercell: True
Anatase=Rutile : False''',
                badge="CELL 06", accent=NAVY, font_size=12.0
            ),
            "DEDUPLICATE BEFORE SPLITTING",
            "CIF exchanges crystals losslessly, while StructureMatcher detects equivalent lattices across supercells or shifted origins—preventing data leakage.",
            "同一块晶体换个原点或扩成 2×1×1 超胞，坐标数字全变了但物理上仍是同一结构。训练集和测试集如果混入等价晶胞就会产生严重的数据泄漏，建模切分前必须调用 StructureMatcher 做严格结构去重，并配合 06a 第四节演示的 GroupKFold 按化学式分组交叉验证以防止多晶型与应变构型泄漏。",
            12, total
        ),
        split_slide(
            "Global Crystal DBs: COD, Materials Project & GNoME",
            fig_13_crystal_dbs(),
            code_panel(
                "06a · Querying Materials Project (mp-api)",
                '''# Standard API query pattern (requires MP_API_KEY)
# from mp_api.client import MPRester
# with MPRester("YOUR_API_KEY") as mpr:
#     docs = mpr.materials.summary.search(
#         elements=["Ti", "O"],
#         energy_above_hull=(0, 0.05),
#         fields=["material_id", "formula_pretty",
#                 "band_gap", "energy_above_hull"]
#     )
print("MP TiO2: mp-2657 (Rutile), mp-390 (Anatase)")
print("Warning: PBE gap ~2.0 eV vs Exp 3.0-3.2 eV!")''',
                '''MP TiO2: mp-2657 (Rutile), mp-390 (Anatase)
Warning: PBE gap ~2.0 eV vs Exp 3.0-3.2 eV!''',
                badge="CELL 06 · DB", accent=CORAL, font_size=12.0
            ),
            "DATABASE HYGIENE",
            "COD holds >500k experimental CIFs, MP/AFLOW provide DFT properties, and GNoME adds 380k predicted crystals—never mix PBE and experimental gaps.",
            "公开晶体库各有所长：COD 沉淀了逾 50 万条实验衍射 CIF，Materials Project 和 AFLOW 提供高通量 DFT 物性，GNoME 则预测了 38 万个新稳定相。切记 PBE 泛函会系统低估带隙三至四成，绝不可与实验值混为一谈。",
            13, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 06a",
            [
                ("01 · PBC & MIC", "Infinite Lattices", ["r = L·f fractional basis", "f in [0,1)^3 strain-invariant", "Always use get_distance()"], NAVY),
                ("02 · SYMMETRY", "Space Groups & Prim", ["from_spacegroup() prototypes", "Polymorphs differ in SG", "Primitive cuts DFT by 64x"], CORAL),
                ("03 · DEFECTS", "symprec & Supercells", ["Standardize symprec = 1e-2 Å", "2x2x2 dilutes V_O to ~4%", "8x atoms = 512x DFT cost"], NAVY),
                ("04 · DATABASES", "CIF & Deduplication", ["Lossless CIF round-trip", "StructureMatcher prevents leaks", "Separate PBE vs. Exp gaps"], CORAL),
            ],
            "NEXT LECTURE · 06B",
            "06b_xrd_thermodynamics_and_electronic.ipynb — Simulated XRD Extinction, 0 K Convex Hulls, Pourbaix Diagrams & d-Band DOS",
            "PRACTICE",
            "Complete the GaAs MIC bond and La-doped SrTiO3 supercell exercises in 06a before evaluating crystal stability in 06b.",
            "本节我们完成了周期性晶胞编码、空间群与原始胞 64 倍提速、symprec 陷阱、超胞氧空位与 CIF 数据库去重。下一节 06b 我们将把这些晶胞投入实验表征与物理稳定性检验：布拉格消光 XRD、0 K 凸包、Pourbaix 相图与电子态密度！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "06a · Crystal Structures, Defects & Databases — AI for Materials Science",
        "Slide Overview · 06a Crystal Structures & Databases",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
