#!/usr/bin/env python3
"""Build 06b · XRD, Thermodynamics & Electronic Structure HTML Slide Deck (oe-course-slides style)."""
import sys
import math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Bragg & XRD"),
    (2, "02 · Convex Hull & Ehull"),
    (3, "03 · Perovskites & Pourbaix"),
    (4, "04 · DOS & Descriptors"),
]


# ── BESPOKE VECTOR FIGURES FOR 06B ───────────────────────────────────────────

def fig_04_bragg_scherrer() -> str:
    b = []
    # Top Card: Bragg Reflection Geometry
    b.append(svg_card(12, 8, 696, 196, "Bragg's Law: Mapping 3D Lattice Spacing d_hkl to 2θ",
                      "2 · d_hkl · sin(θ) = n · λ   (Cu Kα = 1.5406 Å)", NAVY))

    # Crystal planes (horizontal lines)
    px0, px1 = 76, 360
    for j in range(3):
        py = 96 + j * 36
        b.append(f'<line x1="{px0}" y1="{py}" x2="{px1}" y2="{py}" stroke="{NAVY_MID}" stroke-width="1.4"/>')
        for k in range(6):
            b.append(f'<circle cx="{px0+24+k*52}" cy="{py}" r="4.5" fill="{NAVY}"/>')
    # d_hkl arrow
    b.append(f'<line x1="{px0-18}" y1="96" x2="{px0-18}" y2="132" stroke="{CORAL}" stroke-width="1.4" marker-start="url(#aCoral)" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{px0-26}" y="118" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">d_hkl</text>')
    # Incident & diffracted rays
    b.append(f'<line x1="120" y1="68" x2="210" y2="96" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<line x1="210" y1="96" x2="300" y2="68" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<line x1="100" y1="88" x2="236" y2="132" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="4 2" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="236" y1="132" x2="352" y2="94" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="4 2" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="160" y="92" font-size="11" fill="{CORAL}">θ</text>')

    # Right summary box inside top card
    b.append(f'<rect x="390" y="76" width="294" height="110" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="537" y="102" text-anchor="middle" font-size="12.5" fill="{NAVY}">Why Peak Position Moves</text>')
    b.append(f'<text x="537" y="126" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">d = λ / (2 sin θ)</text>')
    b.append(f'<text x="537" y="150" text-anchor="middle" font-size="11" fill="{CORAL}">Tensile strain ε &gt; 0 ⇒ d↑ ⇒ 2θ shifts LEFT</text>')
    b.append(f'<text x="537" y="170" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">Δ(2θ) ≈ −2 · ε · tan(θ)</text>')

    # Bottom Left: Scherrer Crystallite Size Broadening
    b.append(svg_card(12, 220, 340, 236, "Scherrer Size: D = Kλ / (β cos θ)",
                      "Smaller nanocrystals produce broader XRD peaks", CORAL))
    ox, oy, pw, ph = 42, 412, 280, 114
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    xs = [ox + i * 2 for i in range(141)]
    # Narrow peak (FWHM 0.15 -> 54.3 nm) vs Broad peak (FWHM 0.45 -> 18.1 nm)
    p_sharp = "M " + " L ".join(f"{x:.1f},{oy - 102*math.exp(-0.5*((x-(ox+140))/11.0)**2):.1f}" for x in xs)
    p_broad = "M " + " L ".join(f"{x:.1f},{oy - 54*math.exp(-0.5*((x-(ox+140))/32.0)**2):.1f}" for x in xs)
    b.append(f'<path d="{p_broad}" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="2.0"/>')
    b.append(f'<path d="{p_sharp}" fill="none" stroke="{NAVY}" stroke-width="2.1"/>')
    b.append(f'<text x="{ox+140}" y="294" text-anchor="middle" font-size="11" fill="{NAVY}">FWHM 0.15° → D = 54.3 nm</text>')
    b.append(f'<text x="{ox+212}" y="352" font-size="10.5" fill="{CORAL}">0.45° → 18.1 nm</text>')
    b.append(f'<text x="{ox+pw/2}" y="434" text-anchor="middle" font-size="11" fill="{MUTED}">Anatase (101) around 2θ = 25.32°</text>')

    # Bottom Right: Strain Peak Shift Diagnostic
    b.append(svg_card(368, 220, 340, 236, "Lattice Strain Shift: Δ(2θ) ≈ −2ε tan θ",
                      "Doping or thermal stress shifts Bragg peaks", NAVY))
    sx, sy, sw = 398, 412, 280
    b.append(f'<line x1="{sx}" y1="{sy}" x2="{sx+sw}" y2="{sy}" stroke="{INK}" stroke-width="1.2"/>')
    sxs = [sx + i * 2 for i in range(141)]
    p_ref = "M " + " L ".join(f"{x:.1f},{sy - 96*math.exp(-0.5*((x-(sx+170))/13.0)**2):.1f}" for x in sxs)
    p_str = "M " + " L ".join(f"{x:.1f},{sy - 92*math.exp(-0.5*((x-(sx+105))/13.0)**2):.1f}" for x in sxs)
    b.append(f'<path d="{p_ref}" fill="none" stroke="{NAVY}" stroke-width="2.0"/>')
    b.append(f'<path d="{p_str}" fill="none" stroke="{CORAL}" stroke-width="2.0" stroke-dasharray="5 3"/>')
    b.append(f'<line x1="{sx+166}" y1="308" x2="{sx+110}" y2="308" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{sx+138}" y="298" text-anchor="middle" font-size="11" fill="{CORAL}">−Δ(2θ)</text>')
    b.append(f'<text x="{sx+190}" y="340" font-size="10.5" fill="{NAVY}">Unstrained</text>')
    b.append(f'<text x="{sx+42}" y="340" font-size="10.5" fill="{CORAL}">+ε Tensile</text>')
    b.append(f'<text x="{sx+sw/2}" y="434" text-anchor="middle" font-size="11" fill="{MUTED}">Larger atoms (e.g. Ba vs Sr) expand d</text>')
    return svg_wrap("\n".join(b))


