#!/usr/bin/env python3
"""Build 06c · Materials Screening & Process ML HTML Slide Deck (oe-course-slides style)."""
import sys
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
    (1, "01 · SMACT & CBFV"),
    (2, "02 · Validation & HTVS"),
    (3, "03 · Polymorph Geometry"),
    (4, "04 · Process & Pareto ML"),
]


# ── BESPOKE VECTOR FIGURES FOR 06C ───────────────────────────────────────────

def fig_04_smact_filter() -> str:
    b = []
    # Top Banner: Combinatorial Pool
    b.append(svg_card(12, 8, 696, 114, "Combinatorial Oxide Pool: A_a B_b O_c",
                      "9 cations × a,b in {1..3} × c in {1..5}  =  1,620 brute-force formulas", NAVY))
    b.append(f'<text x="360" y="96" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">e.g. Na1Mg1O2 · Mg1Ti1O3 · Al2Zr1O5 · Li1Fe1O2 · Ca1Ti1O3 ...</text>')

    # Two Converging Arrows down to Gate 1 & Gate 2
    b.append(f'<line x1="190" y1="122" x2="190" y2="140" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="530" y1="122" x2="530" y2="140" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    # Middle Left: Gate 1 Charge Neutrality
    b.append(svg_card(12, 144, 336, 170, "Gate 1 · Charge Neutrality",
                      "a·q_A + b·q_B + c·q_O = 0", NAVY))
    b.append(f'<rect x="30" y="214" width="300" height="36" rx="6" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="180" y="237" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Mg²⁺Ti⁴⁺O²⁻₃: +2+4−6 = 0 ✓</text>')
    b.append(f'<rect x="30" y="260" width="300" height="36" rx="6" fill="{CORAL_TINT}" fill-opacity="0.52" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="180" y="283" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Na⁺Mg²⁺O²⁻₂: +1+2−4 = −1 ✗</text>')

    # Middle Right: Gate 2 Pauling Electronegativity
    b.append(svg_card(372, 144, 336, 170, "Gate 2 · Pauling Electronegativity",
                      "χ_anion &gt; χ_cation (ionic electron transfer)", CORAL))
    b.append(f'<rect x="390" y="214" width="300" height="36" rx="6" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="540" y="237" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">χ(O)=3.44 &gt; Mg(1.31), Ti(1.54) ✓</text>')
    b.append(f'<rect x="390" y="260" width="300" height="36" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="540" y="283" text-anchor="middle" font-size="11.5" fill="{MUTED}">Rejects inverted anion/cation pairs</text>')

    # Converging arrows to Bottom Result Bar
    b.append(f'<line x1="190" y1="314" x2="260" y2="334" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="530" y1="314" x2="460" y2="334" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    # Bottom Result Card
    b.append(svg_card(12, 338, 696, 118, "SMACT Chemical Filter Output (&lt; 5 ms in Pure Python)", None, CORAL))
    b.append(f'<rect x="34" y="392" width="320" height="48" rx="7" fill="{CORAL_TINT}" fill-opacity="0.52" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="194" y="421" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{CORAL}">90.6% Pruned (1,467 unphysical)</text>')
    b.append(f'<rect x="370" y="392" width="316" height="48" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="528" y="421" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{NAVY}">153 Valid Candidates Retained ✓</text>')
    return svg_wrap("\n".join(b))


def fig_05_cbfv_twostage() -> str:
    b = []
    # Top Card: CBFV Vectorization
    b.append(svg_card(12, 8, 696, 232, "Magpie Composition-Based Feature Vector (CBFV)",
                      "Maps any variable-length formula into a fixed-length vector without 3D coordinates", NAVY))

    # Left: Formula -> Mole fractions
    b.append(f'<rect x="28" y="84" width="144" height="132" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="100" y="112" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">Al₂O₃</text>')
    b.append(f'<text x="100" y="138" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">w = [0.40, 0.60]</text>')
    b.append(f'<text x="100" y="164" text-anchor="middle" font-size="11" fill="{MUTED}">Element fractions</text>')
    b.append(f'<text x="100" y="186" text-anchor="middle" font-size="11" fill="{MUTED}">sum(w) = 1.0</text>')

    b.append(f'<line x1="176" y1="150" x2="212" y2="150" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    # Center: Elemental Property Table
    b.append(f'<rect x="218" y="84" width="194" height="132" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="315" y="108" text-anchor="middle" font-size="12" fill="{NAVY}">Magpie Table (97 × 22)</text>')
    b.append(f'<text x="315" y="132" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">Z · r_cov · χ · N_val</text>')
    b.append(f'<text x="315" y="152" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">T_melt · d_elec · M</text>')
    b.append(f'<text x="315" y="182" text-anchor="middle" font-size="11" fill="{MUTED}">P matrix: (n_el × 22)</text>')

    b.append(f'<line x1="416" y1="150" x2="452" y2="150" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    # Right: Weighted Aggregations
    b.append(f'<rect x="458" y="84" width="230" height="132" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="573" y="108" text-anchor="middle" font-size="12" fill="{CORAL}">110-D (22 × 5 stats)</text>')
    b.append(f'<text x="573" y="132" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">mean    = w @ P</text>')
    b.append(f'<text x="573" y="152" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">avg_dev = w @ |P − μ|</text>')
    b.append(f'<text x="573" y="172" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">min, max, range</text>')
    b.append(f'<text x="573" y="198" text-anchor="middle" font-size="11" fill="{NAVY}">X_110: (4000, 110)</text>')

    # Bottom Card: Two-Stage Band-Gap Modeling on AFLOW
    b.append(svg_card(12, 256, 696, 200, "Why Two-Stage Band-Gap Modeling on AFLOW (N = 27,767)?",
                      "49.3% of 4,000 sample (49.5% full) are metals—mixing them smears Eg!", CORAL))

    # Stacked horizontal bar
    b.append(f'<rect x="44" y="328" width="312" height="36" rx="4" fill="{NAVY}" fill-opacity="0.82"/>')
    b.append(f'<text x="200" y="351" text-anchor="middle" font-size="12" fill="{WHITE}">49.5% Metals (Eg ≤ 0.05 eV)</text>')
    b.append(f'<rect x="358" y="328" width="318" height="36" rx="4" fill="{CORAL}" fill-opacity="0.82"/>')
    b.append(f'<text x="517" y="351" text-anchor="middle" font-size="12" fill="{WHITE}">50.5% Non-Metals (14,012 crystals)</text>')

    # Pipeline boxes
    b.append(f'<rect x="44" y="384" width="280" height="52" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="184" y="406" text-anchor="middle" font-size="11.5" fill="{NAVY}">Stage 1 · RF Metal Classifier</text>')
    b.append(f'<text x="184" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">ROC-AUC = 0.961 · F1 = 0.899</text>')

    b.append(f'<line x1="328" y1="410" x2="388" y2="410" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')

    b.append(f'<rect x="396" y="384" width="280" height="52" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="536" y="406" text-anchor="middle" font-size="11.5" fill="{CORAL}">Stage 2 · Eg Regressor</text>')
    b.append(f'<text x="536" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Train on Eg &gt; 0.05 eV semiconductors only</text>')
    return svg_wrap("\n".join(b))


def fig_07_extrapolation_cliff() -> str:
    b = []
    # Left Card: Random 80/20 Split
    b.append(svg_card(12, 8, 332, 448, "Random 80/20 Split (Interpolation)",
                      "Near-identical stoichiometries leak across folds", NAVY))
    b.append(f'<rect x="34" y="84" width="288" height="126" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="178" y="108" text-anchor="middle" font-size="12" fill="{NAVY}">Train &amp; Test Mix Siblings</text>')
    b.append(f'<text x="178" y="136" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Train: CaTiO3, LiFeO2, MgO</text>')
    b.append(f'<text x="178" y="160" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Test : SrTiO3, Li0.98Fe1.02O2</text>')
    b.append(f'<text x="178" y="188" text-anchor="middle" font-size="11" fill="{MUTED}">Easy interpolation between neighbors</text>')

    # R2 Bar (0.725)
    b.append(f'<text x="178" y="252" text-anchor="middle" font-size="13" fill="{NAVY}">Test R² = 0.725 (110-D)</text>')
    b.append(f'<rect x="54" y="268" width="248" height="28" rx="6" fill="{BORDER}" fill-opacity="0.35"/>')
    b.append(f'<rect x="54" y="268" width="180" height="28" rx="6" fill="{NAVY}"/>')

    b.append(f'<rect x="54" y="324" width="248" height="58" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="178" y="350" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{INK}">MAE = 0.641 eV</text>')
    b.append(f'<text x="178" y="370" text-anchor="middle" font-size="11" fill="{MUTED}">Looks deceptively usable!</text>')

    b.append(f'<text x="178" y="424" text-anchor="middle" font-size="11.5" fill="{NAVY}">Inorganic analog of random SMILES split</text>')

    # Right Card: Leave-Fluorides-Out
    b.append(svg_card(376, 8, 332, 448, "Leave-Fluorides-Out (n = 218)",
                      "All F-containing crystals held out as Test set", CORAL))
    b.append(f'<rect x="398" y="84" width="288" height="126" rx="8" fill="{CORAL_TINT}" fill-opacity="0.48" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="542" y="108" text-anchor="middle" font-size="12" fill="{CORAL}">Strict Chemical-Group Wall</text>')
    b.append(f'<text x="542" y="136" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Train (~has_F): Oxides, Sulfides</text>')
    b.append(f'<text x="542" y="160" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Test  ( has_F): ALL Fluorides</text>')
    b.append(f'<text x="542" y="188" text-anchor="middle" font-size="11" fill="{MUTED}">Extreme χ(F)=3.98 lies out-of-domain</text>')

    # R2 Bar (0.294)
    b.append(f'<text x="542" y="252" text-anchor="middle" font-size="13" fill="{CORAL}">Test R² = 0.294 (−59.4%!)</text>')
    b.append(f'<rect x="418" y="268" width="248" height="28" rx="6" fill="{BORDER}" fill-opacity="0.35"/>')
    b.append(f'<rect x="418" y="268" width="73" height="28" rx="6" fill="{CORAL}"/>')

    b.append(f'<rect x="418" y="324" width="248" height="58" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="542" y="350" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{CORAL}">MAE = 1.178 eV</text>')
    b.append(f'<text x="542" y="370" text-anchor="middle" font-size="11" fill="{MUTED}">Random Forest cannot extrapolate χ</text>')

    b.append(f'<text x="542" y="424" text-anchor="middle" font-size="11.5" fill="{CORAL}">Always test discovery with Group CV</text>')

    # Center bridge arrow
    b.append(f'<line x1="342" y1="282" x2="376" y2="282" stroke="{CORAL}" stroke-width="2.2" marker-end="url(#aCoral)"/>')
    return svg_wrap("\n".join(b))


def fig_08_htvs_funnel() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Multi-Stage HTVS Funnel & PBE Gap Sanity Calibration",
                      "Put millisecond rules on top; save expensive DFT Ehull & lab synthesis for the bottom", NAVY))

    stages = [
        ("Stage 0 · Full AFLOW Pool (bg + E_f)", "27,767 crystals (raw combinatorial pool)", 620, NAVY),
        ("Stage 1 · Non-Toxic &amp; ≤ 3 Elements", "18,137 non-toxic → 12,770 binary/ternary", 500, NAVY_MID),
        ("Stage 2 · Thermodynamic Proxy (E_f &lt; −0.2 eV/at)", "10,506 energetically favorable candidates", 390, CORAL),
        ("Stage 3 · Calibrated PBE PV [0.5, 1.2] eV", "841 hits (captures Si, CdTe, Cu2O!)", 310, CORAL),
    ]
    for i, (title, sub, w, col) in enumerate(stages):
        y = 82 + i * 74
        x = 360 - w / 2
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{w}" height="52" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.5"/>')
        b.append(f'<text x="360" y="{y+21}" text-anchor="middle" font-size="12" fill="{col}">{title}</text>')
        b.append(f'<text x="360" y="{y+40}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">{sub}</text>')
        if i < 3:
            b.append(f'<line x1="360" y1="{y+52}" x2="360" y2="{y+72}" stroke="{col}" stroke-width="1.5" marker-end="url(#aSlate)"/>')

    # Bottom PBE calibration warning strip
    b.append(f'<rect x="44" y="382" width="632" height="54" rx="8" fill="{CORAL_TINT}" fill-opacity="0.52" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="360" y="405" text-anchor="middle" font-size="12" fill="{CORAL}">PBE Sanity Calibration: Avoid Naive [1.1, 1.6] eV</text>')
    b.append(f'<text x="360" y="425" text-anchor="middle" font-size="11" fill="{INK}">Naive [1.1, 1.6] eV (679 hits) misses Si/CdTe/Cu2O; PBE [0.5, 1.2] eV gives 841 hits!</text>')
    return svg_wrap("\n".join(b))


def fig_10_nomad_g2() -> str:
    b = []
    # Top Card: NOMAD (Al,Ga,In)2O3 Benchmark
    b.append(svg_card(12, 8, 696, 218, "NOMAD (Al,Ga,In)2O3 Polymorphs (N = 2,400 · 6 Space Groups)",
                      "Adding cell geometry & spacegroup cuts formation-energy MAE in half!", NAVY))

    metrics = [
        ("Formation Energy R²", "Comp only: 0.431", 0.431, "+Struct: 0.784", 0.784, 86),
        ("Band Gap (eV) R²",    "Comp only: 0.844", 0.844, "+Struct: 0.935", 0.935, 152),
    ]
    for title, l1, v1, l2, v2, y in metrics:
        b.append(f'<text x="34" y="{y+16}" font-size="12" fill="{INK}">{title}</text>')
        # Comp only bar
        b.append(f'<rect x="210" y="{y}" width="{v1*260:.1f}" height="18" rx="4" fill="{CORAL}" fill-opacity="0.82"/>')
        b.append(f'<text x="{218+v1*260:.1f}" y="{y+13}" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">{l1}</text>')
        # Comp + Struct bar
        b.append(f'<rect x="210" y="{y+24}" width="{v2*260:.1f}" height="18" rx="4" fill="{NAVY}" fill-opacity="0.88"/>')
        b.append(f'<text x="{218+v2*260:.1f}" y="{y+37}" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">{l2}</text>')

    b.append(f'<text x="360" y="212" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">ΔEf MAE: 58.2→28.6 meV/at (≈k_B T) · Eg: 0.27→0.15 eV · G² err=2.66e-15</text>')

    # Bottom Card: Representation Ladder -> G^2
    b.append(svg_card(12, 242, 696, 214, "Crystal Representation Ladder → Behler–Parrinello G²",
                      "From polymorph-blind formulas to supercell-invariant local radial shells", CORAL))

    steps = [
        ("1 · Composition", "CBFV (w @ P)", "Blind to diamond vs. graphite", CORAL),
        ("2 · Cell Geometry", "a,b,c,α,β,γ, V/N, SG", "Breaks polymorph tie; cell-dependent", NAVY_MID),
        ("3 · Radial G²(i)", "Σ exp(−η(r−R_s)²) f_c", "1×1×1 == 2×2×2 supercell invariant!", NAVY),
    ]
    for i, (hd, eq, sub, col) in enumerate(steps):
        x = 28 + i * 228
        b.append(f'<rect x="{x}" y="312" width="208" height="122" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+104}" y="336" text-anchor="middle" font-size="12.5" fill="{col}">{hd}</text>')
        b.append(f'<line x1="{x+14}" y1="346" x2="{x+194}" y2="346" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="{x+104}" y="374" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{eq}</text>')
        b.append(f'<text x="{x+104}" y="408" text-anchor="middle" font-size="10.5" fill="{MUTED}">{sub}</text>')
        if i < 2:
            b.append(f'<line x1="{x+208}" y1="373" x2="{x+226}" y2="373" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    return svg_wrap("\n".join(b))


def fig_12_process_history() -> str:
    b = []
    # Top Card: 4-D Comp vs 9-D Comp + Process
    b.append(svg_card(12, 8, 696, 174, "Materials Have a Memory: Al Alloy Yield Strength (N = 360)",
                      "6 grades (AA2024–AA7075): missing heat-treatment history turns physics into noise!", NAVY))

    b.append(f'<text x="196" y="96" text-anchor="end" font-size="12" fill="{CORAL}">4-D Comp Only (Mg,Si,Cu,Zn)</text>')
    b.append(f'<rect x="208" y="80" width="280" height="22" rx="4" fill="{BORDER}" fill-opacity="0.35"/>')
    b.append(f'<rect x="208" y="80" width="6" height="22" rx="2" fill="{CORAL}"/>')
    b.append(f'<text x="498" y="96" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">R²=0.003 | MAE=72.3 MPa</text>')

    b.append(f'<text x="196" y="138" text-anchor="end" font-size="12" fill="{NAVY}">9-D Comp + 5-D Process</text>')
    b.append(f'<rect x="208" y="122" width="280" height="22" rx="4" fill="{BORDER}" fill-opacity="0.35"/>')
    b.append(f'<rect x="208" y="122" width="249" height="22" rx="4" fill="{NAVY}"/>')
    b.append(f'<text x="498" y="138" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">R²=0.889 | MAE=22.6 MPa</text>')

    b.append(f'<text x="360" y="168" text-anchor="middle" font-size="11" fill="{MUTED}">5-D process: T_sol, quench_rate, T_age, t_age, cold_work_pct</text>')

    # Bottom Card: Learned AA7075 @ 120 C Aging Curve
    b.append(svg_card(12, 198, 696, 258, "Learned AA7075 Aging Curve at 120 °C: T6 Peak & Over-Aging",
                      "HGBDT automatically recovers precipitate-hardening peak (12 h) & coarsening drop", CORAL))

    ox, oy, pw, ph = 86, 408, 574, 140
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')

    pts_data = [(0.5, 346.5), (2.0, 579.7), (6.0, 629.9), (12.0, 634.4), (24.0, 517.2), (48.0, 505.7)]
    def px(i): return ox + 36 + i * 100
    def py(ys): return oy - ((ys - 300.0) / 380.0) * ph

    for ys_tick in [350, 450, 550, 650]:
        yt = py(ys_tick)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-8}" y="{yt+4:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{ys_tick}</text>')

    poly = " ".join(f"{px(i):.1f},{py(ys):.1f}" for i, (_, ys) in enumerate(pts_data))
    b.append(f'<polyline points="{poly}" fill="none" stroke="{NAVY}" stroke-width="2.4"/>')
    for i, (t_h, ys) in enumerate(pts_data):
        cx, cy = px(i), py(ys)
        is_peak = (t_h == 12.0)
        col = CORAL if is_peak else NAVY
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{7 if is_peak else 5}" fill="{col}" stroke="{WHITE}" stroke-width="1.8"/>')
        b.append(f'<text x="{cx:.1f}" y="{oy+16}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{t_h}h</text>')
        lbl = f"{ys:.1f} (T6)" if is_peak else f"{ys:.1f}"
        b.append(f'<text x="{cx:.1f}" y="{cy-11:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')

    b.append(f'<text x="{ox+pw/2}" y="444" text-anchor="middle" font-size="11.5" fill="{INK}">Aging time at 120 °C  →  Under-aged → T6 Peak (634.4 MPa) → Over-aged softening</text>')
    return svg_wrap("\n".join(b))


def fig_13_pareto_alloys() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Multi-Objective Pareto Frontier: Strength vs. Ductility (N = 360)",
                      "29 non-dominated recipes expose optimal trade-offs across AA6063, AA6061, AA7050 & AA7075", NAVY))

    ox, oy, pw, ph = 84, 388, 586, 286
    def px(ys): return ox + ((ys - 140.0) / 540.0) * pw
    def py(el): return oy - ((el - 4.0) / 23.0) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for ys in [200, 300, 400, 500, 600]:
        b.append(f'<text x="{px(ys):.1f}" y="{oy+18}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{ys}</text>')
    for el in [5, 10, 15, 20, 25]:
        yt = py(el)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-8}" y="{yt+4:.1f}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{el}%</text>')

    # Deterministic background cloud representing dominated alloys below the frontier
    rng = np.random.default_rng(12)
    for _ in range(135):
        ys = rng.uniform(165, 635)
        max_el = 25.0 - 0.036 * (ys - 165.0)
        el = rng.uniform(6.0, max(6.5, max_el - 1.5))
        b.append(f'<circle cx="{px(ys):.1f}" cy="{py(el):.1f}" r="3.2" fill="{NAVY_MID}" fill-opacity="0.28"/>')

    # Verified 10 sampled Pareto frontier coordinates (sorted by YS)
    pf_pts = [
        (170.3, 24.9, "AA6063 (170, 24.9%)"),
        (212.5, 22.6, ""),
        (295.9, 21.0, "AA6061 (296, 21.0%)"),
        (325.1, 19.5, ""),
        (400.4, 18.8, "AA7050 (400, 18.8%)"),
        (438.3, 16.0, ""),
        (509.5, 13.9, ""),
        (573.9, 12.7, "AA7075 (574, 12.7%)"),
        (629.5,  9.3, ""),
        (650.0,  7.2, "AA7075 (650, 7.2%)"),
    ]
    poly = " ".join(f"{px(y):.1f},{py(e):.1f}" for y, e, _ in pf_pts)
    b.append(f'<polyline points="{poly}" fill="none" stroke="{CORAL}" stroke-width="2.4"/>')
    for y, e, lbl in pf_pts:
        cx, cy = px(y), py(e)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.6"/>')
        if lbl:
            if y > 640:
                b.append(f'<text x="{cx-10:.1f}" y="{cy+28:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{lbl}</text>')
            else:
                b.append(f'<text x="{cx+10:.1f}" y="{cy-10:.1f}" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{lbl}</text>')

    b.append(f'<rect x="112" y="294" width="218" height="58" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="221" y="317" text-anchor="middle" font-size="11.5" fill="{MUTED}">Dominated Region (331 / 360)</text>')
    b.append(f'<text x="221" y="337" text-anchor="middle" font-size="10.5" fill="{MUTED}">Beaten on BOTH YS &amp; elongation</text>')

    b.append(f'<text x="{ox+pw/2}" y="432" text-anchor="middle" font-size="12" fill="{INK}">Yield Strength (MPa)</text>')
    b.append(f'<text x="34" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 34 {oy-ph/2})">Elongation (%)</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 06C",
            "Materials Screening & Process ML",
            "SMACT Chemical Rules, CBFV Extrapolation, Polymorph Geometry & Alloy Process History",
            "Companion Notebook: 06c_materials_screening_and_process_ml.ipynb",
            "欢迎来到第六讲最后一节 06c。前两节我们掌握了晶体编码与热力学稳定判据；本节我们将串联 SMACT 化学过滤、Magpie 组成特征外推陷阱、NOMAD 多晶型几何感知以及真实铝合金热机械工艺建模，打通从百万化学空间到车间工程材料的链路。",
            total
        ),
        roadmap_slide(
            "Lecture 06c Roadmap: From Combinatorial Space to Real Alloys",
            [
                ("PART 01", "SMACT & CBFV", ["Charge neutrality Σnᵢqᵢ = 0", "Pauling χ_anion > χ_cation", "110-D Magpie CBFV (22×5)", "2-stage AFLOW Eg split"], NAVY),
                ("PART 02", "Validation & HTVS", ["Random split illusion", "Leave-F-out extrapolation", "Multi-stage HTVS funnel", "PBE [0.5, 1.2] eV window"], CORAL),
                ("PART 03", "Polymorph Geometry", ["Composition blind spot", "NOMAD (Al,Ga,In)2O3 cell", "Vol/atom + SG one-hot", "Radial G² bridge to GNNs"], NAVY),
                ("PART 04", "Process & Pareto", ["4-D comp vs 9-D process", "SHAP & GroupKFold alloy CV", "AA7075 T6 aging peak", "Strength-ductility Pareto"], CORAL),
            ],
            "GOAL",
            "Match representation to physics—from fast composition screening to structure-aware and process-history models.",
            "06c 分四步走：第一部分用 SMACT 与 110 维 Magpie 特征表示化学式；第二部分用留出含氟化合物揭穿随机划分虚高并做 PBE 校准筛选；第三部分用 NOMAD 晶胞几何与径向对称函数攻克多晶型盲区；第四部分融入铝合金工艺历史，做 SHAP 归因、GroupKFold 审计与强韧帕累托权衡。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Chemical Heuristics & Composition Featurization",
            "Pruning impossible stoichiometries with SMACT before encoding formulas via Magpie CBFV",
            "A_a B_b O_c neutrality · Pauling electronegativity · Weighted elemental statistics · Two-stage AFLOW Eg",
            PARTS,
            "第一部分解决晶体三维结构未知时的两个前置难题：如何在跑 DFT 前一秒钟淘汰九成伪化学式？又如何把长度不一的化学式转换成定长的机器学习特征向量？",
            3, total
        ),
        split_slide(
            "SMACT Gate: Charge Neutrality & Electronegativity",
            fig_04_smact_filter(),
            code_panel(
                "06c · SMACT Filter via pymatgen Element",
                '''from pymatgen.core import Element
def smact_ok(els, st, check_en=True):
    es = [Element(s) for s in els]
    xs = [e.X for e in es]
    oxs = [e.common_oxidation_states for e in es]
    for ox in itertools.product(*oxs):
        if sum(n * q for n, q in zip(st, ox)) != 0:
            continue
        if not check_en or all(xs[i] > xs[j]
            for i in range(3) for j in range(3)
            if ox[i] < 0 < ox[j]): return True
    return False
# 9 cations, a,b in 1..3, c in 1..5 -> 1,620
print(f"{tot:,d} -> neutral {n_q} -> "
      f"valid {n_v} (cut {1-n_v/tot:.1%})")''',
                '''1,620 -> neutral 153 -> valid 153 (cut 90.6%)''',
                badge="CELL 07", accent=NAVY, font_size=12.0
            ),
            "SMACT PRIOR",
            "Checking pymatgen common_oxidation_states and Pauling electronegativity cuts 90.6% of unphysical formulas (1,467 of 1,620) in milliseconds.",
            "面对上千乃至百万级元素组合，第一道防线不需要深度学习，而是化学常识。直接调用 pymatgen Element 的常见氧化态和鲍林电负性做双重过滤，不到五毫秒就砍掉了 1,620 个组合中的 1,467 个（剔除率 90.6%），精准保留 153 个电中性且电负性合理的候选配方。",
            4, total
        ),
        split_slide(
            "Magpie 110-D CBFV & Two-Stage Band-Gap Modeling",
            fig_05_cbfv_twostage(),
            code_panel(
                "06c · 110-D Magpie CBFV & Metal Classifier",
                '''mag = pd.read_csv(
    "data/magpie_element_properties.csv"
).set_index("element")
bg = pd.read_csv("data/bandgap_aflow.csv").dropna()
sub = bg.sample(4000, random_state=42)
def cbfv_110(f):
    d = parse_f(f)
    els = [e for e in d if e in mag.index]
    w = np.array([d[e] for e in els], float)
    w /= w.sum(); P = mag.loc[els].values; mu = w@P
    dev = w @ np.abs(P - mu)
    mn, mx = P.min(0), P.max(0)
    return np.r_[mu, dev, mn, mx, mx - mn]
X = np.vstack([cbfv_110(f) for f in sub["formula"]])
m_pct = (sub["band_gap"] <= 1e-3).mean()
print(f"X_110: {X.shape} | Metals: {m_pct:.1%}")''',
                '''X_110: (4000, 110) | Metals: 49.3%
Stage 1 Metal RF: ROC-AUC=0.961, F1=0.899''',
                badge="CELL 10–12", accent=CORAL, font_size=12.0
            ),
            "110-D CBFV & ZERO-INFLATION",
            "22 elemental properties × 5 stats give a 110-D CBFV; Stage 1 RF separates metals (ROC-AUC 0.961, F1 0.899) before Eg regression.",
            "完整版 Magpie CBFV 对 22 种元素物理化学属性计算均值、平均绝对偏差、最小值、最大值与极差，得到 110 维定长向量。在随机抽取的 4,000 条样本中金属占比高达 49.3%，因此第一阶段先用随机森林做金属二分类（ROC-AUC 0.961、F1 0.899），第二阶段再专门回归非金属带隙。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Honest Validation & Multi-Stage Screening",
            "Exposing random-split leakage with Leave-Group-Out CV and chaining filters into an HTVS funnel",
            "Random split vs. Leave-F-out · Extrapolation cliff · PBE gap sanity calibration · Multi-stage funnel",
            PARTS,
            "第二部分直击材料机器学习最容易自欺欺人的评估误区：随机划分与跨化学族外推到底差多少？又该如何把廉价规则与 DFT 串成靠谱的多级高通量漏斗？",
            6, total
        ),
        split_slide(
            "The Extrapolation Cliff: Random Split vs. Leave-F-Out",
            fig_07_extrapolation_cliff(),
            code_panel(
                "06c · Random Split vs. Leave-F-Out Audit",
                '''# 1. Random 80/20 split (interpolation)
X_tr, X_te, y_tr, y_te = train_test_split(
    X_nm, y_nm, test_size=0.2, random_state=42)
rf1 = RandomForestRegressor(120, random_state=42)
p_rnd = rf1.fit(X_tr, y_tr).predict(X_te)

# 2. Leave-One-Element-Out: hold out ALL F (n=218)
rf2 = RandomForestRegressor(120, random_state=42)
rf2.fit(X_nm[~has_F], y_nm[~has_F])
p_ext = rf2.predict(X_nm[has_F])

r2_r = r2_score(y_te, p_rnd)
mae_r = mean_absolute_error(y_te, p_rnd)
r2_e = r2_score(y_nm[has_F], p_ext)
mae_e = mean_absolute_error(y_nm[has_F], p_ext)
print(f"Random: R2={r2_r:.3f}, MAE={mae_r:.3f} eV")
print(f"No-F  : R2={r2_e:.3f}, MAE={mae_e:.3f} eV")''',
                '''Random: R2=0.725, MAE=0.641 eV
No-F  : R2=0.294, MAE=1.178 eV  (-59.4%)''',
                badge="CELL 14", accent=CORAL, font_size=12.0
            ),
            "HONEST SPLITS",
            "Random splits measure interpolation between near-identical compositions; always audit discovery models with Leave-One-Group-Out splits.",
            "在 110 维非金属特征上，随机切分能拿到 0.725 的 R 方（MAE 0.641 eV），但一旦把全部 218 个含氟化合物留作测试集，R 方骤降 59.4% 至 0.294，MAE 飙升到 1.178 eV。极端电负性 χ(F)=3.98 超出训练集分布域，树模型无法外推。",
            7, total
        ),
        split_slide(
            "Multi-Stage HTVS Funnel & PBE Gap Calibration",
            fig_08_htvs_funnel(),
            code_panel(
                "06c · AFLOW HTVS Filter + PBE Sanity",
                '''df = bg.merge(ea[["formula", "E_f"]], on="formula")
s1 = df[df["els"].map(lambda e: not (e & TOXIC))]
s2 = s1[s1["n_el"] <= 3]
s3 = s2[s2["E_f"] < -0.2]

g = s3["band_gap"]
naive = s3[(g >= 1.1) & (g <= 1.6)]  # misses Si
pbe_w = s3[(g >= 0.5) & (g <= 1.2)]  # PBE bias
print(f"All:{len(df):,d}->NT:{len(s1):,d}"
      f"->3el:{len(s2):,d}->Ef:{len(s3):,d}")
print(f"Naive [1.1,1.6]: {len(naive)} | "
      f"PBE [0.5,1.2]: {len(pbe_w)} hits")''',
                '''All:27,767->NT:18,137->3el:12,770->Ef:10,506
Naive [1.1,1.6]: 679 | PBE [0.5,1.2]: 841 hits''',
                badge="CELL 18", accent=NAVY, font_size=12.0
            ),
            "COST-LAYERED FUNNEL",
            "Put millisecond rules at the top and calibrate for PBE underestimation: [0.5, 1.2] eV captures 841 hits including Si/CdTe/Cu2O.",
            "高通量筛选漏斗遵循低成本优先原则：从 27,767 条全库出发，经无毒过滤（18,137）、三元及以下（12,770）与形成能 Ef<-0.2（10,506）。由于 PBE 低估带隙 30%-50%，朴素 [1.1, 1.6] eV（679 命中）会漏掉 Si、CdTe 与 Cu2O，校准到 [0.5, 1.2] eV 可成功捕获 841 个候选。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "Polymorph Blindness & 3D Crystal Geometry",
            "Why pure stoichiometry fails on polymorphs—and how cell geometry & radial G² fingerprints break the ceiling",
            "Graphite vs. Diamond · NOMAD (Al,Ga,In)2O3 · Lattice & spacegroup · Behler–Parrinello G²",
            PARTS,
            "第三部分直指纯组成特征的另一大死穴：面对化学式完全相同的多晶型，纯成分模型彻底脸盲。我们看如何引入三维晶胞几何与径向对称函数打破精度天花板。",
            9, total
        ),
        split_slide(
            "NOMAD (Al,Ga,In)2O3: Cell Geometry & Radial G²",
            fig_10_nomad_g2(),
            code_panel(
                "06c · NOMAD Geometry & G² Invariance",
                '''df = pd.read_csv("data/tco_algaino_nomad.csv")
sg_oh = pd.get_dummies(df["spacegroup"], prefix="sg")
fc = ["percent_atom_al", "percent_atom_ga",
      "percent_atom_in"]
lat = [f"lattice_vector_{i}_ang" for i in (1, 2, 3)]
ang = [f"lattice_angle_{k}_degree"
       for k in ("alpha", "beta", "gamma")]
cols_g = fc + ["number_of_total_atoms",
               "vol_per_atom"]
X_s = pd.concat([df[cols_g + lat + ang], sg_oh],
                axis=1)
# Behler-Parrinello G^2(i) supercell invariance:
g2_u = bp_g2_atom(sto, ti_1)
g2_s = bp_g2_atom(sto * (2, 2, 2), ti_2)
err = np.max(np.abs(g2_u - g2_s))
print(f"G2 1x1x1 vs 2x2x2 max err = {err:.2e}")''',
                '''Ef: Comp 0.431 (58.2) -> +Struct 0.784 (28.6 meV/at)
Eg: Comp 0.844 (0.27) -> +Struct 0.935 (0.15 eV)
G2 1x1x1 vs 2x2x2 max err = 2.66e-15''',
                badge="CELL 21–24", accent=NAVY, font_size=12.0
            ),
            "GEOMETRY & INVARIANCE",
            "Adding unit-cell geometry + spacegroup one-hot halves ΔEf MAE to 28.6 meV/at (~k_BT); radial G² gives machine-zero supercell invariance (2.66e-15).",
            "在 2,400 个铝镓铟氧化物多晶型上，仅靠成分预测形成能 R 方只有 0.431（MAE 58.2 meV/at）；加入单原子体积、完整 6 维晶格参数与空间群独热编码后，R 方跃升至 0.784、MAE 腰斩至 28.6 meV/at（逼近室温热涨落 26 meV），带隙 R 方从 0.844（0.27 eV）升至 0.935（0.15 eV）；Behler–Parrinello G² 在 1×1×1 与 2×2×2 超胞间最大误差仅 2.66e-15（机器精度级为零）。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "Process History & Multi-Objective Alloy ML",
            "Crossing the ideal-crystal gap: coupling composition with thermomechanical processing and Pareto ranking",
            "al_alloy_processing.csv · 4-D vs 9-D HGBDT · AA7075 T6 aging peak · Strength-ductility Pareto",
            PARTS,
            "第四部分离开理想单晶的 DFT 世界，走进真实工厂车间。材料是有记忆的，工艺历史决定最终力学性能，我们还将用多目标帕累托前沿平衡强韧性权衡。",
            11, total
        ),
        split_slide(
            "Materials Have a Memory: Comp vs. Process History",
            fig_12_process_history(),
            code_panel(
                "06c · Composition vs. 9-D Process HGBDT",
                '''d = pd.read_csv("data/al_alloy_processing.csv")
comp, cols = d.columns[1:5], d.columns[1:10]
tr, te = train_test_split(d.index, test_size=.2,
                          random_state=42)
y = d.iloc[:,-2]; H = HistGradientBoostingRegressor
for k, c in [("Comp(4D)", comp), ("Full(9D)", cols)]:
    m = H(max_depth=5, random_state=42)
    p = m.fit(d.loc[tr,c],y[tr]).predict(d.loc[te,c])
    print(f"{k}: R2={r2_score(y[te],p):.3f} | "
          f"MAE={np.abs(y[te]-p).mean():.1f} MPa")
b = d[d.alloy_grade=="AA7075"][cols].median()
q = [{**b,"aging_temp_C":120,"aging_time_h":t}
     for t in [0.5, 12.0, 48.0]]
v0, v1, v2 = m.predict(pd.DataFrame(q))
print(f"7075: {v0:.1f}->{v1:.1f}(12h)->{v2:.1f}(48h)")''',
                '''Comp(4D): R2=0.003 | MAE=72.3 MPa
Full(9D): R2=0.889 | MAE=22.6 MPa
7075: 346.5->634.4(12h)->505.7(48h)''',
                badge="CELL 26–31", accent=CORAL, font_size=11.5
            ),
            "PROCESS-STRUCTURE-PROPERTY",
            "Without processing history, heat-treatment variance looks like label noise (R² = 0.003); 9-D PSP features recover T6 peak + SHAP/GroupKFold insights.",
            "在 360 条铝合金数据上，只输入四维成分时屈服强度预测 R 方仅 0.003；拼上固溶、淬火、时效与冷轧五维工艺特征后，R 方飙升至 0.889 并学出 AA7075 在 12 小时达到 634.4 MPa 的 T6 峰值时效。Cell 29 进一步结合 SHAP 特征归因确认工艺特征主导预测，并用 GroupKFold 留一合金牌号交叉验证检验跨牌号外推风险。",
            12, total
        ),
        split_slide(
            "Multi-Objective Pareto Ranking: Strength vs. Ductility",
            fig_13_pareto_alloys(),
            code_panel(
                "06c · Non-Dominated Pareto Screening",
                '''pts = df[["yield_strength_MPa",
          "elongation_pct"]].values
is_pareto = np.ones(len(pts), dtype=bool)
for i, (ys, el) in enumerate(pts):
    dom = ((pts[:, 0] >= ys) & (pts[:, 1] >= el) &
           ((pts[:, 0] > ys) | (pts[:, 1] > el)))
    if np.any(dom):
        is_pareto[i] = False

pf = df[is_pareto].sort_values("yield_strength_MPa")
print(f"Pareto front: {len(pf)} / {len(df)} alloys")
cols = ["alloy_grade", "yield_strength_MPa",
        "elongation_pct"]
print(pf[cols].iloc[[0, 12, 20, -1]])''',
                '''Pareto front: 29 / 360 alloys
AA6063  170.3 MPa  24.9% | AA7050  400.4 MPa  18.8%
AA7075  573.9 MPa  12.7% | AA7075  650.0 MPa   7.2%''',
                badge="CELL 32", accent=NAVY, font_size=12.0
            ),
            "PARETO ENGINEERING",
            "Real materials discovery rarely optimizes a single target—Pareto ranking exposes optimal strength-ductility recipes for each engineering constraint.",
            "工程选材几乎从来不是单目标极值问题：强度越高，延伸率往往越低。通过十行非支配排序，我们从 360 条合金里筛出 29 个帕累托最优配方——从高延展的 6063 一直覆盖到高强的 7075，完美呼应随堂练习与第 11 章多目标闭环。",
            13, total
        ),
        summary_slide(
            "Summary: Chapter 06 Complete — Screening to Process ML",
            [
                ("01 · SMACT & CBFV", "Structure-Free Start", ["SMACT prunes 90.6% (153 left)", "110-D Magpie (AUC=0.961)", "2-stage metal vs Eg split"], NAVY),
                ("02 · VALIDATION", "Honest HTVS", ["Random R²=0.725 is fragile", "Leave-F-out drops to 0.294", "PBE [0.5, 1.2] eV (841 hits)"], CORAL),
                ("03 · GEOMETRY", "Polymorphs & G²", ["NOMAD ΔEf: 58.2->28.6 meV", "Eg: 0.844 -> 0.935 R²", "Radial G² supercell-invariant"], NAVY),
                ("04 · PROCESS ML", "Real Alloys", ["Comp R²=0.003 -> 9D 0.889", "SHAP & GroupKFold alloy CV", "T6 peak & 29 Pareto alloys"], CORAL),
            ],
            "NEXT CHAPTER · 07",
            "Module 07 · Deep Learning — PyTorch MLPs, Spatial Folding & Multi-Task TCO Learning (07a)",
            "CHAPTER 06 BRIDGE",
            "Complete 06c Exercises & 06d_exercises.ipynb before moving to Chapter 07, where neural networks learn representations directly from data.",
            "至此第六讲全三节圆满收官！完成 06c 随堂练习与 06d 综合习题后，第七讲我们将正式迈入课程下半场——深度学习，看神经网络如何在 NOMAD 多任务等问题上自动学出超越手工特征的表征！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "06c · Materials Screening & Process ML — AI for Materials Science",
        "Slide Overview · 06c Materials Screening & Process ML",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
