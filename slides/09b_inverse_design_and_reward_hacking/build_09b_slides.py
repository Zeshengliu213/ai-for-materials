#!/usr/bin/env python3
"""Build 09b · Goal-Directed Inverse Molecular Design HTML Slide Deck (oe-course-slides style)."""
import html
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
    (1, "01 · Surrogate Oracle"),
    (2, "02 · RNN vs. VAE Design"),
    (3, "03 · Reward Hacking"),
    (4, "04 · Safe Filters & Audit"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 09B ───────────────────────────────────────────

def fig_04_surrogate_loop() -> str:
    """Slide 4: Closed-loop inverse design pipeline + CEP PCE distribution + Top CEP donor."""
    b = []
    # Top card: Inverse Design Closed Loop
    b.append(svg_card(12, 8, 696, 174, "Closed-Loop Inverse Design & Millisecond Surrogate Oracle",
                      "Replacing hours of DFT + Scharber simulation with a 150-tree Random Forest", NAVY))
    boxes = [
        (30, 82, 138, 68, "Generator", "RNN / VAE / Graph", NAVY),
        (204, 82, 146, 68, "2048-bit FP", "Morgan radius = 2", NAVY_MID),
        (386, 82, 146, 68, "150-Tree RF", "μ̂, σ̂ (R² = 0.74)", CORAL),
        (568, 82, 122, 68, "AD + LCB", "Select / Tune", NAVY),
    ]
    for x, y, w, h, t1, t2, col in boxes:
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+w/2:.1f}" y="{y+28}" text-anchor="middle" font-size="12.5" fill="{col}">{t1}</text>')
        b.append(f'<text x="{x+w/2:.1f}" y="{y+48}" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
    arrows = [(168, 116, 200, 116, "SMILES", NAVY, "#aNavy"),
              (350, 116, 382, 116, "x ∈ {0,1}", NAVY, "#aNavy"),
              (532, 116, 564, 116, "Score", CORAL, "#aCoral")]
    for x1, y1, x2, y2, lbl, col, mk in arrows:
        b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.5" marker-end="url({mk})"/>')
        b.append(f'<text x="{(x1+x2)/2:.1f}" y="{y1-8}" text-anchor="middle" font-size="9.5" fill="{col}">{lbl}</text>')
    # Feedback loop below
    b.append(f'<path d="M 629 150 L 629 168 L 99 168 L 99 154" fill="none" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="364" y="164" text-anchor="middle" font-size="10" fill="{CORAL}">Active DFT / Wet-Lab Feedback + Elite Retraining</text>')

    # Bottom-left: CEP PCE distribution
    b.append(svg_card(12, 198, 416, 258, "Harvard CEP PCE Distribution (N = 29,978)",
                      "Mean 3.90% · Median 3.41% · Top-10% >= 7.56% · Max 11.09%", NAVY))
    ox, oy, pw, ph = 52, 420, 352, 134
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    heights = [22, 48, 86, 118, 128, 102, 74, 52, 42, 34, 24, 14]
    bw = pw / len(heights)
    for i, h in enumerate(heights):
        bx = ox + i * bw + 2
        is_elite = i >= 8
        col = CORAL if is_elite else NAVY
        b.append(f'<rect x="{bx:.1f}" y="{oy-h:.1f}" width="{bw-4:.1f}" height="{h:.1f}" rx="2" fill="{col}" fill-opacity="0.74"/>')
    x_cut = ox + (7.56 / 11.5) * pw
    b.append(f'<line x1="{x_cut:.1f}" y1="{oy-ph}" x2="{x_cut:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{x_cut+6:.1f}" y="{oy-ph+16}" font-size="10.5" fill="{CORAL}">Top-10% (7.56%)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+20}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Power Conversion Efficiency PCE (%)</text>')

    # Bottom-right: Top CEP molecule
    b.append(svg_card(442, 198, 266, 258, "Top CEP Donor (11.08%)", "Donor-Acceptor oligomer", CORAL))
    top_cep = "c1ccc(s1)-c1ncc(-c2ccc(nc2)-c2scc3sccc23)c2nsnc12"
    b.append(rdkit_svg_group(top_cep, 458, 266, 234, 132, bond_len=17, stroke_color=NAVY))
    b.append(f'<text x="575" y="420" text-anchor="middle" font-size="11" fill="{INK}">Thiophene + Thiadiazole core</text>')
    b.append(f'<text x="575" y="438" text-anchor="middle" font-size="10.5" fill="{MUTED}">Test RF RMSE = 1.30%, R² = 0.74</text>')
    return svg_wrap("\n".join(b))


def fig_06_rnn_elite() -> str:
    """Slide 6: Temperature sweep bars + Prior (3.97%) vs Elite-Tuned (5.80%) PCE shift."""
    b = []
    # Left card: Temperature sweep
    b.append(svg_card(12, 8, 340, 448, "Softmax Temperature Sweep (n = 600)",
                      "P(s_t = i) ∝ exp(z_i / T) · Valid vs. Diversity", NAVY))
    temps = [
        ("T = 0.7 (Conservative)", 0.997, 0.992, NAVY),
        ("T = 1.0 (Balanced)",     0.965, 0.978, NAVY_MID),
        ("T = 1.3 (Exploratory)",  0.850, 0.982, CORAL),
    ]
    for i, (lbl, val, nov, col) in enumerate(temps):
        y = 92 + i * 114
        b.append(f'<text x="32" y="{y}" font-size="12" fill="{col}">{lbl}</text>')
        # Validity bar
        b.append(f'<text x="32" y="{y+26}" font-size="10.5" fill="{MUTED}">Valid</text>')
        b.append(f'<rect x="84" y="{y+14}" width="{val*185:.1f}" height="16" rx="3" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{92+val*185:.1f}" y="{y+26}" font-size="11" font-family="Consolas, monospace" fill="{col}">{val:.3f}</text>')
        # Novelty bar
        b.append(f'<text x="32" y="{y+52}" font-size="10.5" fill="{MUTED}">Novel</text>')
        b.append(f'<rect x="84" y="{y+40}" width="{nov*185:.1f}" height="16" rx="3" fill="{BORDER}"/>')
        b.append(f'<text x="{92+nov*185:.1f}" y="{y+52}" font-size="11" font-family="Consolas, monospace" fill="{INK}">{nov:.3f}</text>')
    b.append(f'<text x="182" y="438" text-anchor="middle" font-size="11" fill="{MUTED}">Unique = 1.000 across all three temperatures</text>')

    # Right card: Prior vs Elite-Tuned PCE density
    b.append(svg_card(366, 8, 342, 448, "Top-10% Elite MLE Fine-Tuning",
                      "4 epochs on 2,997 elites (Min 7.56%, Mean 8.88%)", CORAL))
    ox, oy, pw, ph = 406, 336, 276, 198
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    pce = np.linspace(0, 10.5, 120)
    def px(v): return ox + (v / 10.5) * pw
    prior_d = 0.85 * np.exp(-0.5 * ((pce - 3.97) / 1.45) ** 2)
    elite_d = 0.96 * np.exp(-0.5 * ((pce - 5.80) / 1.35) ** 2)
    xs = [px(v) for v in pce]
    yp = [oy - d * ph for d in prior_d]
    ye = [oy - d * ph for d in elite_d]
    poly_p = f"{xs[0]:.1f},{oy} " + " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, yp)) + f" {xs[-1]:.1f},{oy}"
    poly_e = f"{xs[0]:.1f},{oy} " + " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ye)) + f" {xs[-1]:.1f},{oy}"
    b.append(f'<polygon points="{poly_p}" fill="{NAVY_TINT}" fill-opacity="0.55"/>')
    b.append(f'<polygon points="{poly_e}" fill="{CORAL_TINT}" fill-opacity="0.65"/>')
    b.append(f'<path d="{pts_to_path(xs, yp)}" fill="none" stroke="{NAVY}" stroke-width="2.0"/>')
    b.append(f'<path d="{pts_to_path(xs, ye)}" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')
    # Shift arrow
    b.append(f'<line x1="{px(3.97):.1f}" y1="184" x2="{px(5.80):.1f}" y2="184" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{px(3.97):.1f}" y="172" text-anchor="middle" font-size="10.5" fill="{NAVY}">Prior 3.97%</text>')
    b.append(f'<text x="{px(6.4):.1f}" y="152" text-anchor="middle" font-size="10.5" fill="{CORAL}">Elite 5.80%</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+20}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Surrogate Predicted PCE (%)</text>')

    b.append(f'<rect x="386" y="372" width="302" height="68" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="537" y="395" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Prior: Valid 0.961 | Max 9.63%</text>')
    b.append(f'<text x="537" y="418" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Elite: Valid 0.972 | Unique 0.999</text>')
    return svg_wrap("\n".join(b))


def fig_07_vae_shell() -> str:
    """Slide 7: VAE hyperspherical shell tangent step + re-projection vs RNN table."""
    b = []
    # Top card: Shell Projection Geometry
    b.append(svg_card(12, 8, 696, 286, "Hyperspherical Shell Gradient Search (800 CEP Seeds)",
                      "Step along Ridge gradient η·ŵ, then re-project onto ||μ_i||₂ to avoid Prior Holes", NAVY))
    cx, cy, r = 194, 214, 88.0
    # Shell circle and inner hole
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="none" stroke="{NAVY}" stroke-width="1.8" stroke-dasharray="5 3"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{0.45*r:.1f}" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1" stroke-dasharray="3 3"/>')
    b.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="10" fill="{CORAL}">Inner Hole</text>')
    # Seed mu_i at top-left on shell
    ang0 = 2.15
    sx, sy = cx + r * math.cos(ang0), cy - r * math.sin(ang0)
    # Tangent step outward off shell
    tx, ty = sx + 74, sy - 38
    # Projected point back on shell
    ang1 = 1.25
    px1, py1 = cx + r * math.cos(ang1), cy - r * math.sin(ang1)
    b.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{(sx+tx)/2-14:.1f}" y="{(sy+ty)/2-14:.1f}" font-size="10.5" fill="{CORAL}">+ η·ŵ + σ·ε</text>')
    b.append(f'<line x1="{tx:.1f}" y1="{ty:.1f}" x2="{px1:.1f}" y2="{py1:.1f}" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="3 2" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="{tx+16:.1f}" y="{(ty+py1)/2+8:.1f}" font-size="10.5" fill="{NAVY}">Re-project to ||μ_i||₂</text>')
    b.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="5" fill="{NAVY}"/>')
    b.append(f'<text x="{sx-10:.1f}" y="{sy+14:.1f}" text-anchor="end" font-size="11" fill="{NAVY}">μ_i</text>')
    b.append(f'<circle cx="{px1:.1f}" cy="{py1:.1f}" r="5.5" fill="{CORAL}"/>')
    b.append(f'<text x="{px1+12:.1f}" y="{py1+14:.1f}" font-size="11" fill="{CORAL}">z_opt</text>')

    # Right side inside top card: formula box
    b.append(f'<rect x="372" y="96" width="314" height="172" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="529" y="124" text-anchor="middle" font-size="12" fill="{NAVY}">Shell Projection Rule</text>')
    b.append(f'<text x="529" y="152" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">z_raw = μ_i + η·ŵ + σ·ε</text>')
    b.append(f'<text x="529" y="176" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">z_opt = ||μ_i||₂ · z_raw / ||z_raw||₂</text>')
    b.append(f'<text x="529" y="208" text-anchor="middle" font-size="10.5" fill="{MUTED}">η = 2.2 · σ = 0.25 · Ridge(α = 10.0)</text>')
    b.append(f'<text x="529" y="232" text-anchor="middle" font-size="10.5" fill="{CORAL}">Single-step MLP decoder bottleneck limits</text>')
    b.append(f'<text x="529" y="250" text-anchor="middle" font-size="10.5" fill="{CORAL}">extrapolation vs. autoregressive RNN</text>')

    # Bottom card: Route A vs Route B comparison table
    b.append(svg_card(12, 308, 696, 148, "Route A (RNN Elite) vs. Route B (VAE Shell-Guided)", None, CORAL))
    cols = [38, 226, 336, 444, 560]
    for cx_i, h_lbl in zip(cols, ["Method", "Valid / Uniq", "Novelty", "Mean PCE", "Max PCE"]):
        b.append(f'<text x="{cx_i}" y="370" font-size="11" fill="{MUTED}">{h_lbl}</text>')
    b.append(f'<line x1="32" y1="378" x2="688" y2="378" stroke="{BORDER}" stroke-width="1"/>')
    r_rows = [
        ("RNN Elite-Tuned", "0.972 / 0.999", "0.986", "5.80%", "9.57%", NAVY),
        ("VAE Shell (800 seeds)", "793 / 800", "0.666", "3.63%", "9.36%", CORAL),
    ]
    for idx, (m, vu, nov, mn, mx, col) in enumerate(r_rows):
        ry = 406 + idx * 30
        for cx_i, v in zip(cols, [m, vu, nov, mn, mx]):
            b.append(f'<text x="{cx_i}" y="{ry}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{v}</text>')
    return svg_wrap("\n".join(b))


def fig_08_motif_enrichment() -> str:
    """Slide 8: Donor Thiophene + Acceptor Benzothiadiazole + Thiadiazole jump 26% -> 67%."""
    b = []
    # Top cards: RDKit Donor & Acceptor motifs
    b.append(svg_card(12, 8, 340, 224, "Donor Building Block", "Thiophene (electron-rich, c1ccsc1)", NAVY))
    b.append(rdkit_svg_group("c1ccsc1", 102, 74, 160, 120, bond_len=24, stroke_color=NAVY))
    b.append(f'<text x="182" y="212" text-anchor="middle" font-size="11" fill="{MUTED}">Raises HOMO · π-bridge &amp; donor unit</text>')

    b.append(svg_card(368, 8, 340, 224, "Acceptor Building Block", "Benzothiadiazole (electron-poor)", CORAL))
    b.append(rdkit_svg_group("c1ccc2nsnc2c1", 438, 74, 200, 120, bond_len=22, stroke_color=CORAL))
    b.append(f'<text x="538" y="212" text-anchor="middle" font-size="11" fill="{MUTED}">Lowers LUMO · narrows optical band gap</text>')

    # Bottom card: Thiadiazole Enrichment Chart
    b.append(svg_card(12, 248, 696, 208, "Autonomous Push–Pull Physics Discovery (Zero Band-Gap Rules Coded)",
                      "4 epochs of Top-10% MLE tuning boosts thiadiazole acceptor fraction from 26% to 67%", NAVY))
    bars = [
        ("CEP Prior / Baseline", 0.26, NAVY_MID),
        ("RNN After Elite Tune", 0.67, CORAL),
    ]
    for i, (lbl, frac, col) in enumerate(bars):
        y = 334 + i * 52
        b.append(f'<text x="208" y="{y+18}" text-anchor="end" font-size="12" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="224" y="{y}" width="{frac*420:.1f}" height="28" rx="5" fill="{col}" fill-opacity="0.85"/>')
        b.append(f'<text x="{234+frac*420:.1f}" y="{y+19}" font-size="13" font-family="Consolas, monospace" fill="{col}">{int(frac*100)}%</text>')
    b.append(f'<text x="360" y="440" text-anchor="middle" font-size="11" fill="{MUTED}">Statistical elite selection rediscovers Donor–Acceptor band-gap narrowing</text>')
    return svg_wrap("\n".join(b))


def fig_10_reward_hacking() -> str:
    """Slide 10: Water (H2O) false positive + variance collapse vs BTD bit saturation."""
    b = []
    # Top-left: Water False Positive
    b.append(svg_card(12, 8, 340, 224, "Trap 1A: Water (H2O) Illusion", "1 On-Bit -> Default leaf variance collapse", CORAL))
    b.append(rdkit_svg_group("O", 42, 84, 96, 86, bond_len=24, stroke_color=CORAL))
    b.append(f'<text x="150" y="106" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">Pred PCE: 1.19%</text>')
    b.append(f'<text x="150" y="130" font-size="12" font-family="Consolas, monospace" fill="{INK}">Tree σ:   0.48%</text>')
    b.append(f'<text x="150" y="152" font-size="11" fill="{MUTED}">(&lt; 1.07% CEP test spread!)</text>')
    b.append(f'<text x="182" y="192" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Max Tanimoto Sim = 0.000</text>')
    b.append(f'<text x="182" y="214" text-anchor="middle" font-size="10.5" fill="{MUTED}">All 150 trees route empty FP to same leaf</text>')

    # Top-right: Bit Saturation
    b.append(svg_card(368, 8, 340, 224, "Trap 1B: Binary Bit Saturation", "Benzothiadiazole x6 (54) vs x12 (108) atoms", NAVY))
    b.append(rdkit_svg_group("c1ccc2nsnc2c1", 458, 68, 160, 74, bond_len=16, stroke_color=NAVY))
    b.append(f'<text x="538" y="162" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">BTD x6  (54 atoms) -> 35 bits -> 6.18%</text>')
    b.append(f'<text x="538" y="186" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">BTD x12 (108 atoms)-> 35 bits -> 6.18%</text>')
    b.append(f'<text x="538" y="214" text-anchor="middle" font-size="10.5" fill="{MUTED}">n-Octane &amp; C40 both give 8 bits -> 1.18%</text>')

    # Bottom card: Probe Audit Summary
    b.append(svg_card(12, 248, 696, 208, "OOD Probe Audit: Tree Uncertainty Alone Cannot Catch Extreme OOD", None, CORAL))
    cols = [34, 214, 294, 384, 470, 560]
    for cx_i, hd in zip(cols, ["Probe Molecule", "Heavy", "On-Bits", "Mean PCE", "Spread σ", "Max Sim"]):
        b.append(f'<text x="{cx_i}" y="308" font-size="11" fill="{MUTED}">{hd}</text>')
    b.append(f'<line x1="30" y1="316" x2="688" y2="316" stroke="{BORDER}" stroke-width="1"/>')
    p_rows = [
        ("Benzothiadiazole x3", "27",  "33", "6.18%", "1.14%", "0.451", NAVY),
        ("Benzothiadiazole x6", "54",  "35", "6.18%", "1.14%", "0.434", NAVY_MID),
        ("Alkane C40",          "40",  "8",  "1.18%", "0.50%", "0.025", CORAL),
        ("Water (H2O)",         "1",   "1",  "1.19%", "0.48%", "0.000", CORAL),
    ]
    for idx, (nm, hv, bt, mn, sg, sm, col) in enumerate(p_rows):
        ry = 342 + idx * 28
        for cx_i, v in zip(cols, [nm, hv, bt, mn, sg, sm]):
            b.append(f'<text x="{cx_i}" y="{ry}" font-size="11" font-family="Consolas, monospace" fill="{col}">{v}</text>')
    return svg_wrap("\n".join(b))


def fig_11_safe_ad_lcb() -> str:
    """Slide 11: AD gate + LCB pipeline and 120-step Fragment Hill Climb curve."""
    b = []
    # Top card: AD Gate + LCB Flow
    b.append(svg_card(12, 8, 696, 152, "Safe Objective J_safe(x): Hard Tanimoto AD Gate + Pessimistic LCB", None, NAVY))
    b.append(f'<rect x="30" y="72" width="142" height="62" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="101" y="99" text-anchor="middle" font-size="12" fill="{NAVY}">Candidate x</text>')
    b.append(f'<text x="101" y="119" text-anchor="middle" font-size="10.5" fill="{MUTED}">Atoms &lt;= 36</text>')

    b.append(f'<line x1="172" y1="103" x2="210" y2="103" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="216" y="72" width="186" height="62" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="309" y="98" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Max Sim(x, CEP) &gt;= 0.40?</text>')
    b.append(f'<text x="309" y="119" text-anchor="middle" font-size="10.5" fill="{MUTED}">No -&gt; -inf (reject OOD)</text>')

    b.append(f'<line x1="402" y1="103" x2="444" y2="103" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="423" y="94" text-anchor="middle" font-size="10" fill="{NAVY}">Yes</text>')
    b.append(f'<rect x="450" y="72" width="236" height="62" rx="7" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="568" y="98" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">J_safe = μ̂(x) - κ·σ̂(x)</text>')
    b.append(f'<text x="568" y="119" text-anchor="middle" font-size="10.5" fill="{INK}">κ = 2.0 -&gt; 6.08% ± 0.66% (LCB 4.76%)</text>')

    # Bottom card: 120-Step Fragment Hill Climb Schematic
    b.append(svg_card(12, 174, 696, 282, "120-Step Fragment Hill Climb: Unconstrained vs. Safe (AD + LCB)",
                      "Unconstrained search drifts out of AD (< 0.40) and inflates oligomer size", CORAL))
    ox, oy, pw, ph = 68, 412, 598, 152
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    steps = np.linspace(0, 120, 40)
    # Max Tanimoto similarity trajectories
    sim_unc = 0.56 - 0.30 * (1 - np.exp(-steps / 38.0))
    sim_safe = 0.56 - 0.14 * (1 - np.exp(-steps / 30.0))
    xs = [ox + (s / 120.0) * pw for s in steps]
    y_unc = [oy - (v / 0.70) * ph for v in sim_unc]
    y_saf = [oy - (v / 0.70) * ph for v in sim_safe]
    y_ad = oy - (0.40 / 0.70) * ph
    b.append(f'<line x1="{ox}" y1="{y_ad:.1f}" x2="{ox+pw}" y2="{y_ad:.1f}" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{ox+8}" y="{y_ad-7:.1f}" font-size="10.5" fill="{CORAL}">AD Floor: Max Tanimoto Sim = 0.40</text>')
    b.append(f'<path d="{pts_to_path(xs, y_unc)}" fill="none" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="4 3"/>')
    b.append(f'<path d="{pts_to_path(xs, y_saf)}" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')
    b.append(f'<text x="{ox+pw-8}" y="{y_saf[-1]-8:.1f}" text-anchor="end" font-size="11" fill="{NAVY}">Safe AD+LCB (Sim = 0.42)</text>')
    b.append(f'<text x="{ox+pw-8}" y="{y_unc[-1]-8:.1f}" text-anchor="end" font-size="11" fill="{CORAL}">Unconstrained (drifts OOD)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+22}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Hill-Climbing Optimization Step (0 → 120)</text>')
    return svg_wrap("\n".join(b))


def fig_12_rf_ceiling() -> str:
    """Slide 12: Tree surrogate convex-hull ceiling (0.0% predicted > 6.0%) + DFT active loop."""
    b = []
    b.append(svg_card(12, 8, 696, 448, "Tree Surrogate Extrapolation Ceiling (Experiment 09b-3)",
                      "rf_low trained on PCE < 6.0% can NEVER output > 6.0% on true > 8.0% elites", CORAL))
    ox, oy, pw, ph = 84, 380, 560, 268
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    def px(v): return ox + (v / 11.5) * pw
    def py(v): return oy - (v / 11.5) * ph
    # Diagonal parity y=x
    b.append(f'<line x1="{px(0):.1f}" y1="{py(0):.1f}" x2="{px(11.0):.1f}" y2="{py(11.0):.1f}" stroke="{BORDER}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    # Hard 6.0% leaf ceiling
    b.append(f'<rect x="{ox}" y="{py(11.5):.1f}" width="{pw}" height="{py(6.0)-py(11.5):.1f}" fill="{CORAL_TINT}" fill-opacity="0.45"/>')
    b.append(f'<line x1="{ox}" y1="{py(6.0):.1f}" x2="{ox+pw}" y2="{py(6.0):.1f}" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="6 3"/>')
    b.append(f'<text x="{ox+12}" y="{py(6.0)-10:.1f}" font-size="11.5" fill="{CORAL}">RF Convex-Hull Ceiling (max training label = 6.0%)</text>')

    rng = np.random.default_rng(19)
    # In-domain training scatter (< 6%)
    tx = rng.uniform(0.8, 5.8, 45)
    ty = np.clip(tx + rng.normal(0, 0.55, 45), 0.3, 5.9)
    for xv, yv in zip(tx, ty):
        b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="3.2" fill="{NAVY}" fill-opacity="0.58"/>')
    # True > 8.0% elites clamped under 6.0% (mean 2.47%)
    ex = rng.uniform(8.1, 10.6, 24)
    ey = np.clip(2.47 + rng.normal(0, 0.75, 24), 0.9, 5.1)
    for xv, yv in zip(ex, ey):
        b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="3.6" fill="{CORAL}" fill-opacity="0.72"/>')
    b.append(f'<text x="{px(9.3):.1f}" y="{py(4.7):.1f}" text-anchor="middle" font-size="11" fill="{CORAL}">Elites (&gt;8%): Pred Mean 2.47%</text>')
    b.append(f'<text x="{px(9.3):.1f}" y="{py(3.9):.1f}" text-anchor="middle" font-size="10.5" fill="{CORAL}">0.0% predicted &gt; 6.0%!</text>')

    # Active DFT/Lab feedback arrow lifting ceiling
    b.append(f'<line x1="{px(9.3):.1f}" y1="{py(5.5):.1f}" x2="{px(9.3):.1f}" y2="{py(9.1):.1f}" stroke="{NAVY}" stroke-width="1.8" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="{px(9.1):.1f}" y="{py(7.4):.1f}" text-anchor="end" font-size="11" fill="{NAVY}">DFT / Wet-Lab</text>')
    b.append(f'<text x="{px(9.1):.1f}" y="{py(6.7):.1f}" text-anchor="end" font-size="11" fill="{NAVY}">Active Retraining</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+24}" text-anchor="middle" font-size="11" fill="{INK}">True DFT PCE (%)</text>')
    b.append(f'<text x="36" y="{oy-ph/2}" text-anchor="middle" font-size="11" fill="{INK}" transform="rotate(-90 36 {oy-ph/2})">RF Predicted PCE (%)</text>')
    return svg_wrap("\n".join(b))


def fig_13_sa_score() -> str:
    """Slide 13: SA Score distribution medians (3.86 .. 4.24) + < 4.5 safety threshold."""
    b = []
    # Top card: SA Score median comparison
    b.append(svg_card(12, 8, 696, 250, "Synthetic Accessibility (SA Score): 1 (Easy) → 10 (Hard)",
                      "Generative optimization creeps upward toward harder-to-synthesize scaffolds", CORAL))
    ox, oy, pw = 212, 224, 444
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    for tick in [1, 2, 3, 4, 5, 6]:
        tx = ox + ((tick - 1.0) / 5.0) * pw
        b.append(f'<line x1="{tx:.1f}" y1="86" x2="{tx:.1f}" y2="{oy}" stroke="{BORDER}" stroke-width="0.8" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{tx:.1f}" y="{oy+18}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{tick}</text>')
    # Safety threshold at 4.5
    x_45 = ox + ((4.5 - 1.0) / 5.0) * pw
    b.append(f'<line x1="{x_45:.1f}" y1="82" x2="{x_45:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.6" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{x_45+6:.1f}" y="96" font-size="10.5" fill="{CORAL}">SA &lt; 4.5 Guardrail</text>')

    sa_rows = [
        ("CEP Training Baseline", 3.86, NAVY),
        ("RNN Elite-Tuned",       4.03, NAVY_MID),
        ("Top-8 Best PCE",        4.09, NAVY_MID),
        ("VAE Shell-Guided",      4.24, CORAL),
    ]
    for i, (lbl, val, col) in enumerate(sa_rows):
        ry = 116 + i * 26
        bw = ((val - 1.0) / 5.0) * pw
        b.append(f'<text x="{ox-12}" y="{ry+6}" text-anchor="end" font-size="11.5" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="{ox}" y="{ry-8}" width="{bw:.1f}" height="18" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{ox+bw+8:.1f}" y="{ry+6}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{val:.2f}</text>')

    # Bottom cards: Clean vs Strained molecule contrast
    b.append(svg_card(12, 272, 340, 184, "Accessible Conjugated Core", "Common building blocks (SA ≈ 2.2)", NAVY))
    b.append(rdkit_svg_group("c1ccc(-c2ccc(-c3ccsc3)s2)cc1", 56, 336, 250, 96, bond_len=19, stroke_color=NAVY))

    b.append(svg_card(368, 272, 340, 184, "Strained / Bridged Complexity", "Rare stereocenters & cages (SA > 5.5)", CORAL))
    b.append(rdkit_svg_group("C12C3C4C1C5C2C3C45", 448, 336, 180, 96, bond_len=21, stroke_color=CORAL))
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "LECTURE 09B · GENERATIVE MODELS & INVERSE DESIGN",
            "Goal-Directed Inverse Molecular Design",
            "Elite Sequence Tuning, Latent Search & Defending Against Reward Hacking",
            "Companion Notebook: 09b_inverse_design_and_reward_hacking.ipynb · Harvard CEP (N = 29,978)",
            "欢迎来到 09b 节《目标导向的分子逆向设计》。上一节我们学会了生成合法分子，但随机生成就像蒙眼射箭。这一节我们要让模型朝着高光电转换效率 PCE 定向进化，并揭露逆向设计中最危险的两大科研陷阱：代理模型欺骗（Reward Hacking）与不可合成性。",
            total
        ),
        roadmap_slide(
            "09b Roadmap: From Surrogate Scoring to Safe Inverse Design",
            [
                ("PART 01", "Surrogate Oracle", ["2048-bit Morgan FP", "150-tree RF (R² = 0.74)", "CEP Mean PCE = 3.90%", "Top-10% cutoff = 7.56%"], NAVY),
                ("PART 02", "RNN vs. VAE", ["Softmax temperature T", "Top-10% Elite RNN: 5.80%", "VAE shell projection", "Thiadiazole: 26% → 67%"], CORAL),
                ("PART 03", "Reward Hacking", ["H2O illusion: 1.19%, σ=0.48", "35-bit saturation lock", "RF ceiling (0% > 6.0%)", "AD >= 0.40 + LCB defense"], CORAL),
                ("PART 04", "Synthesis Audit", ["SA Score (1..10) check", "CEP 3.86 vs VAE 4.24", "6-step honest checklist", "Active DFT / lab loop"], NAVY),
            ],
            "GOAL",
            "Inverse design needs both a creative generator and a deception-proof, experimentally grounded critic.",
            "本节路线图共分四部分：首先构建毫秒级随机森林 PCE 代理裁判；接着对比自回归 RNN 精英微调与 VAE 球壳梯度搜索；第三部分剖析水分子假阳性、指纹位饱和与树模型外推天花板；最后引入 SA 可合成性评分与六步诚实核查清单。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Fast Surrogate Oracles for OPV Screening",
            "Replacing hours of DFT + Scharber calculations with a millisecond Random Forest",
            "Harvard CEP: 29,978 donor molecules · Mean PCE 3.90% · Top-10% cutoff 7.56%",
            PARTS,
            "第一部分先解决速度瓶颈：量子化学 DFT 算一个光伏分子动辄数小时，生成循环需要毫秒级打分，因此我们用哈佛 CEP 数据集训练一个 150 棵树的随机森林代理模型。",
            3, total
        ),
        split_slide(
            "Closed-Loop Inverse Design & Random Forest Surrogate",
            fig_04_surrogate_loop(),
            code_panel(
                "09b · 2048-Bit Morgan FP + Random Forest Oracle",
                '''from rdkit.Chem import rdFingerprintGenerator
from sklearn.ensemble import RandomForestRegressor

fp_gen = rdFingerprintGenerator.GetMorganGenerator(
    radius=2, fpSize=2048
)
X_fp = np.array(
    [fp_gen.GetFingerprintAsNumPy(m) for m in mols]
)

rf_oracle = RandomForestRegressor(
    n_estimators=150, random_state=42, n_jobs=-1
).fit(X_tr, y_tr)
# CEP stats: Mean=3.90%, Median=3.41%, Top-10% >= 7.56%''',
                '''Surrogate Random Forest | Test RMSE = 1.30%, R^2 = 0.74
Evaluates 1,000 candidates in milliseconds (vs. days of DFT)''',
                badge="CELL 06–08", accent=NAVY, font_size=11.5
            ),
            "SURROGATE SPEED",
            "A 150-tree RF achieves R² = 0.74 in milliseconds—fast enough to steer search, but only valid inside the training Applicability Domain.",
            "我们用半径为 2 的 2048 位 Morgan 指纹把分子图编成二进制向量，随机森林在测试集上取得 RMSE 1.30%、R² 0.74 的精度，能以毫秒级速度给成千上万个候选分子排序——但必须牢记，它只在训练数据适用域内可靠。",
            4, total
        ),
        section_divider_slide(
            2, "PART 02", "Two Paradigms of Goal-Directed Generation",
            "Discrete autoregressive elite fine-tuning vs. continuous latent shell guidance",
            "Temperature exploration · Top-10% MLE hill-climb · Hyperspherical tangent projection",
            PARTS,
            "第二部分对比两种主流逆向设计引擎：路线 A 是用自回归 SMILES RNN 配合精英样本最大似然微调；路线 B 是沿用 09a 的分子 VAE 在 128 维球壳上做梯度上升。",
            5, total
        ),
        split_slide(
            "Route A: Temperature Sweep & Top-10% Elite Fine-Tuning",
            fig_06_rnn_elite(),
            code_panel(
                "09b · SmilesRNN Temperature & Elite MLE Tuning",
                '''# Temperature sampling: P(s_t) ~ exp(logits / T)
# T=0.7: 0.997 | T=1.0: 0.965 | T=1.3: 0.850 (Unique 1.0)

# Fine-tune on Top-10% elites (2,997 mols, PCE >= 7.56%)
opt = torch.optim.Adam(rnn.parameters(), lr=1e-4)
for epoch in range(4):  # loss: 0.2919 -> 0.2778
    logits = rnn(xb)
    loss = F.cross_entropy(
        logits.view(-1, V), yb.view(-1), ignore_index=0
    )
    loss.backward()
    torch.nn.utils.clip_grad_norm_(rnn.parameters(), 5.0)
    opt.step()''',
                '''RNN Prior       | Valid: 0.961 | Novel: 0.986 | Mean: 3.97%
RNN Elite-Tuned | Valid: 0.972 | Novel: 0.986 | Mean: 5.80%''',
                badge="CELL 10–11", accent=NAVY, font_size=11.5
            ),
            "ELITE HILL-CLIMB",
            "4 epochs of MLE fine-tuning on Top-10% elites lifts mean predicted PCE from 3.97% to 5.80% at 97.2% validity and 99.9% uniqueness.",
            "采样温度 T 就像探索旋钮：低温 0.7 合法率高达 99.7% 但保守，高温 1.3 探索性强。接着只用前 10% 的高效率精英分子对 RNN 微调 4 轮，平均预测 PCE 就从 3.97% 跃升到 5.80%，同时保持 97.2% 合法率与 99.9% 独特性；若只用前 1% 精英则会严重过拟合丧失多样性。",
            6, total
        ),
        split_slide(
            "Route B: Hyperspherical Shell Guidance on MolecularVAE",
            fig_07_vae_shell(),
            code_panel(
                "09b · Latent Ridge Gradient + Shell Re-Projection",
                '''# Fit Ridge surrogate on 3,200 encoded CEP latents
ridge_lat = Ridge(alpha=10.0).fit(
    mu_sub[:3200], pce_sub[:3200]
)
w_hat = ridge_lat.coef_ / np.linalg.norm(ridge_lat.coef_)

# Step from 800 seeds & re-project onto seed radius ||mu_i||_2
seed_r = z_seed.norm(dim=1, keepdim=True)
z_raw = z_seed + 2.2 * w_t + 0.25 * torch.randn_like(z_seed)
z_opt = seed_r * (z_raw / z_raw.norm(dim=1, keepdim=True))
# Avoids Prior Hole collapse, but 1-step MLP limits capacity''',
                '''VAE Shell-Guided | Unique Valid: 793 | Novel: 0.666
Mean Pred PCE: 3.63% (Max: 9.36%) vs RNN Elite Mean: 5.80%''',
                badge="CELL 12–13", accent=CORAL, font_size=11.5
            ),
            "SHELL CONSTRAINT",
            "Shell projection prevents Prior Hole collapse, yet single-step MLP decoding lags behind autoregressive RNN tuning.",
            "把 09a 学到的球壳几何用在这里：在 128 维潜空间用岭回归找出指向高 PCE 的方向后，绝不能一路狂奔掉进先验空洞，每走一步都必须投影回种子半径。结果虽产出了 793 个合法分子且最高预测达 9.36%，但均值仅 3.63%，说明单步 MLP 解码在精度上不如逐词元生成的自回归 RNN。",
            7, total
        ),
        split_slide(
            "Emergent Chemistry: Autonomous D–A Motif Enrichment",
            fig_08_motif_enrichment(),
            code_panel(
                "09b · Substructure Motif Audit (Zero Physics Coded)",
                '''fragments = {
    "thiadiazole (A)": Chem.MolFromSmiles("c1nsnc1"),
    "thiophene (D)":   Chem.MolFromSmiles("c1ccsc1"),
    "furan":           Chem.MolFromSmiles("c1ccoc1"),
    "pyrrole":         Chem.MolFromSmiles("c1cc[nH]c1"),
    "benzene":         Chem.MolFromSmiles("c1ccccc1"),
    "selenophene":     Chem.MolFromSmiles("c1cc[se]c1"),
}
# Count HasSubstructMatch across Prior vs Elite-Tuned RNN''',
                '''Thiadiazole acceptor motif enrichment:
  CEP Baseline / Prior: 26%  -->  RNN Elite-Tuned: 67%''',
                badge="CELL 13–14", accent=NAVY, font_size=11.5
            ),
            "EMERGENT PHYSICS",
            "Without any band-gap rules, 4-epoch elite tuning autonomously rediscovers push–pull Donor–Acceptor engineering.",
            "最令人惊喜的科学发现出现在子结构统计里：我们在代码里没有写过一行能带理论或推拉电子公式，但仅仅经过 4 轮精英微调，模型就自主把强吸电子的噻二唑受体基团比例从 26% 拔高到了 67%——机器学习从纯统计分布中独立重现了有机光伏窄带隙设计法则。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "Trap #1: Surrogate Reward Hacking",
            "How unconstrained optimizers exploit blind spots in ML oracles",
            "Goodhart's Law · Water H2O false positive · Binary bit saturation · RF ceiling",
            PARTS,
            "第三部分进入全章最核心的警示：古德哈特定律指出“当指标变成优化目标，它就不再是好指标”。我们将亲眼看见水分子和无限聚体如何骗过随机森林裁判。",
            9, total
        ),
        split_slide(
            "Reward Hacking Dissected: H2O Illusion & Bit Saturation",
            fig_10_reward_hacking(),
            code_panel(
                "09b · Probing RF Blind Spots with Adversarial Mols",
                '''# Query all 150 trees: preds = [t.predict(fp) for t in trees]
probes = {
    "BTD x1":     "c1ccc2nsnc2c1",
    "BTD x6":     btd_oligomer(6),   # 54 atoms -> 35 bits
    "BTD x12":    btd_oligomer(12),  # 108 atoms -> 35 bits
    "Alkane C40": "C" * 40,          # 8 bits
    "Water H2O":  "O",               # 1 bit, Sim=0.000
}
# CEP test set reference spread: sigma = 1.07%''',
                '''BTD x6  | Bits: 35 | Mean: 6.18% | std: 1.14% | Sim: 0.434
BTD x12 | Bits: 35 | Mean: 6.18% | std: 1.14% | Sim: 0.434
H2O     | Bits:  1 | Mean: 1.19% | std: 0.48% | Sim: 0.000''',
                badge="CELL 17–18", accent=CORAL, font_size=11.5
            ),
            "GOODHART'S LAW",
            "Ensemble spread σ collapses on all-zero OOD inputs like H2O; binary fingerprints saturate on repeating oligomers.",
            "这组探针实验揭露了两大盲区：第一，水分子只有 1 个指纹比特为 1，150 棵决策树集体把它送进同一个默认叶节点，给出 1.19% 光电效率的同时，树间标准差 σ 竟缩水到 0.48%（不到正常测试集 1.07% 的一半）！第二，二进制指纹只记有无不记次数，6 聚体和 12 聚体均饱和在 35 个比特，得分完全锁死。",
            10, total
        ),
        split_slide(
            "Safe Optimization: Tanimoto AD Gate + Pessimistic LCB",
            fig_11_safe_ad_lcb(),
            code_panel(
                "09b · Fragment Hill Climb with AD + LCB Guardrail",
                '''def safe_objective(mol, kappa=2.0, tau_ad=0.40):
    if mol.GetNumHeavyAtoms() > 36:
        return -float("inf")
    sim = max_tanimoto_to_cep(mol)
    if sim < tau_ad:
        return -float("inf")  # hard AD gate!
    mu, sigma = rf_mean_and_std(mol)
    return mu - kappa * sigma  # pessimistic LCB

# Ex 09b-2 kappa sweep:
# kappa=0.0 -> Mean 6.52 ± 1.50% (LCB 3.53%)
# kappa=2.0 -> Mean 6.08 ± 0.66% (LCB 4.76%, Max Sim=0.42)''',
                '''Unconstrained climb   -> drifts below Sim 0.40 & bloats
Safe AD + LCB (k=2.0) -> Sim >= 0.42, steady 6.08% ± 0.66%''',
                badge="CELL 19–20", accent=NAVY, font_size=11.5
            ),
            "TWO-LAYER DEFENSE",
            "Enforce Max Tanimoto Sim >= 0.40 first, then maximize LCB = μ − κσ to penalize uncertain regions.",
            "由于水分子证明了单纯看集成方差会在极端域外失效，安全优化必须架设双保险：第一道门硬性要求最大 Tanimoto 相似度不低于 0.40 且重原子数不超过 36；过关后再用悲观置信下界 μ − κσ 惩罚高不确定性区域，实测 κ=2.0 时即可稳健收敛。",
            11, total
        ),
        split_slide(
            "Tree Surrogate Extrapolation Ceiling: Why DFT Loop Is Mandatory",
            fig_12_rf_ceiling(),
            code_panel(
                "09b · Exercise 09b-3: Tree Leaf Convex-Hull Test",
                '''# Train RF ONLY on low/medium PCE molecules (y < 6.0%)
mask_low = (y_train < 6.0)
rf_low = RandomForestRegressor(
    n_estimators=150, random_state=42
)
rf_low.fit(X_train[mask_low], y_train[mask_low])

# Evaluate on held-out elite OPV donors (y > 8.0%)
mask_elite = (y_test > 8.0)
preds_elite = rf_low.predict(X_test[mask_elite])
print("Pred > 6.0%:", (preds_elite > 6.0).mean())''',
                '''Held-out Elite Donors (True Mean: 9.16%):
  RF_low Pred Mean:  2.47%
  Predicted > 6.0%:  0.0%  (mathematically impossible!)''',
                badge="CELL 21", accent=CORAL, font_size=11.5
            ),
            "EXTRAPOLATION CEILING",
            "Tree models predict convex combinations of training labels (0% > 6% cutoff); active DFT/lab updates are essential.",
            "随机森林以及所有基于叶节点均值的树模型，还有一条不可逾越的数学天花板：它的预测值永远是训练标签的凸组合，绝对不可能预测出超过训练集最大值的数值！实验中只用小于 6% 的数据训练，面对 9.16% 的真实精英分子，预测超过 6% 的比例严格为 0.0%。因此必须引入真实 DFT 或湿实验闭环刷新训练集。",
            12, total
        ),
        split_slide(
            "Trap #2: Synthetic Accessibility (SA Score) Audit",
            fig_13_sa_score(),
            code_panel(
                "09b · Ertl & Schuffenhauer SA Score Filter (1..10)",
                '''from rdkit.Chem import RDConfig
import os, sys
sys.path.append(
    os.path.join(RDConfig.RDContribDir, "SA_Score")
)
import sascorer

def median_sa(smiles_list):
    scores = [sascorer.calculateScore(Chem.MolFromSmiles(s))
              for s in smiles_list]
    return float(np.median(scores))
# Practical synthesis filter: require SA Score < 4.5''',
                '''Median SA Score (1 = Easy .. 10 = Hard):
  CEP Training: 3.86 | RNN Elite-Tuned: 4.03
  Top-8 Best:   4.09 | VAE Shell-Guided: 4.24''',
                badge="CELL 22–23", accent=NAVY, font_size=11.5
            ),
            "SYNTHESIS REALITY",
            "Always audit SA Score (< 4.5) before synthesis—generative optimization tends to creep toward harder scaffolds.",
            "即使分子有效、物理性质高且没骗过代理模型，如果有机化学家在实验室根本合成不出来，一切依然归零。SA Score 基于历史可合成片段频次与立体桥环复杂度打分，我们看到各类生成模型的合成难度中位数均高于 CEP 基线 3.86，投产前务必用 4.5 阈值做过滤。",
            13, total
        ),
        summary_slide(
            "Summary: 6-Step Honest Verification Checklist for Generative Design",
            [
                ("STEPS 1–2", "Validity & Physics", ["100% RDKit valence audit", "Check aromatic rings & sp3", "Verify D–A motif physics"], NAVY),
                ("STEP 3", "Applicability Domain", ["Require Max Tanimoto >= 0.40", "Catch all-zero OOD collapse", "Guard binary bit saturation"], CORAL),
                ("STEP 4", "Pessimistic Ranking", ["Rank by LCB = μ̂ − κ·σ̂", "Respect RF convex ceiling", "Use κ ≈ 2.0 for stability"], NAVY),
                ("STEPS 5–6", "Synthesis & DFT Loop", ["Enforce SA Score < 4.5", "Check retrosynthesis route", "Run DFT / lab on Top-K"], CORAL),
            ],
            "NEXT LECTURE · 09c",
            "09c_diffusion_flow_and_crystal_generation.ipynb — Electron Microscopy SR, GAN Hallucination, DDPM & 3D Periodic Crystal Flow Matching",
            "HONEST SCIENCE",
            "Trustworthy AI discovery pairs generative exploration with AD gates, LCB penalties, SA filters, and real DFT/lab loops.",
            "最后送上材料 AI 逆向设计的六步诚实核查清单：语法价态、物理分布、适用域拦截、悲观 LCB 排序、SA 可合成性过滤，以及不可替代的 DFT 与湿实验验证闭环。下一节 09c 我们将从一维分子迈向二维电镜图像与三维周期性晶体生成！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "09b · Goal-Directed Inverse Molecular Design — AI for Materials Science",
        "Slide Overview · 09b Inverse Design & Reward Hacking",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