def fig_05_extinction_xrd() -> str:
    b = []
    # Top Card: Systematic Extinction Rules
    b.append(svg_card(12, 8, 696, 178, "Structure Factor F_hkl & Systematic Extinction Rules",
                      "F_hkl = Σ f_j exp[2πi(h u_j + k v_j + l w_j)],  I ∝ |F_hkl|²", NAVY))

    b.append(f'<rect x="32" y="76" width="318" height="92" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="98" text-anchor="middle" font-size="12" fill="{NAVY}">BCC Fe (Im-3m, a = 2.87 Å)</text>')
    b.append(f'<text x="191" y="120" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Rule: h + k + l = even only</text>')
    b.append(f'<text x="191" y="142" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">(110) 44.7° · (200) 65.0° · (211) 82.3°</text>')
    b.append(f'<text x="191" y="160" text-anchor="middle" font-size="10.5" fill="{CORAL}">(100), (111), (210) forbidden (F=0)</text>')

    b.append(f'<rect x="370" y="76" width="318" height="92" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="529" y="98" text-anchor="middle" font-size="12" fill="{CORAL}">Diamond Si (Fd-3m, a = 5.43 Å)</text>')
    b.append(f'<text x="529" y="120" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">FCC + 2-atom basis cancels (200)!</text>')
    b.append(f'<text x="529" y="142" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">(111) 28.5° · (220) 47.3° · (311) 56.2°</text>')
    b.append(f'<text x="529" y="160" text-anchor="middle" font-size="10.5" fill="{CORAL}">(200) is strictly extinct (I = 0)</text>')

    # Bottom Card: TiO2 Anatase vs Rutile Stick XRD
    b.append(svg_card(12, 202, 696, 254, "Phase Identification: Simulated Cu Kα XRD of TiO2 Polymorphs",
                      "XRDCalculator cleanly separates Anatase (25.32°) from Rutile (27.46°)", CORAL))
    ox, oy, pw, ph = 72, 410, 594, 138
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    def px(tt): return ox + ((tt - 20.0) / 45.0) * pw
    for deg in [20, 25, 30, 35, 40, 45, 50, 55, 60, 65]:
        b.append(f'<text x="{px(deg):.1f}" y="{oy+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{deg}°</text>')

    anatase_pks = [(25.32, 100.0, "(101) 25.3°"), (37.82, 20.6, "(004)"), (48.08, 29.3, "(200)"), (53.93, 19.0, "(105)")]
    rutile_pks  = [(27.46, 100.0, "(110) 27.5°"), (36.11, 45.8, "(101)"), (41.27, 19.0, "(111)"), (54.36, 58.3, "(211)")]
    for tt, inten, lbl in anatase_pks:
        x = px(tt); h = (inten / 100.0) * (ph - 16)
        b.append(f'<line x1="{x:.1f}" y1="{oy}" x2="{x:.1f}" y2="{oy-h:.1f}" stroke="{NAVY}" stroke-width="3.0"/>')
        anc = "end" if tt < 26.0 else "middle"
        dx = -5 if anc == "end" else 0
        b.append(f'<text x="{x+dx:.1f}" y="{oy-h-6:.1f}" text-anchor="{anc}" font-size="10" fill="{NAVY}">{lbl}</text>')
    for tt, inten, lbl in rutile_pks:
        x = px(tt); h = (inten / 100.0) * (ph - 16)
        b.append(f'<line x1="{x:.1f}" y1="{oy}" x2="{x:.1f}" y2="{oy-h:.1f}" stroke="{CORAL}" stroke-width="3.0" stroke-dasharray="4 2"/>')
        anc = "start" if tt < 28.0 else "middle"
        dx = 5 if anc == "start" else 0
        b.append(f'<text x="{x+dx:.1f}" y="{oy-h-6:.1f}" text-anchor="{anc}" font-size="10" fill="{CORAL}">{lbl}</text>')

    b.append(f'<text x="{ox+pw/2}" y="444" text-anchor="middle" font-size="11.5" fill="{INK}">Diffraction angle 2θ (deg) — Solid Navy = Anatase · Dashed Coral = Rutile</text>')
    return svg_wrap("\n".join(b))


def fig_07_aflow_ref_audit() -> str:
    b = []
    # Top Card: S and Ta Elemental Outlier Strip Plot
    b.append(svg_card(12, 8, 696, 290, "Data Hygiene: Auditing Dirty AFLOW Elemental References",
                      "energy_per_atom_aflow.csv: corrupted reference states (S8, Ta8) poison ΔHf!", CORAL))

    # Left panel: Sulfur (S)
    b.append(f'<rect x="34" y="76" width="310" height="202" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="98" text-anchor="middle" font-size="12.5" fill="{NAVY}">Elemental Sulfur (S) Entries</text>')
    b.append(f'<line x1="60" y1="150" x2="318" y2="150" stroke="{BORDER}" stroke-width="1"/>')
    for dx in [188, 200, 212]:
        b.append(f'<circle cx="{dx}" cy="150" r="6" fill="{NAVY}"/>')
    b.append(f'<text x="200" y="134" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Clean S ref = −4.11 eV/atom</text>')
    b.append(f'<circle cx="96" cy="222" r="8" fill="{CORAL}"/>')
    b.append(f'<text x="196" y="226" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Dirty S8 = −23.56 eV/atom ✗</text>')
    b.append(f'<text x="189" y="258" text-anchor="middle" font-size="10.5" fill="{MUTED}">Overwrites μ_S by −19.4 eV/atom!</text>')

    # Right panel: Tantalum (Ta)
    b.append(f'<rect x="376" y="76" width="310" height="202" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="531" y="98" text-anchor="middle" font-size="12.5" fill="{NAVY}">Elemental Tantalum (Ta) Entries</text>')
    b.append(f'<line x1="402" y1="200" x2="660" y2="200" stroke="{BORDER}" stroke-width="1"/>')
    for dx in [516, 528, 540]:
        b.append(f'<circle cx="{dx}" cy="200" r="6" fill="{NAVY}"/>')
    b.append(f'<text x="528" y="224" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">Clean Ta ref = −10.10 eV/atom</text>')
    b.append(f'<circle cx="628" cy="136" r="8" fill="{CORAL}"/>')
    b.append(f'<text x="518" y="140" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Dirty Ta8 = +20.75 eV/atom ✗</text>')
    b.append(f'<text x="531" y="258" text-anchor="middle" font-size="10.5" fill="{MUTED}">Makes every Ta oxide falsely stable</text>')

    # Bottom Card: Median Filter Guardrail
    b.append(svg_card(12, 314, 696, 142, "Why One Dirty Reference Corrupts ΔHf = E_comp − Σ x_i μ_i", None, NAVY))
    b.append(f'<rect x="34" y="370" width="318" height="68" rx="8" fill="{CORAL_TINT}" fill-opacity="0.48" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="193" y="396" text-anchor="middle" font-size="12" fill="{CORAL}">Naive min(E) Reference Selection</text>')
    b.append(f'<text x="193" y="420" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Picks S8 (−23.56) → ΔHf(sulfides) &gt; 0!</text>')

    b.append(f'<rect x="368" y="370" width="318" height="68" rx="8" fill="{NAVY_TINT}" fill-opacity="0.38" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="527" y="396" text-anchor="middle" font-size="12" fill="{NAVY}">Median Outlier Audit (|E − med| ≤ 2.0)</text>')
    b.append(f'<text x="527" y="420" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Rejects S8 &amp; Ta8 → clean μ_S, μ_Ta ✓</text>')
    return svg_wrap("\n".join(b))


def fig_08_tio_convex_hull() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "0 K Ti–O Binary Convex Hull (19 AFLOW Phases)",
                      "Lower envelope = 8 ground states (Ehull = 0); ΔHf &lt; 0 alone does NOT guarantee stability!", NAVY))

    ox, oy, pw, ph = 86, 102, 578, 282
    def px(xO): return ox + xO * pw
    def py(ef): return oy + ((-ef) / 3.5) * ph  # Ef=0 at top, Ef=-3.5 at bottom

    # Axes & Grid
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy+ph}" stroke="{INK}" stroke-width="1.3"/>')
    for ef in [0.0, -1.0, -2.0, -3.0]:
        yt = py(ef)
        if ef != 0.0:
            b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.8" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{yt+4:.1f}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">{ef:.1f}</text>')
    for xO in [0.0, 0.25, 0.5, 0.67, 1.0]:
        xt = px(xO)
        b.append(f'<text x="{xt:.1f}" y="{oy+ph+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{xO:.2f}</text>')

    # Verified stable Ti-O hull vertices
    hull = [
        (0.000,  0.000, "Ti",   -10, -10),
        (0.143, -0.821, "Ti6O", -18, 16),
        (0.250, -1.389, "Ti3O", -18, 16),
        (0.333, -1.785, "Ti2O", -18, 16),
        (0.500, -2.565, "TiO",   -4, 18),
        (0.636, -3.152, "Ti4O7",-26, 16),
        (0.667, -3.155, "TiO2",  24, 14),
        (1.000,  0.000, "O2",    12, -10),
    ]
    pts_str = " ".join(f"{px(x):.1f},{py(e):.1f}" for x, e, *_ in hull)
    b.append(f'<polyline points="{pts_str}" fill="none" stroke="{NAVY}" stroke-width="2.4"/>')
    for x, e, lbl, dx, dy in hull:
        cx, cy = px(x), py(e)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" fill="{NAVY}" stroke="{WHITE}" stroke-width="1.5"/>')
        b.append(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{lbl}</text>')

    # Unstable high-E TiO (0.500, -2.203, Ehull=361.9 meV) & Ti4O5 (0.556, -2.680, Ehull=123.8 meV) & Ti5O9 (0.643, -3.145, 7.0 meV)
    # Arrow showing Ehull at xO = 0.500
    x_tio = px(0.500)
    y_hull_tio = py(-2.565)
    y_bad_tio  = py(-2.203)
    b.append(f'<line x1="{x_tio:.1f}" y1="{y_bad_tio:.1f}" x2="{x_tio:.1f}" y2="{y_hull_tio-5:.1f}" stroke="{CORAL}" stroke-width="2.0" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="{x_tio-4:.1f}" y="{y_bad_tio-4:.1f}" width="8" height="8" fill="{CORAL}" stroke="{WHITE}" stroke-width="1"/>')
    b.append(f'<text x="{x_tio+10:.1f}" y="{y_bad_tio-6:.1f}" font-size="11" fill="{CORAL}">High-E TiO (Ehull = 362 meV)</text>')

    # Ti4O5 unstable
    x_45, y_45 = px(0.556), py(-2.680)
    b.append(f'<rect x="{x_45-4:.1f}" y="{y_45-4:.1f}" width="8" height="8" fill="{CORAL}" stroke="{WHITE}" stroke-width="1"/>')
    b.append(f'<text x="{x_45+12:.1f}" y="{y_45-4:.1f}" font-size="10.5" fill="{CORAL}">Ti4O5 (124 meV)</text>')

    # Metastable window callout (empty upper-center/right above TiO2-O2 hull)
    b.append(f'<rect x="330" y="114" width="256" height="70" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="458" y="135" text-anchor="middle" font-size="11.5" fill="{CORAL}">Metastable Synthesis Window</text>')
    b.append(f'<text x="458" y="154" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">0 &lt; Ehull ≤ 50–70 meV/atom</text>')
    b.append(f'<text x="458" y="172" text-anchor="middle" font-size="10" fill="{MUTED}">e.g. Magneli Ti5O9 = 7.0 meV/at ✓</text>')

    b.append(f'<text x="{ox+pw/2}" y="424" text-anchor="middle" font-size="12" fill="{INK}">Oxygen atomic fraction x_O  (0 = Ti,  0.67 = TiO2,  1 = O2)</text>')
    b.append(f'<text x="34" y="{oy+ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 34 {oy+ph/2})">Formation energy ΔHf (eV/atom)</text>')
    return svg_wrap("\n".join(b))


def fig_10_perovskite_tolerance() -> str:
    b = []
    # Top Card: 1,929 Oxide Perovskite Ehull Distribution
    b.append(svg_card(12, 8, 696, 212, "Real Perovskite Dataset (N = 1,929): Ehull Distribution",
                      "data/perovskite_stability.csv — Median Ehull = 84.2 meV/atom", NAVY))
    bars = [
        ("Ehull ≤ 1 meV (Ground State)",     259, "13.4%", NAVY),
        ("Ehull ≤ 50 meV (Synthesizable)",   676, "35.0%", NAVY_MID),
        ("Ehull ≤ 70 meV (Metastable Cap)",  845, "43.8%", CORAL),
        ("Total Oxides Audited",            1929, "100%",  MUTED),
    ]
    for i, (lbl, cnt, pct, col) in enumerate(bars):
        y = 76 + i * 33
        bw = (cnt / 1929.0) * 320.0
        b.append(f'<text x="248" y="{y+16}" text-anchor="end" font-size="11.5" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="260" y="{y+2}" width="{bw:.1f}" height="18" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{268+bw:.1f}" y="{y+16}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{cnt:,} ({pct})</text>')

    # Bottom 2 Cards: Goldschmidt t vs Bartel tau
    b.append(svg_card(12, 236, 340, 220, "Goldschmidt Tolerance Factor t",
                      "Classical ionic packing ratio (1926)", NAVY))
    b.append(f'<text x="182" y="324" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">t = (r_A + r_X) / [√2 (r_B + r_X)]</text>')
    b.append(f'<rect x="36" y="346" width="292" height="44" rx="7" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="182" y="373" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Perovskite window: 0.8 ≤ t ≤ 1.0</text>')
    b.append(f'<text x="182" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">SrTiO3: t = 1.00 (cubic) · ~80% accuracy</text>')

    b.append(svg_card(368, 236, 340, 220, "Bartel SISSO Tolerance Factor τ",
                      "Data-driven descriptor (Sci. Adv. 2019)", CORAL))
    b.append(f'<text x="538" y="324" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">τ = r_X/r_B − n_A[n_A − (r_A/r_B)/ln(r_A/r_B)]</text>')
    b.append(f'<rect x="392" y="346" width="292" height="44" rx="7" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="538" y="373" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Perovskite window: τ &lt; 4.18 (92% acc)</text>')
    b.append(f'<text x="538" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">Fixes halides &amp; double perovskites</text>')
    return svg_wrap("\n".join(b))


def fig_11_pourbaix_znh2o() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Aqueous Zn–H2O Pourbaix (pH–E) Diagram ([Zn²⁺] = 10⁻⁶ M)",
                      "Vacuum Ehull = 0 cannot guarantee survival in acidic or alkaline electrolytes!", NAVY))

    ox, oy, pw, ph = 92, 388, 574, 286
    def px(ph_v): return ox + (ph_v / 14.0) * pw
    def py(u_v):  return oy - ((u_v + 1.8) / 3.3) * ph  # -1.8 to +1.5 V

    # Stability regions
    # Cathodic immunity Zn(s) below ~ -0.95 V (to pH 8.5) sloping down to -1.25 V at pH 14
    b.append(f'<polygon points="{px(0):.1f},{py(-1.8):.1f} {px(14):.1f},{py(-1.8):.1f} {px(14):.1f},{py(-1.26):.1f} {px(8.5):.1f},{py(-0.94):.1f} {px(0):.1f},{py(-0.94):.1f}" fill="{BORDER}" fill-opacity="0.35"/>')
    # Acidic corrosion Zn2+(aq) pH 0..8.5, U > -0.94
    b.append(f'<polygon points="{px(0):.1f},{py(-0.94):.1f} {px(8.5):.1f},{py(-0.94):.1f} {px(8.5):.1f},{py(1.5):.1f} {px(0):.1f},{py(1.5):.1f}" fill="{CORAL_TINT}" fill-opacity="0.55"/>')
    # Neutral passivation ZnO(s) pH 8.5..11.6
    b.append(f'<polygon points="{px(8.5):.1f},{py(-0.94):.1f} {px(11.6):.1f},{py(-1.12):.1f} {px(11.6):.1f},{py(1.5):.1f} {px(8.5):.1f},{py(1.5):.1f}" fill="{NAVY_TINT}" fill-opacity="0.58"/>')
    # Alkaline corrosion HZnO2- / ZnO2^2- pH 11.6..14
    b.append(f'<polygon points="{px(11.6):.1f},{py(-1.12):.1f} {px(14):.1f},{py(-1.26):.1f} {px(14):.1f},{py(1.5):.1f} {px(11.6):.1f},{py(1.5):.1f}" fill="{CORAL_TINT}" fill-opacity="0.55"/>')

    # Region boundaries
    b.append(f'<line x1="{px(0):.1f}" y1="{py(-0.94):.1f}" x2="{px(8.5):.1f}" y2="{py(-0.94):.1f}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{px(8.5):.1f}" y1="{py(-0.94):.1f}" x2="{px(14):.1f}" y2="{py(-1.26):.1f}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{px(8.5):.1f}" y1="{py(-0.94):.1f}" x2="{px(8.5):.1f}" y2="{py(1.5):.1f}" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<line x1="{px(11.6):.1f}" y1="{py(-1.12):.1f}" x2="{px(11.6):.1f}" y2="{py(1.5):.1f}" stroke="{NAVY}" stroke-width="1.4"/>')

    # Water stability window (-0.0591 V/pH)
    b.append(f'<line x1="{px(0):.1f}" y1="{py(0.0):.1f}" x2="{px(14):.1f}" y2="{py(-0.827):.1f}" stroke="{NAVY_MID}" stroke-width="1.4" stroke-dasharray="5 3"/>')
    b.append(f'<line x1="{px(0):.1f}" y1="{py(1.23):.1f}" x2="{px(14):.1f}" y2="{py(0.403):.1f}" stroke="{NAVY_MID}" stroke-width="1.4" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{px(1.2):.1f}" y="{py(1.23)-6:.1f}" font-size="10.5" fill="{NAVY_MID}">OER (1.23 − 0.059 pH)</text>')
    b.append(f'<text x="{px(4.5):.1f}" y="{py(-0.266)+16:.1f}" font-size="10.5" fill="{NAVY_MID}">HER (0 − 0.059 pH)</text>')

    # Region Labels
    b.append(f'<text x="{px(4.2):.1f}" y="{py(0.45):.1f}" text-anchor="middle" font-size="13" fill="{CORAL}">Zn²⁺ (aq)</text>')
    b.append(f'<text x="{px(4.2):.1f}" y="{py(0.22):.1f}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Acid dissolution</text>')
    b.append(f'<text x="{px(10.05):.1f}" y="{py(0.65):.1f}" text-anchor="middle" font-size="13" fill="{NAVY}">ZnO (s)</text>')
    b.append(f'<text x="{px(10.05):.1f}" y="{py(0.42):.1f}" text-anchor="middle" font-size="10.5" fill="{NAVY}">Passivation</text>')
    b.append(f'<text x="{px(12.8):.1f}" y="{py(0.45):.1f}" text-anchor="middle" font-size="11.5" fill="{CORAL}">ZnO₂²⁻ (aq)</text>')
    b.append(f'<text x="{px(6.5):.1f}" y="{py(-1.45):.1f}" text-anchor="middle" font-size="13" fill="{INK}">Zn (s) Immunity</text>')

    # Probed points
    probes = [(2.0, -0.1, "(2.0, -0.1V) ΔG=0.39", CORAL, 10, -8, "start"),
              (9.5,  0.2, "(9.5, +0.2V) ΔG=0.00", NAVY,   0, 18, "middle"),
              (10.0,-1.35,"(10, -1.35V) ΔG=0.33", INK,   10, -8, "start")]
    for ph_p, u_p, txt, col, dx, dy, anc in probes:
        b.append(f'<circle cx="{px(ph_p):.1f}" cy="{py(u_p):.1f}" r="5" fill="{col}" stroke="{WHITE}" stroke-width="1.5"/>')
        b.append(f'<text x="{px(ph_p)+dx:.1f}" y="{py(u_p)+dy:.1f}" text-anchor="{anc}" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{txt}</text>')

    # Axes & Ticks
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for p in range(0, 15, 2):
        b.append(f'<text x="{px(p):.1f}" y="{oy+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{p}</text>')
    for u in [-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5]:
        b.append(f'<text x="{ox-8}" y="{py(u)+4:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{u:+.1f}</text>')
    b.append(f'<text x="{ox+pw/2}" y="432" text-anchor="middle" font-size="12" fill="{INK}">Solution pH</text>')
    b.append(f'<text x="34" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 34 {oy-ph/2})">Potential U vs. SHE (V)</text>')
    return svg_wrap("\n".join(b))


def fig_13_dos_descriptors() -> str:
    b = []
    # Top Card: TiO2 Semiconductor vs Pd 4d Catalyst DOS
    b.append(svg_card(12, 8, 696, 246, "Electronic Density of States (DOS): Band Gap vs. d-Band Center",
                      "Fermi level EF = 0 eV separates occupied states (E ≤ 0) from unoccupied states (E &gt; 0)", NAVY))

    ox, oy, pw, ph = 64, 214, 594, 128
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    def px(e): return ox + ((e + 6.0) / 10.0) * pw
    # EF vertical line
    xf = px(0.0)
    b.append(f'<line x1="{xf:.1f}" y1="84" x2="{xf:.1f}" y2="{oy}" stroke="{INK}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{xf:.1f}" y="78" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">EF = 0 eV</text>')

    # TiO2 DOS (Valence E < -0.5, Conduction E > 2.52 -> Eg = 3.02 eV, g(EF) = 0)
    es = [-6.0 + i * 0.1 for i in range(101)]
    tio_y = [2.4*math.exp(-0.5*((e+2.2)/1.1)**2) + 2.0*math.exp(-0.5*((e-3.3)/0.7)**2) for e in es]
    tio_y = [v if (e < -0.45 or e > 2.55) else 0.0 for e, v in zip(es, tio_y)]
    tio_path = "M " + " L ".join(f"{px(e):.1f},{oy - v*38:.1f}" for e, v in zip(es, tio_y))
    b.append(f'<path d="{tio_path}" fill="url(#gNavy)" stroke="{NAVY}" stroke-width="2.0"/>')

    # Pd 4d DOS (occupied center -2.07 eV, crosses EF with g(EF) = 1.85)
    pd_y = [2.6*math.exp(-0.5*((e+2.1)/1.15)**2) + 1.2*math.exp(-0.5*((e+0.4)/0.75)**2) for e in es]
    pd_path = "M " + " L ".join(f"{px(e):.1f},{oy - v*38:.1f}" for e, v in zip(es, pd_y))
    b.append(f'<path d="{pd_path}" fill="url(#gCoral)" stroke="{CORAL}" stroke-width="2.0"/>')

    # Bandgap & d-band annotations
    b.append(f'<line x1="{px(-0.45):.1f}" y1="186" x2="{px(2.55):.1f}" y2="186" stroke="{NAVY}" stroke-width="1.5" marker-start="url(#aNavy)" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="{px(1.05):.1f}" y="178" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">TiO2 Eg = 3.02 eV</text>')
    b.append(f'<text x="{px(-2.07):.1f}" y="102" text-anchor="middle" font-size="11" fill="{CORAL}">Pd ε_d = −2.07 eV</text>')
    b.append(f'<text x="{px(0.2):.1f}" y="122" font-size="10.5" fill="{CORAL}">g(EF)=1.85</text>')

    for e in [-6, -4, -2, 0, 2, 4]:
        b.append(f'<text x="{px(e):.1f}" y="{oy+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{e} eV</text>')

    # Bottom Card: Hammer-Norskov d-Band Scale + Magpie Bridge
    b.append(svg_card(12, 270, 696, 186, "Hammer–Nørskov d-Band Scale & Bridge to Magpie CBFV", None, CORAL))
    metals = [("Ni", -1.35, CORAL), ("Pt", -2.25, NAVY), ("Cu", -2.70, NAVY_MID), ("Au", -3.55, MUTED)]
    b.append(f'<line x1="60" y1="354" x2="430" y2="354" stroke="{INK}" stroke-width="1.4"/>')
    for m, ed, col in metals:
        mx = 420 - ((-ed - 1.0) / 3.0) * 340
        ty = 376 if m == "Cu" else 338
        b.append(f'<circle cx="{mx:.1f}" cy="354" r="7" fill="{col}" stroke="{WHITE}" stroke-width="1.5"/>')
        b.append(f'<text x="{mx:.1f}" y="{ty}" text-anchor="middle" font-size="11.5" fill="{col}">{m} ({ed:.2f})</text>')
    b.append(f'<text x="245" y="398" text-anchor="middle" font-size="11" fill="{MUTED}">Higher ε_d (closer to EF) → Stronger adsorbate binding</text>')

    b.append(f'<rect x="460" y="324" width="228" height="114" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="574" y="350" text-anchor="middle" font-size="12" fill="{NAVY}">No DFT DOS Available?</text>')
    b.append(f'<text x="574" y="374" text-anchor="middle" font-size="11" fill="{INK}">Use Magpie CBFV (97×22)</text>')
    b.append(f'<text x="574" y="394" text-anchor="middle" font-size="11" fill="{INK}">d-valence, χ &amp; atomic radii</text>')
    b.append(f'<text x="574" y="420" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Next: 06c High-Throughput ML →</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 06B",
            "XRD, Thermodynamics & Electronic Structure",
            "Diffraction Fingerprints, 0 K Convex Hulls, Pourbaix Stability & Electronic Descriptors",
            "Companion Notebook: 06b_xrd_thermodynamics_and_electronic.ipynb",
            "在 06a 我们学会了用 Pymatgen 精确编码无限周期晶体和点缺陷；今天 06b 我们把这些晶胞投入实验表征与物理稳定性检验——从布拉格消光 XRD、0 K 凸包 Ehull、水系 Pourbaix 相图一路走到 d 带中心。",
            total
        ),
        roadmap_slide(
            "Lecture 06b Roadmap: Characterization to Electronic Genes",
            [
                ("PART 01", "Bragg & XRD", ["Bragg d_hkl & Scherrer size", "Tensile strain 2θ shift", "BCC / Diamond extinction", "TiO2 Anatase vs. Rutile"], NAVY),
                ("PART 02", "Convex Hull", ["Audit dirty AFLOW S8/Ta8", "0 K Ti–O Convex Hull", "Ehull stability metric", "Metastable 50–70 meV"], CORAL),
                ("PART 03", "Perovskite & Pourbaix", ["1,929 oxide perovskites", "Goldschmidt t vs. Bartel τ", "Nernst -0.0591 V/pH slope", "Zn–H2O Pourbaix map"], NAVY),
                ("PART 04", "DOS & Descriptors", ["Band gap Eg & g(EF)", "d-band center ε_d & W_d", "Ni / Pt / Cu / Au trend", "Bridge to Magpie (06c)"], CORAL),
            ],
            "GOAL",
            "Evaluate crystal candidates across diffraction fingerprints, 0 K/electrochemical stability, and electronic-structure descriptors.",
            "06b 学习路线分为四步：第一部分用布拉格定律、系统消光和谢乐公式看懂模拟 XRD；第二部分清洗 AFLOW 脏参考态并构建零开尔文凸包；第三部分检查钙钛矿容忍因子与水系 Pourbaix 耐蚀性；第四部分提取电子态密度与 d 带中心基因。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Powder XRD, Extinction & Phase ID",
            "Connecting 3D periodic lattices directly to experimental diffraction fingerprints",
            "Bragg's law · Scherrer D · Strain shift · Structure factor extinction · Anatase vs. Rutile",
            PARTS,
            "第一部分打通计算晶胞与实验表征的第一座桥梁：X 射线衍射 XRD。我们将看到晶格间距、纳米晶粒尺寸、晶格应变和空间群消光如何精确刻印在衍射峰上。",
            3, total
        ),
        split_slide(
            "Bragg's Law, Scherrer Size & Strain Peak Shift",
            fig_04_bragg_scherrer(),
            code_panel(
                "06b · Bragg d-Spacing & Scherrer Size",
                '''import numpy as np

lam = 1.5406  # Cu K-alpha wavelength (A)
two_theta = 25.32
theta = np.radians(two_theta / 2.0)

d_101 = lam / (2.0 * np.sin(theta))
print(f"Anatase (101) d = {d_101:.3f} A")

for fwhm in [0.15, 0.45]:
    beta = np.radians(fwhm)
    D = 0.9 * lam / (beta * np.cos(theta)) / 10.0
    print(f"FWHM={fwhm:.2f} deg -> D = {D:.1f} nm")''',
                '''Anatase (101) d = 3.515 A
FWHM=0.15 deg -> D = 54.3 nm
FWHM=0.45 deg -> D = 18.1 nm''',
                badge="CELL 01 / EX", accent=NAVY, font_size=12.0
            ),
            "PEAK DIAGNOSTICS",
            "Peak 2θ measures d_hkl (strain Δ2θ ≈ −2ε tan θ); FWHM measures size D, while broad-kernel smoothing (FWHM=2.50°) rescues 2% strain similarity (0.005 → 0.903).",
            "布拉格公式把衍射角直接映射成晶面间距 d，因此晶格受拉膨胀时衍射峰会系统性左移。实测反例表明，仅 +2% 晶格膨胀就会让窄峰（FWHM=0.25°）余弦相似度暴跌到 0.005（甚至低于锐钛矿的 0.009），改用 2.50° 宽核平滑即可恢复至 0.903。此外峰宽还携带尺寸信息：锐钛矿 101 峰半高宽从 0.15 度变宽到 0.45 度，意味着纳米晶粒从 54.3 纳米缩小到 18.1 纳米。",
            4, total
        ),
        split_slide(
            "Systematic Extinction & TiO2 Polymorph Fingerprints",
            fig_05_extinction_xrd(),
            code_panel(
                "06b · Simulated XRD with XRDCalculator",
                '''from pymatgen.analysis.diffraction.xrd import (
    XRDCalculator,
)

xrd = XRDCalculator(wavelength="CuKa")
pairs = [("Anatase", anatase), ("Rutile", rutile)]
for nm, s in pairs:
    pat = xrd.get_pattern(s)
    idx = np.argsort(pat.y)[::-1][:3]
    pks = [f"{pat.x[i]:.2f}({pat.y[i]:.0f})"
           for i in idx]
    print(f"{nm:7s}: " + " | ".join(pks))''',
                '''Anatase: 25.32(100) | 48.08(29) | 37.82(21)
Rutile : 27.46(100) | 54.36(58) | 36.11(46)''',
                badge="CELL 02", accent=CORAL, font_size=12.0
            ),
            "EXTINCTION & PHASE ID",
            "Structure factor interference extinguishes specific reflections (BCC Fe, Diamond Si 200, KCl isoelectronic 111 near-extinction I=0.6), while XRDCalculator separates polymorphs.",
            "并不是所有晶面都会出峰：体内附加原子的散射波相位相消会产生系统消光——体心立方铁只保留 h+k+l 为偶数的峰，金刚石硅完全没有 200 峰，而在 KCl 中由于 K+ 与 Cl- 同为 18 电子等电子体，(111) 峰也会发生近消光（强度仅 0.6）。用 XRDCalculator 一键模拟，锐钛矿 25.32 度主峰与金红石 27.46 度主峰一目了然。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Reference Cleaning & 0 K Convex Hull",
            "Why ΔHf < 0 is not enough, and how dirty elemental references break phase diagrams",
            "AFLOW S8 / Ta8 cleaning · Formation energy ΔHf · 0 K Convex Hull · Ehull <= 50–70 meV/atom",
            PARTS,
            "第二部分回答无机材料筛选中最核心的热力学问题：这颗电脑里拼出来的晶体能稳定存在吗？我们将先清洗 AFLOW 数据库里的污染参考态，再构建 0 K 凸包计算凸包上方能量 Ehull。",
            6, total
        ),
        split_slide(
            "Data Hygiene: Auditing Dirty AFLOW Elemental References",
            fig_07_aflow_ref_audit(),
            code_panel(
                "06b · Median Audit of Elemental References",
                '''import pandas as pd
fn = "data/energy_per_atom_aflow.csv"
df_en = pd.read_csv(fn)

for el in ["S", "Ta"]:
    pat = f"{el}\\d*"
    sub = df_en[df_en["formula"].str.fullmatch(pat)]
    med = sub["energy_per_atom"].median()
    d = (sub["energy_per_atom"] - med).abs()
    ref = sub[d <= 2]["energy_per_atom"].min()
    bad = sub[d > 2]
    outs = list(zip(bad["formula"],
                bad["energy_per_atom"].round(2)))
    print(f"{el:2s} ref={ref:.2f} | bad:", outs)''',
                '''S  ref=-4.11 | bad: [('S8', -23.56)]
Ta ref=-10.10 | bad: [('Ta8', 20.75)]''',
                badge="EX 06B-2", accent=CORAL, font_size=12.0
            ),
            "CLEAN CHEMICAL POTENTIALS",
            "One corrupted elemental reference (S8 = −23.56 or Ta8 = +20.75 eV/atom) poisons ΔHf for thousands of compounds—always audit μ_i first.",
            "计算形成能时，所有化合物都要减去单质参考态能量。我们在 AFLOW 数据集里揪出了两条脏记录：S8 被标成负 23.56 电子伏每原子，Ta8 被标成正 20.75！用中位数做 ±2 eV 过滤后再取洁净最小值，才能得到准确的 S (-4.11) 与 Ta (-10.10) 参考态，否则全库数千个硫化物和钽氧化物的稳定性都会被彻底算反。",
            7, total
        ),
        split_slide(
            "0 K Ti–O Convex Hull, Ehull & Decomposition Energy",
            fig_08_tio_convex_hull(),
            code_panel(
                "06b · 0 K PhaseDiagram & Ehull Query",
                '''from pymatgen.analysis.phase_diagram import (
    PhaseDiagram, PDEntry,
)
entries = [
    PDEntry(r.formula, r.energy_per_atom *
            Composition(r.formula).num_atoms)
    for r in tio_df.itertuples()]
pd_tio = PhaseDiagram(entries)
print("Ground states:", len(pd_tio.stable_entries))
for e in entries:
    eh = pd_tio.get_e_above_hull(e) * 1000
    if 5 < eh < 150:
        f = e.composition.reduced_formula
        print(f"{f:6s}: Ehull={eh:.1f} meV/at")''',
                '''Ground states: 8 (Ti..Ti4O7, TiO2, O2)
Ti5O9 : Ehull=  7.0 meV/at (Magneli phase)
Ti4O5 : Ehull=123.8 meV/at (decomposes)''',
                badge="CELL 04", accent=NAVY, font_size=12.0
            ),
            "CONVEX HULL STABILITY",
            "Negative ΔHf only beats pure elements; true 0 K stability requires sitting on the lower convex hull (Ehull = 0, or ≤ 50–70 meV/atom).",
            "很多同学误以为形成能小于零就能合成——错！哪怕形成能是负的，只要它落在更稳定两相的连线上方，照样会分解。零开尔文凸包下包络线上的 8 个基态 Ehull 等于零，而工程上通常把 50 到 70 毫电子伏每原子视作亚稳态可合成窗口。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "Perovskite Windows & Aqueous Pourbaix",
            "Statistical synthesis thresholds (N = 1,929) and pH-potential corrosion survival",
            "1,929 oxide perovskites · Goldschmidt t & Bartel τ · Nernst -0.0591 V/pH · Zn–H2O Pourbaix",
            PARTS,
            "第三部分把热力学推向真实化学环境与统计规律：一面用 1,929 个钙钛矿检验统计可合成窗口与几何容忍因子，一面用 Pourbaix 相图判断材料在水溶液与电极电位下会不会腐蚀溶解。",
            9, total
        ),
        split_slide(
            "Perovskite Ehull (N = 1,929) & Tolerance Factors (t, tau)",
            fig_10_perovskite_tolerance(),
            code_panel(
                "06b · Perovskite Window & Tolerance t",
                '''df_p = pd.read_csv("data/perovskite_stability.csv")
eh = df_p["e_above_hull_meV"]
n50 = int((eh <= 50).sum())
print(f"Med: {eh.median():.1f} meV | "
      f"<=50: {n50/len(eh):.1%} ({n50}/{len(eh)})")

def goldschmidt_t(rA, rB, rX=1.40):
    return (rA + rX) / (np.sqrt(2.0) * (rB + rX))

t_s = goldschmidt_t(1.44, 0.605)
t_b = goldschmidt_t(1.61, 0.605)
print(f"SrTiO3 t={t_s:.2f} | BaTiO3 t={t_b:.2f}")''',
                '''Med: 84.2 meV | <=50: 35.0% (676/1929)
SrTiO3 t=1.00 | BaTiO3 t=1.06''',
                badge="CELL 06A", accent=NAVY, font_size=12.0
            ),
            "GEOMETRIC & THERMO WINDOWS",
            "Across 1,929 oxides, 35.0% sit within Ehull ≤ 50 meV/atom; Goldschmidt t (0.8–1.0) and Bartel τ (< 4.18) pre-screen formability in microseconds.",
            "统计 1,929 个钙钛矿发现，仅 13.4% 严格落在凸包底线，但 35.0% 处于 50 毫电子伏可合成窗口。配合戈德施密特因子 t 与准确率 92% 的 Bartel 因子 tau，能在微秒内初筛钙钛矿成相能力。",
            10, total
        ),
        split_slide(
            "Aqueous Zn–H2O Pourbaix (pH–E) Phase Diagram",
            fig_11_pourbaix_znh2o(),
            code_panel(
                "06b · Querying Zn–H2O Pourbaix Stability",
                '''from pymatgen.analysis.pourbaix_diagram import (
    PourbaixDiagram,
)
pbx = PourbaixDiagram(pbx_entries, {"Zn": 1.0},
                      conc_dict={"Zn": 1e-6})
zno = [e for e in pbx_entries if "ZnO" in e.name][0]

pts = [(2.0, -0.1), (9.5, 0.2), (10.0, -1.35)]
for ph, u in pts:
    st = pbx.get_stable_entry(ph, u)
    dg = pbx.get_decomposition_energy(zno, ph, u)
    print(f"pH={ph:4.1f}, U={u:+.2f}V -> "
          f"{st.name:10s} dG={dg:.3f} eV/at")''',
                '''pH= 2.0, U=-0.10V -> Zn[2+]     dG=0.390 eV/at
pH= 9.5, U=+0.20V -> ZnO(s)     dG=0.000 eV/at
pH=10.0, U=-1.35V -> Zn(s)      dG=0.327 eV/at''',
                badge="EX 06B-4", accent=CORAL, font_size=12.0
            ),
            "ELECTROCHEMICAL REALITY",
            "Pourbaix diagrams couple 0 K DFT energies with pH (−0.0591 V/pH) and potential U to map immunity, passivation (ZnO), and dissolution.",
            "真空零开尔文凸包稳定，不代表放进水系电池电解液里不会化掉！Pourbaix 相图把 DFT 能量与能斯特方程的酸碱 pH、电极电位耦合起来：氧化锌只在中性到弱碱性 8.5 至 11.6 的钝化窗口稳定，一进强酸就溶解成锌离子，强负电位则被还原成金属锌。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "Electronic DOS & Physical Descriptors",
            "Extracting band gaps, Fermi DOS, and Hammer–Nørskov d-band centers",
            "TiO2 Eg=3.02 eV · Pd g(EF)=1.85 · d-band center ε_d · Hammer–Nørskov · Magpie bridge",
            PARTS,
            "最后一部分来到决定光、电、催化性能的电子结构基因库：怎么从态密度 DOS 曲线里直接提取带隙、费米面态密度和催化核心描述符 d 带中心，并搭起通往 06c 元素特征工程的桥梁。",
            12, total
        ),
        split_slide(
            "Electronic DOS: Eg, g(EF), d-Band Center & Magpie Bridge",
            fig_13_dos_descriptors(),
            code_panel(
                "06b · Numerical d-Band Center & DOS Audit",
                '''# Weighted first moment of d-band DOS: eps_d
metals = [("Ni", E_ni, d_ni), ("Pt", E_pt, d_pt),
          ("Cu", E_cu, d_cu), ("Au", E_au, d_au)]
for m, E, dos_d in metals:
    num = np.trapezoid(E * dos_d, E)
    den = np.trapezoid(dos_d, E)
    print(f"{m}: eps_d = {num / den:+.2f} eV")

print("TiO2: Eg=3.02 eV, g(EF)=0.00 (semicond)")
print("Pd  : g(EF)=1.85, eps_d=-2.07 eV, Wd=1.25")''',
                '''Ni: eps_d = -1.35 eV | Pt: eps_d = -2.25 eV
Cu: eps_d = -2.70 eV | Au: eps_d = -3.55 eV
TiO2: Eg=3.02 eV, g(EF)=0.00 (semicond)
Pd  : g(EF)=1.85, eps_d=-2.07 eV, Wd=1.25''',
                badge="CELL 06B / EX 5", accent=NAVY, font_size=12.0
            ),
            "ELECTRONIC GENES",
            "DOS yields Eg, g(EF), and d-band center ε_d (governing catalyst binding); when DFT DOS is missing, Magpie elemental properties step in (06c).",
            "用梯形积分计算 d 带态密度的一阶矩，就得到了大名鼎鼎的 d 带中心：镍负 1.35、铂负 2.25、铜负 2.70、金负 3.55 电子伏，越靠近费米能级，表面吸附越强，完美解释为什么金最惰性。而在缺乏 DFT 态密度时，下一节 06c 将用 Magpie 元素特征直接代劳。",
            13, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 06b",
            [
                ("01 · DIFFRACTION", "Bragg & Extinction", ["2d sinθ = nλ; shift Δ2θ=-2εtanθ", "Scherrer FWHM -> grain size D", "XRDCalculator separates TiO2"], NAVY),
                ("02 · THERMODYNAMICS", "Hull & Reference Audit", ["Audit dirty S8 / Ta8 refs first", "0 K Convex Hull (Ehull = 0)", "Synthesizable <= 50-70 meV"], CORAL),
                ("03 · ENVIRONMENT", "Perovskites & Pourbaix", ["35% perovskites <= 50 meV", "Goldschmidt t & Bartel τ", "Zn-H2O pH-U corrosion map"], NAVY),
                ("04 · ELECTRONIC", "DOS & d-Band Center", ["Eg & g(EF) separate metals", "ε_d = ∫E·n(E)dE / ∫n(E)dE", "Bridge to Magpie CBFV (06c)"], CORAL),
            ],
            "NEXT LECTURE · 06C",
            "06c_materials_screening_and_process_ml.ipynb — SMACT Rules, CBFV Extrapolation, NOMAD Polymorphs & Alloy Process ML",
            "PRACTICE",
            "Complete the BCC Fe / Diamond Si extinction, AFLOW cleaning, and Zn–H2O Pourbaix exercises before scaling up to HTVS in 06c.",
            "06b 教会了我们如何用 XRD、凸包、Pourbaix 与 DOS 体检单个或小批晶体。但如果面对上百万种未知化学式，或者走出理想单晶进入真实热加工车间，我们该怎么办？下一节 06c 揭晓答案！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "06b · XRD, Thermodynamics & Electronic Structure — AI for Materials Science",
        "Slide Overview · 06b XRD, Thermodynamics & Electronic Structure",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
