#!/usr/bin/env python3
"""Build 09a · Autoencoders, SELFIES & Molecular VAEs HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · DAE & AE vs. VAE"),
    (2, "02 · SELFIES Grammar"),
    (3, "03 · MolecularVAE & ELBO"),
    (4, "04 · Latent Geometry & Prior Hole"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 09A ───────────────────────────────────────────

def fig_04_xrd_dae() -> str:
    """Slide 4: Conv1D_DAE XRD denoising, OOD impurity residual, and ROC-AUC=1.000 histogram."""
    b = []
    # Top-left: Normal Perovskite Denoising
    b.append(svg_card(12, 8, 342, 232, "In-Distribution XRD Denoising", "Cubic Perovskite (a = 3.95 Å)", NAVY))
    ox, oy, pw, ph = 42, 212, 292, 130
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    th = np.linspace(20, 80, 128)
    peaks = [(22.5, 0.55), (32.0, 1.00), (39.5, 0.35), (46.0, 0.52), (57.2, 0.42), (67.1, 0.25), (76.4, 0.20)]
    clean = np.zeros_like(th)
    for pos, amp in peaks:
        clean += amp * np.exp(-0.5 * ((th - pos) / 0.65) ** 2)
    rng = np.random.default_rng(7)
    noisy = np.clip(clean + rng.normal(0, 0.10, size=th.size), 0.0, 1.15)
    xs = [ox + ((t - 20.0) / 60.0) * pw for t in th]
    ys_n = [oy - (v / 1.18) * ph for v in noisy]
    ys_c = [oy - (v / 1.18) * ph for v in clean]
    b.append(f'<path d="{pts_to_path(xs, ys_n)}" fill="none" stroke="{BORDER}" stroke-width="1.4"/>')
    b.append(f'<path d="{pts_to_path(xs, ys_c)}" fill="none" stroke="{NAVY}" stroke-width="1.9"/>')
    b.append(f'<text x="{ox+pw-4}" y="86" text-anchor="end" font-size="10.5" fill="{MUTED}">Noisy MSE: 0.00849</text>')
    b.append(f'<text x="{ox+pw-4}" y="102" text-anchor="end" font-size="10.5" fill="{NAVY}">DAE MSE: 0.00055 (15.3×)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+18}" text-anchor="middle" font-size="10.5" fill="{MUTED}">2θ (deg, Cu Kα)</text>')

    # Top-right: OOD Impurity Peak Residual
    b.append(svg_card(366, 8, 342, 232, "OOD Impurity Residual Explosion", "Pyrochlore impurity peaks (~29.4°, 51.8°)", CORAL))
    ox2, oy2, pw2, ph2 = 396, 212, 292, 130
    b.append(f'<line x1="{ox2}" y1="{oy2}" x2="{ox2+pw2}" y2="{oy2}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox2}" y1="{oy2}" x2="{ox2}" y2="{oy2-ph2}" stroke="{INK}" stroke-width="1.1"/>')
    ood = clean + 0.78 * np.exp(-0.5 * ((th - 29.4) / 0.75) ** 2) + 0.48 * np.exp(-0.5 * ((th - 51.8) / 0.75) ** 2)
    xs2 = [ox2 + ((t - 20.0) / 60.0) * pw2 for t in th]
    ys_o = [oy2 - (v / 1.18) * ph2 for v in ood]
    ys_r = [oy2 - (v / 1.18) * ph2 for v in clean]
    # Shaded residual polygon between ood and recon
    poly_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs2, ys_o)) + " " + " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(reversed(xs2), reversed(ys_r)))
    b.append(f'<polygon points="{poly_pts}" fill="{CORAL}" fill-opacity="0.22"/>')
    b.append(f'<path d="{pts_to_path(xs2, ys_o)}" fill="none" stroke="{CORAL}" stroke-width="1.8"/>')
    b.append(f'<path d="{pts_to_path(xs2, ys_r)}" fill="none" stroke="{NAVY}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    x_imp = ox2 + ((29.4 - 20.0) / 60.0) * pw2
    b.append(f'<text x="{x_imp+6:.1f}" y="114" font-size="10.5" fill="{CORAL}">Impurity 29.4°</text>')
    b.append(f'<text x="{ox2+pw2-4}" y="86" text-anchor="end" font-size="10.5" fill="{CORAL}">Anomaly MSE: 0.04596 (82.9×)</text>')
    b.append(f'<text x="{ox2+pw2/2}" y="{oy2+18}" text-anchor="middle" font-size="10.5" fill="{MUTED}">2θ (deg) — DAE projects back to normal</text>')

    # Bottom: Zero-Label Anomaly Histogram
    b.append(svg_card(12, 254, 696, 202, "Zero-Label Unsupervised Anomaly Screening", "Observed Input-vs-Recon MSE Ratio: 6.10× · ROC-AUC = 1.0000", NAVY))
    hx, hy, hw, hh = 56, 424, 610, 96
    b.append(f'<line x1="{hx}" y1="{hy}" x2="{hx+hw}" y2="{hy}" stroke="{INK}" stroke-width="1.1"/>')
    # Normal distribution (left)
    norm_bins = [6, 24, 58, 86, 62, 28, 10]
    for i, h in enumerate(norm_bins):
        bx = hx + 20 + i * 24
        b.append(f'<rect x="{bx}" y="{hy-h}" width="20" height="{h}" rx="2" fill="{NAVY}" fill-opacity="0.72"/>')
    b.append(f'<text x="122" y="324" text-anchor="middle" font-size="11.5" fill="{NAVY}">Normal Test (n = 60)</text>')
    # Decision threshold
    b.append(f'<line x1="278" y1="{hy-hh}" x2="278" y2="{hy}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="5 3"/>')
    b.append(f'<text x="278" y="324" text-anchor="middle" font-size="11" fill="{INK}">Threshold (AUC = 1.000)</text>')
    # OOD distribution (right)
    ood_bins = [12, 34, 66, 78, 54, 32, 16]
    for i, h in enumerate(ood_bins):
        bx = hx + 330 + i * 32
        b.append(f'<rect x="{bx}" y="{hy-h}" width="26" height="{h}" rx="2" fill="{CORAL}" fill-opacity="0.72"/>')
    b.append(f'<text x="510" y="324" text-anchor="middle" font-size="11.5" fill="{CORAL}">OOD Phases (n = 100 · 6.10× MSE)</text>')
    b.append(f'<text x="{hx+hw/2}" y="{hy+20}" text-anchor="middle" font-size="11" fill="{MUTED}">Reconstruction MSE (Noisy Input vs. Conv1D_DAE Output) →</text>')
    return svg_wrap("\n".join(b))


def fig_05_ae_vs_vae() -> str:
    """Slide 5: ToyLatent2D Deterministic AE Swiss-Cheese voids vs VAE N(0,I) cloud."""
    b = []
    # Left panel: Deterministic AE
    b.append(svg_card(12, 8, 342, 448, "(a) Deterministic AE (kl = 0.0)", "Unbounded coordinates + Swiss-Cheese voids", CORAL))
    cx1, cy1, sc1 = 183, 258, 22.0
    b.append(f'<line x1="42" y1="{cy1}" x2="324" y2="{cy1}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="{cx1}" y1="90" x2="{cx1}" y2="424" stroke="{BORDER}" stroke-width="1"/>')
    # 2-sigma prior circle (small inside arbitrary AE range)
    b.append(f'<circle cx="{cx1}" cy="{cy1}" r="{2.0*sc1:.1f}" fill="{NAVY_TINT}" fill-opacity="0.25" stroke="{NAVY}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{cx1}" y="{cy1-2.0*sc1-6:.1f}" text-anchor="middle" font-size="10" fill="{NAVY}">2σ N(0,I)</text>')
    # Scattered clusters far outside 2-sigma circle
    rng = np.random.default_rng(11)
    ae_clusters = [(-4.2, -3.5, NAVY, "Perovskite"), (4.0, -2.6, CORAL, "Rocksalt"), (0.8, 4.4, NAVY_MID, "Fluorite")]
    for mx, my, col, lbl in ae_clusters:
        pxs = mx + rng.normal(0, 0.55, 28)
        pys = my + rng.normal(0, 0.55, 28)
        for px, py in zip(pxs, pys):
            b.append(f'<circle cx="{cx1+px*sc1:.1f}" cy="{cy1-py*sc1:.1f}" r="3.0" fill="{col}" fill-opacity="0.68"/>')
        b.append(f'<text x="{cx1+mx*sc1:.1f}" y="{cy1-my*sc1-18:.1f}" text-anchor="middle" font-size="10.5" fill="{col}">{lbl}</text>')
    # Swiss-Cheese void callout (placed cleanly in upper-left gap away from Perovskite & Fluorite)
    b.append(f'<rect x="44" y="148" width="124" height="32" rx="6" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="106" y="168" text-anchor="middle" font-size="10.5" fill="{CORAL}">Swiss-Cheese Void</text>')
    b.append(f'<line x1="126" y1="180" x2="146" y2="216" stroke="{CORAL}" stroke-width="1.2" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="183" y="440" text-anchor="middle" font-size="11" fill="{CORAL}">&gt;2× higher Prior NN distance (fails completeness)</text>')

    # Right panel: Probabilistic VAE
    b.append(svg_card(366, 8, 342, 448, "(b) Probabilistic VAE (kl_weight = 0.08)", "Clusters packed inside N(0, I) prior", NAVY))
    cx2, cy2, sc2 = 537, 258, 52.0
    b.append(f'<line x1="396" y1="{cy2}" x2="678" y2="{cy2}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="{cx2}" y1="90" x2="{cx2}" y2="424" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<circle cx="{cx2}" cy="{cy2}" r="{2.0*sc2:.1f}" fill="{NAVY_TINT}" fill-opacity="0.22" stroke="{NAVY}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    b.append(f'<circle cx="{cx2}" cy="{cy2}" r="{1.0*sc2:.1f}" fill="none" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 3"/>')
    b.append(f'<text x="{cx2}" y="{cy2-2.0*sc2-8:.1f}" text-anchor="middle" font-size="10.5" fill="{NAVY}">2σ Prior Boundary N(0, I)</text>')
    vae_clusters = [(-0.85, -0.55, NAVY, "Perovskite"), (0.90, -0.45, CORAL, "Rocksalt"), (0.05, 0.95, NAVY_MID, "Fluorite")]
    for mx, my, col, lbl in vae_clusters:
        pxs = mx + rng.normal(0, 0.28, 30)
        pys = my + rng.normal(0, 0.28, 30)
        for px, py in zip(pxs, pys):
            b.append(f'<circle cx="{cx2+px*sc2:.1f}" cy="{cy2-py*sc2:.1f}" r="3.2" fill="{col}" fill-opacity="0.72"/>')
        b.append(f'<text x="{cx2+mx*sc2:.1f}" y="{cy2-my*sc2-22:.1f}" text-anchor="middle" font-size="10.5" fill="{col}">{lbl}</text>')
    b.append(f'<text x="537" y="440" text-anchor="middle" font-size="11" fill="{NAVY}">Smooth transitions + compact N(0, I) coverage</text>')
    return svg_wrap("\n".join(b))


def fig_07_selfies_grammar() -> str:
    """Slide 7: RDKit Thiophene & BTBT + 500-trial mutation bar chart (20.4% vs 100.0%)."""
    b = []
    # Top card: RDKit structures + token logic
    b.append(svg_card(12, 8, 696, 260, "Formal Valence Grammar: SMILES vs. SELFIES",
                      "Length-indexed [Branch1] & [Ring1] eliminate unmatched parentheses and ring numbers", NAVY))
    # Thiophene box
    b.append(f'<rect x="30" y="74" width="290" height="176" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="175" y="96" text-anchor="middle" font-size="12" fill="{NAVY}">Thiophene (c1ccsc1)</text>')
    b.append(rdkit_svg_group("c1ccsc1", 105, 98, 140, 100, bond_len=20, stroke_color=NAVY))
    b.append(f'<text x="175" y="216" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">[C][C][=C][S][C][=Ring1][Branch1]</text>')
    b.append(f'<text x="175" y="236" text-anchor="middle" font-size="10" fill="{MUTED}">Relative ring index (no unclosed 1..9)</text>')

    # BTBT box
    b.append(f'<rect x="340" y="74" width="350" height="176" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="515" y="96" text-anchor="middle" font-size="12" fill="{CORAL}">BTBT Organic Semiconductor</text>')
    b.append(rdkit_svg_group("c1ccc2c(c1)sc1c3ccccc3sc21", 390, 96, 250, 108, bond_len=19, stroke_color=INK))
    b.append(f'<text x="515" y="216" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">26 SELFIES tokens · 100% valence safe</text>')
    b.append(f'<text x="515" y="236" text-anchor="middle" font-size="10" fill="{MUTED}">Overflow valence bonds auto-downgraded by FSM</text>')

    # Bottom card: 500-Trial Single-Token Mutation Bar Chart
    b.append(svg_card(12, 284, 696, 172, "500-Trial Single-Token Random Mutation on BTBT (random.seed(0))",
                      "Simulates noisy parallel non-autoregressive VAE argmax decoding", CORAL))
    # SMILES bar
    b.append(f'<text x="148" y="370" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">SMILES</text>')
    b.append(f'<rect x="162" y="352" width="{0.204*450:.1f}" height="26" rx="4" fill="{CORAL}" fill-opacity="0.82"/>')
    b.append(f'<text x="{172+0.204*450:.1f}" y="370" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">20.4% valid (79.6% syntax crash)</text>')
    # SELFIES bar
    b.append(f'<text x="148" y="418" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">SELFIES</text>')
    b.append(f'<rect x="162" y="400" width="450" height="26" rx="4" fill="{NAVY}" fill-opacity="0.84"/>')
    b.append(f'<text x="620" y="418" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">100.0%</text>')
    return svg_wrap("\n".join(b))


def fig_08_cep_tokenization() -> str:
    """Slide 8: CEP Row 0 RDKit molecule + 62 x 24 one-hot tensor encoding."""
    b = []
    # Left card: CEP Row 0 molecule
    b.append(svg_card(12, 8, 300, 448, "Harvard CEP Row 0", "29,978 OPV donors · PCE = 3.60%", NAVY))
    cep0 = "c1cc2c3cocc3c3c4[SiH2]C(=Cc4ncc3c2[se]1)c1scc2C=CCc12"
    b.append(rdkit_svg_group(cep0, 28, 92, 268, 210, bond_len=19, stroke_color=NAVY))
    b.append(f'<rect x="30" y="320" width="264" height="114" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="162" y="344" text-anchor="middle" font-size="11.5" fill="{NAVY}">Dataset Composition</text>')
    b.append(f'<text x="162" y="368" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Total: 29,978 molecules</text>')
    b.append(f'<text x="162" y="390" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Train: 26,978 | Test: 3,000</text>')
    b.append(f'<text x="162" y="414" text-anchor="middle" font-size="11" fill="{MUTED}">Includes SiH₂ &amp; Se heterocycles</text>')

    # Right card: 62 x 24 One-Hot Matrix
    b.append(svg_card(326, 8, 382, 448, "Fixed-Shape One-Hot Encoding", "max_len = 62 tokens × 24 vocab = 1,488 dims", CORAL))
    tokens = ["[C]", "[=C]", "[S]", "[SiH2]", "[Se]", "...", "[nop]"]
    vocab_sample = ["[nop]", "[Se]", "[=C]", "[C]", "[S]", "[SiH2]"]
    gx, gy = 398, 96
    cw, ch = 46, 26
    for j, v in enumerate(vocab_sample):
        b.append(f'<text x="{gx + j*cw + cw/2:.1f}" y="{gy-8}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{v}</text>')
    hot_cols = [3, 2, 4, 5, 1, 0, 0]
    for i, tk in enumerate(tokens):
        ry = gy + i * ch
        b.append(f'<text x="{gx-8}" y="{ry+17}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">p{i}: {tk}</text>')
        for j in range(6):
            is_hot = (j == hot_cols[i])
            is_pad = (i >= 5 and j == 0)
            col = CORAL if is_pad else (NAVY if is_hot else BORDER)
            fill = CORAL_TINT if is_pad else (NAVY_TINT if is_hot else WHITE)
            b.append(f'<rect x="{gx+j*cw+2}" y="{ry+2}" width="{cw-4}" height="{ch-4}" rx="3" fill="{fill}" stroke="{col}" stroke-width="1"/>')
            b.append(f'<text x="{gx+j*cw+cw/2:.1f}" y="{ry+17}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{"1" if is_hot else "0"}</text>')

    # Arrow down to flattened vector
    b.append(f'<line x1="517" y1="292" x2="517" y2="338" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="530" y="320" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">.reshape(-1)</text>')
    b.append(f'<rect x="352" y="346" width="330" height="86" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="517" y="374" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">X.shape = (29978, 1488)</text>')
    b.append(f'<text x="517" y="398" text-anchor="middle" font-size="11" fill="{INK}">Mean length = 46.4 · Padded with [nop]</text>')
    b.append(f'<text x="517" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">All 62 positions decoded in 1 parallel step</text>')
    return svg_wrap("\n".join(b))


def fig_10_vae_reparam() -> str:
    """Slide 10: MolecularVAE architecture + Reparameterization Trick gradient flow."""
    b = []
    b.append(svg_card(12, 8, 696, 280, "MolecularVAE (1,887,440 params) & The Reparameterization Trick",
                      "Move stochasticity into parameter-free ε ~ N(0, I) so gradients reach the encoder", NAVY))

    # Encoder box
    b.append(f'<rect x="28" y="96" width="128" height="104" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="92" y="122" text-anchor="middle" font-size="12.5" fill="{NAVY}">Encoder</text>')
    b.append(f'<text x="92" y="144" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">1488 → 512 → 256</text>')
    b.append(f'<text x="92" y="168" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">Linear + ReLU</text>')

    # Split to mu and logvar
    b.append(f'<line x1="156" y1="130" x2="206" y2="108" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="156" y1="166" x2="206" y2="188" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    b.append(f'<rect x="212" y="84" width="96" height="44" rx="7" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="260" y="111" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">μ (128D)</text>')

    b.append(f'<rect x="212" y="166" width="96" height="44" rx="7" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="260" y="193" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">log σ² (128D)</text>')

    # Blocked direct sampling vs Reparameterization node
    b.append(f'<rect x="336" y="124" width="176" height="58" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="424" y="147" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">z = μ + σ ⊙ ε</text>')
    b.append(f'<text x="424" y="168" text-anchor="middle" font-size="10.5" fill="{INK}">σ = exp(0.5 · log σ²)</text>')
    b.append(f'<line x1="308" y1="106" x2="344" y2="136" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="308" y1="188" x2="344" y2="164" stroke="{CORAL}" stroke-width="1.3" marker-end="url(#aCoral)"/>')

    # External noise eps
    b.append(f'<rect x="356" y="218" width="136" height="42" rx="7" fill="{WHITE}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="4 3"/>')
    b.append(f'<text x="424" y="243" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">ε ~ N(0, I)</text>')
    b.append(f'<line x1="424" y1="218" x2="424" y2="188" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#aSlate)"/>')

    # Decoder box
    b.append(f'<line x1="512" y1="153" x2="550" y2="153" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="556" y="96" width="136" height="104" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="624" y="122" text-anchor="middle" font-size="12.5" fill="{CORAL}">Decoder</text>')
    b.append(f'<text x="624" y="144" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">128 → 256 → 512</text>')
    b.append(f'<text x="624" y="168" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">→ logits (62 × 24)</text>')

    # Backprop arrow
    b.append(f'<path d="M 556 76 L 142 76" fill="none" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="349" y="69" text-anchor="middle" font-size="10.5" fill="{CORAL}">✓ Backprop gradients flow smoothly around ε</text>')

    # Bottom card: ELBO equation
    b.append(svg_card(12, 302, 696, 154, "β-VAE Objective (ELBO) & Analytic KL Divergence", None, CORAL))
    b.append(f'<rect x="34" y="362" width="320" height="76" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="194" y="388" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">L = CE(x, x̂) + β · D_KL(q(z|x) || N(0,I))</text>')
    b.append(f'<text x="194" y="416" text-anchor="middle" font-size="11" fill="{MUTED}">Per-molecule sum cross-entropy + β·KL</text>')

    b.append(f'<rect x="370" y="362" width="316" height="76" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="528" y="388" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">D_KL = -½ Σ (1 + log σ² - μ² - σ²)</text>')
    b.append(f'<text x="528" y="416" text-anchor="middle" font-size="11" fill="{MUTED}">Closed-form exact Gaussian KL (no sampling)</text>')
    return svg_wrap("\n".join(b))


def fig_11_training_recon() -> str:
    """Slide 11: Training curves with Epoch 13 KL warm-up + RDKit original vs recon pair."""
    b = []
    # Top-left: Recon Loss (exact 40-epoch history from data/cep_vae.pt)
    b.append(svg_card(12, 8, 342, 224, "Reconstruction Cross-Entropy", "40 Epochs (cep_vae.pt) · β_max = 0.05", NAVY))
    ox, oy, pw, ph = 54, 206, 280, 124
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    ep = np.linspace(1, 40, 40)
    ce = [
        112.81, 94.82, 77.71, 60.67, 45.45, 35.50, 29.52, 25.42, 22.29, 19.87,
        18.08, 16.62, 15.30, 14.14, 13.02, 12.12, 11.30, 10.55, 9.85, 9.27,
        8.66, 8.22, 7.73, 7.31, 6.93, 6.55, 6.22, 5.91, 5.61, 5.33,
        5.09, 4.92, 4.67, 4.41, 4.23, 4.11, 3.90, 3.79, 3.63, 3.44,
    ]
    xs = [ox + ((e - 1) / 39.0) * pw for e in ep]
    ys = [oy - (v / 125.0) * ph for v in ce]
    b.append(f'<path d="{pts_to_path(xs, ys)}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    x13 = ox + (12.0 / 39.0) * pw
    b.append(f'<line x1="{x13:.1f}" y1="{oy-ph}" x2="{x13:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{x13+5:.1f}" y="102" font-size="10" fill="{CORAL}">Epoch 13 warm-up end</text>')
    b.append(f'<text x="{ox+pw-4}" y="176" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{NAVY}">112.8 → 3.44</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+18}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Epoch (1..40)</text>')

    # Top-right: KL Divergence curve (exact 40-epoch history from data/cep_vae.pt)
    b.append(svg_card(366, 8, 342, 224, "KL Divergence & Warm-up Schedule", "Linear β ramp prevents posterior collapse", CORAL))
    ox2, oy2, pw2, ph2 = 408, 206, 280, 124
    b.append(f'<line x1="{ox2}" y1="{oy2}" x2="{ox2+pw2}" y2="{oy2}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox2}" y1="{oy2}" x2="{ox2}" y2="{oy2-ph2}" stroke="{INK}" stroke-width="1.1"/>')
    kl = [
        20.80, 71.61, 117.01, 143.39, 161.17, 161.77, 154.45, 147.07, 138.97, 131.80,
        125.56, 119.66, 114.49, 112.39, 110.91, 109.55, 108.03, 107.17, 106.11, 104.96,
        104.08, 103.68, 102.50, 101.85, 101.13, 100.68, 99.95, 99.25, 98.38, 97.74,
        97.04, 96.19, 95.50, 94.75, 93.76, 93.05, 92.48, 91.82, 91.19, 90.19,
    ]
    xs2 = [ox2 + ((e - 1) / 39.0) * pw2 for e in ep]
    ys2 = [oy2 - (v / 180.0) * ph2 for v in kl]
    b.append(f'<path d="{pts_to_path(xs2, ys2)}" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')
    x13_2 = ox2 + (12.0 / 39.0) * pw2
    b.append(f'<line x1="{x13_2:.1f}" y1="{oy2-ph2}" x2="{x13_2:.1f}" y2="{oy2}" stroke="{NAVY}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{x13_2+5:.1f}" y="96" font-size="10" fill="{NAVY}">Full β = 0.05 active</text>')
    b.append(f'<text x="{ox2+pw2-4}" y="176" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{CORAL}">20.8 → 161.8 → 90.2</text>')
    b.append(f'<text x="{ox2+pw2/2}" y="{oy2+18}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Epoch (1..40)</text>')

    # Bottom card: RDKit Original vs Reconstructed Heteroatom Swap
    b.append(svg_card(12, 246, 696, 210, "Parallel Argmax Reconstruction: Topology Preserved, Local Heteroatom Swaps",
                      "Test Validity: 0.987 (98.7%) · Exact Canonical Match: 0.179 (17.9%)", NAVY))
    # Original molecule
    b.append(f'<rect x="34" y="308" width="278" height="132" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="173" y="328" text-anchor="middle" font-size="11.5" fill="{NAVY}">Original Test Molecule</text>')
    b.append(rdkit_svg_group("c1ccc2c(c1)sc1c3ccccc3sc21", 62, 330, 222, 86, bond_len=18, stroke_color=NAVY))
    b.append(f'<text x="173" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">Fused S-S core (BTBT scaffold)</text>')

    # Arrow
    b.append(f'<line x1="318" y1="374" x2="394" y2="374" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="356" y="362" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">argmax</text>')

    # Reconstructed (S -> O heteroatom swap illustration)
    b.append(f'<rect x="402" y="308" width="286" height="132" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="545" y="328" text-anchor="middle" font-size="11.5" fill="{CORAL}">Reconstructed (Heteroatom Swap)</text>')
    b.append(rdkit_svg_group("c1ccc2c(c1)oc1c3ccccc3sc21", 434, 330, 222, 86, bond_len=18, stroke_color=CORAL))
    b.append(f'<text x="545" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">Same conjugated core · 1 local S → O swap</text>')
    return svg_wrap("\n".join(b))


def fig_13_lerp_slerp() -> str:
    """Slide 13: 128D Hyperspherical Lerp Collapse (0.707r) vs Slerp + Trajectory & RDKit Endpoints."""
    b = []
    # Top-left: 2D cross-section of 128D sphere
    b.append(svg_card(12, 8, 342, 260, "128D Hypersphere Cross-Section", "Orthogonal z_A, z_B (90°): Lerp dips to 0.707r", CORAL))
    cx, cy, r_shell = 183, 186, 86.0
    # Outer data shell
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r_shell:.1f}" fill="none" stroke="{NAVY}" stroke-width="1.8" stroke-dasharray="5 3"/>')
    # Inner empty cavity
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{0.707*r_shell:.1f}" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.1" stroke-dasharray="3 3"/>')
    b.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="10.5" fill="{CORAL}">Empty Cavity</text>')
    b.append(f'<text x="{cx}" y="{cy+18}" text-anchor="middle" font-size="10" fill="{MUTED}">r / √2 ≈ 0.707r</text>')
    # z_A at (-45 deg -> top-left) and z_B at (+45 deg -> top-right)
    ax, ay = cx - r_shell * math.cos(math.pi / 4), cy - r_shell * math.sin(math.pi / 4)
    bx, by = cx + r_shell * math.cos(math.pi / 4), cy - r_shell * math.sin(math.pi / 4)
    # Lerp straight line
    b.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{CORAL}" stroke-width="2.0" stroke-dasharray="4 3"/>')
    b.append(f'<circle cx="{cx}" cy="{ay:.1f}" r="4.5" fill="{CORAL}"/>')
    b.append(f'<text x="{cx}" y="{ay+16:.1f}" text-anchor="middle" font-size="10" fill="{CORAL}">Lerp Mid</text>')
    # Slerp arc along top
    b.append(f'<path d="M {ax:.1f} {ay:.1f} A {r_shell:.1f} {r_shell:.1f} 0 0 1 {bx:.1f} {by:.1f}" fill="none" stroke="{NAVY}" stroke-width="2.4"/>')
    b.append(f'<circle cx="{cx}" cy="{cy-r_shell:.1f}" r="4.5" fill="{NAVY}"/>')
    b.append(f'<text x="{cx}" y="{cy-r_shell-8:.1f}" text-anchor="middle" font-size="10.5" fill="{NAVY}">Slerp Arc (r = const)</text>')
    # Endpoints
    b.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="5" fill="{NAVY}"/>')
    b.append(f'<text x="{ax-12:.1f}" y="{ay-6:.1f}" text-anchor="end" font-size="11" fill="{INK}">z_A</text>')
    b.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5" fill="{NAVY}"/>')
    b.append(f'<text x="{bx+12:.1f}" y="{by-6:.1f}" font-size="11" fill="{INK}">z_B</text>')

    # Top-right: Norm & Aromatic Rings along t=0..1
    b.append(svg_card(366, 8, 342, 260, "Norm & Aromatic Rings Along t ∈ [0, 1]", "Slerp preserves shell radius & conjugated rings", NAVY))
    ox, oy, pw, ph = 412, 224, 274, 128
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    ts = np.linspace(0, 1, 25)
    # Slerp norm ~ 8.5 constant; Lerp norm dips to 0.707*8.5 = 6.01 at t=0.5
    r_slerp = 8.4 + 0.3 * ts
    r_lerp = np.sqrt(((1 - ts) * 8.4) ** 2 + (ts * 8.7) ** 2)
    xs_t = [ox + t * pw for t in ts]
    ys_sl = [oy - ((r - 4.0) / 6.0) * ph for r in r_slerp]
    ys_le = [oy - ((r - 4.0) / 6.0) * ph for r in r_lerp]
    b.append(f'<path d="{pts_to_path(xs_t, ys_sl)}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    b.append(f'<path d="{pts_to_path(xs_t, ys_le)}" fill="none" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="5 3"/>')
    b.append(f'<text x="{ox+pw/2}" y="{oy-ph+18}" text-anchor="middle" font-size="10.5" fill="{NAVY}">Slerp ||z(t)||₂ ≈ 8.5 (rings kept)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy-28}" text-anchor="middle" font-size="10.5" fill="{CORAL}">Lerp dips to ~6.0 (rings lost)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+20}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Interpolation step t (0 → 1)</text>')

    # Bottom card: Endpoint structures + PCA note
    b.append(svg_card(12, 282, 696, 174, "Representative CEP Endpoints & PCA Variance Note",
                      "2D PCA captures 14.3% variance ([0.075, 0.068]): size stratifies locally, PCE spreads globally", NAVY))
    b.append(rdkit_svg_group("c1cc2c3cocc3c3c4[SiH2]C(=Cc4ncc3c2[se]1)c1scc2C=CCc12", 42, 342, 220, 100, bond_len=17, stroke_color=NAVY))
    b.append(f'<line x1="274" y1="392" x2="438" y2="392" stroke="{NAVY}" stroke-width="1.8" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="356" y="380" text-anchor="middle" font-size="11.5" fill="{NAVY}">Slerp(z_A, z_B, t)</text>')
    b.append(f'<text x="356" y="410" text-anchor="middle" font-size="10.5" fill="{MUTED}">8-step great-circle arc</text>')
    b.append(rdkit_svg_group("c1ccc(s1)-c1ncc(-c2ccc(nc2)-c2scc3sccc23)c2nsnc12", 456, 342, 220, 100, bond_len=17, stroke_color=CORAL))
    return svg_wrap("\n".join(b))


def fig_14_prior_hole() -> str:
    """Slide 14: 3-Shell radial density diagnosis + 6-metric comparison table."""
    b = []
    # Top card: 3-Shell radial distribution in R^128
    b.append(svg_card(12, 8, 696, 226, "The Prior Hole in R¹²⁸: Three Disjoint Radial Shells",
                      "Gaussian mass concentrates near √d = √128 ≈ 11.3, leaving encoded CEP data on a thin shell at 8.5", CORAL))
    ox, oy, pw, ph = 58, 206, 616, 118
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    r_grid = np.linspace(3.5, 14.5, 160)
    def px(r): return ox + ((r - 3.5) / 11.0) * pw
    # 3 radial shells: Inner Lerp (~6.1), CEP Encoded (~8.5), Prior N(0,I) (~11.3)
    p_inner = 0.68 * np.exp(-0.5 * ((r_grid - 6.1) / 0.55) ** 2)
    p_cep   = 1.00 * np.exp(-0.5 * ((r_grid - 8.5) / 0.65) ** 2)
    p_prior = 0.92 * np.exp(-0.5 * ((r_grid - 11.3) / 0.72) ** 2)

    for arr, col, fill, lbl, r_peak, y_lbl in [
        (p_inner, CORAL, CORAL_TINT, "Inner Cavity (~6.1)", 6.1, 112),
        (p_cep,   NAVY,  NAVY_TINT,  "Encoded CEP (~8.5)",  8.5,  76),
        (p_prior, MUTED, BORDER,     "Prior N(0,I) (~11.3)", 11.3, 102),
    ]:
        xs = [px(r) for r in r_grid]
        ys = [oy - v * ph for v in arr]
        poly = f"{xs[0]:.1f},{oy} " + " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys)) + f" {xs[-1]:.1f},{oy}"
        b.append(f'<polygon points="{poly}" fill="{fill}" fill-opacity="0.55"/>')
        b.append(f'<path d="{pts_to_path(xs, ys)}" fill="none" stroke="{col}" stroke-width="2.0"/>')
        b.append(f'<text x="{px(r_peak):.1f}" y="{y_lbl}" text-anchor="middle" font-size="11" fill="{col}">{lbl}</text>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+20}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Euclidean Radius ||z||₂ in 128D Latent Space</text>')

    # Bottom card: 6-Metric Reality Check Table
    b.append(svg_card(12, 248, 696, 208, "String Metrics vs. Chemical Reality (n = 1,000 Samples)",
                      "High Validity (92.2%) & Novelty (100%) hide severe aromatic-ring collapse in global prior", NAVY))
    headers = ["Source", "Validity", "Nov./NonId", "Heavy Atoms", "Arom. Rings", "sp3 C Frac"]
    rows = [
        ("CEP Training Data",         "—",      "—",      "27.48", "5.73", "0.02", INK),
        ("Global Prior N(0, I)",      "0.922",  "1.000",  "21.44", "0.36", "0.24", CORAL),
        ("Local Seed (σ = 0.3)",      "0.987*", "0.927*", "26.17", "4.09", "0.07", NAVY),
    ]
    col_x = [40, 244, 326, 414, 514, 616]
    for cx_i, hd in zip(col_x, headers):
        b.append(f'<text x="{cx_i}" y="318" font-size="11" fill="{MUTED}">{hd}</text>')
    b.append(f'<line x1="32" y1="326" x2="688" y2="326" stroke="{BORDER}" stroke-width="1"/>')
    for idx, (src, val, nov, ha, ar, sp3, col) in enumerate(rows):
        ry = 352 + idx * 31
        if col == CORAL:
            b.append(f'<rect x="30" y="{ry-19}" width="660" height="27" rx="5" fill="{CORAL_TINT}" fill-opacity="0.7"/>')
        elif col == NAVY:
            b.append(f'<rect x="30" y="{ry-19}" width="660" height="27" rx="5" fill="{NAVY_TINT}" fill-opacity="0.45"/>')
        vals = [src, val, nov, ha, ar, sp3]
        for cx_i, v in zip(col_x, vals):
            b.append(f'<text x="{cx_i}" y="{ry}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{v}</text>')
    b.append(f'<text x="360" y="444" text-anchor="middle" font-size="9.8" fill="{MUTED}">*Local Valid (0.987) &amp; non-identical (0.927 = 1 − 0.073) from n = 300 sweep; means from n = 1,000</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 09A",
            "Autoencoders, SELFIES & Molecular VAEs",
            "Unsupervised XRD Anomaly Detection, 100% Valid Grammar & 128D Latent Geometry",
            "Companion Notebook: 09a_autoencoders_and_molecular_vae.ipynb",
            "欢迎来到第 09 章《生成式材料模型》的第一节 09a。从这一讲开始，我们正式从预测已知材料性质的判别式模型 p(y|x)，跨入主动创造新材料的生成式模型 p(x)。本节将串起一维 XRD 去噪异常检测、100% 合法的 SELFIES 分子语法、β-VAE 概率潜空间以及 128 维超球面几何与先验空洞诊断。",
            total
        ),
        roadmap_slide(
            "Lecture 09a Roadmap: Bottles, Grammars & Hyperspheres",
            [
                ("PART 01", "DAE & AE vs. VAE", ["Conv1D_DAE XRD denoising", "Zero-label OOD (AUC=1.000)", "Deterministic AE voids", "KL cloud regularization"], NAVY),
                ("PART 02", "SELFIES Grammar", ["SMILES bracket fragility", "Finite-state valence rules", "500-trial mutation: 100%", "CEP (29,978 × 1,488)"], CORAL),
                ("PART 03", "MolecularVAE & ELBO", ["ELBO & analytic KL term", "Reparameterization z=μ+σε", "Epoch 13 KL warm-up", "98.7% valid reconstruction"], NAVY),
                ("PART 04", "128D Geometry & Holes", ["Lerp collapse to 0.707r", "Great-circle Slerp arc", "Prior hole at √128 ≈ 11.3", "Local sampling (σ = 0.3)"], CORAL),
            ],
            "GOAL",
            "Bridge unsupervised anomaly detection to continuous molecular latent spaces—and diagnose why prior sampling still fails.",
            "09a 节分为四大模块：第一部分用一维卷积去噪自编码器做 XRD 降噪与零标签杂相报警，并揭秘普通 AE 为何不能当生成器；第二部分引入 100% 合法的 SELFIES 形式语法编码哈佛 CEP 数据库；第三部分推导 β-VAE 与重参数化技巧；第四部分深入 128 维球壳几何，用 Slerp 修复直线插值塌陷并拆解先验空洞陷阱。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Unsupervised DAE & The AE vs. VAE Divide",
            "Information bottlenecks for XRD screening and why deterministic AEs fail to generate",
            "Conv1D_DAE (latent=8) · Zero-label ROC-AUC 1.000 · ToyLatent2D Swiss-Cheese voids",
            PARTS,
            "第一部分首先展示无监督去噪自编码器的物理威力——只需正常钙钛矿样本就能同时降噪并揪出杂相峰，随后对比普通 AE 与概率 VAE 的潜空间本质差异。",
            3, total
        ),
        split_slide(
            "Conv1D DAE: XRD Denoising & Zero-Label Anomaly Screen",
            fig_04_xrd_dae(),
            code_panel(
                "09a · Conv1D_DAE on Perovskite XRD",
                '''# Bottleneck: 128 bins -> 8D latent -> 128 bins
class Conv1D_DAE(nn.Module):
    def __init__(self, latent_dim=8):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Conv1d(1, 16, 5, 2, 2), nn.ReLU(),
            nn.Conv1d(16, 32, 5, 2, 2), nn.ReLU(),
            nn.Flatten(), nn.Linear(32 * 32, latent_dim),
        )
        # Transpose-conv decoder reconstructs clean XRD

# Unsupervised inference (zero anomaly labels)
mse_norm = ((recon_norm - x_norm_noisy)**2).mean(dim=1)
mse_ood  = ((recon_ood  - x_ood_noisy)**2).mean(dim=1)''',
                '''Denoising MSE: Noisy 0.00849 -> DAE 0.00055 (15.3x)
Clean Recon MSE: Norm 0.00055 vs OOD 0.04596 (82.9x)
Zero-Label Screen: Ratio 6.10x | ROC-AUC = 1.0000''',
                badge="CELL 07", accent=NAVY, font_size=11.5
            ),
            "BOTTLENECK PHYSICS",
            "Random noise cannot squeeze through an 8D bottleneck trained on cubic perovskites—so OOD impurity peaks explode reconstruction MSE (AUC = 1.000).",
            "在 8 维信息瓶颈的压缩下，随机探测器散粒噪声没有结构规律，无法通过瓶颈，因此去噪误差比原始噪声降低 15.3 倍；而遇到训练集中从未见过的焦绿石杂相峰时，解码器只能输出正常钙钛矿图谱，导致重构误差飙升 6.10 倍，零标签异常检测 AUC 高达 1.0000。",
            4, total
        ),
        split_slide(
            "Why Deterministic AE Fails as a Generator: Swiss-Cheese Voids",
            fig_05_ae_vs_vae(),
            code_panel(
                "09a · ToyLatent2D (Perovskite/Rocksalt/Fluorite)",
                '''# Same encoder/decoder, only kl_weight toggles AE vs VAE
def train_toy(variational: bool, kl_weight=0.08):
    model = ToyLatent2D(variational=variational)
    B = len(x_batch)
    for epoch in range(90):
        recon, mu, lv = model(x_batch)
        rec = F.mse_loss(recon, x_batch, reduction="sum") / B
        kl = -0.5 * torch.sum(1 + lv - mu**2 - lv.exp()) / B
        loss = rec + (kl_weight * kl if variational else 0.0)
        loss.backward(); opt.step()

# AE: unbounded scatter | VAE: packed inside N(0, I)''',
                '''AE  -> unbounded coords far outside 2-sigma circle
VAE -> smooth clouds inside N(0,I); >2x lower Prior NN''',
                badge="CELL 10", accent=CORAL, font_size=11.5
            ),
            "COMPLETENESS & CONTINUITY",
            "Deterministic AEs leave unmapped 'Swiss-Cheese' voids; VAEs enforce probability clouds + KL regularization so random draws decode smoothly.",
            "普通自编码器只在乎把训练样本压缩再还原，潜空间坐标任意漂移且中间充满“瑞士奶酪空洞”，随便采样一个坐标就会解码出毫无意义的乱码。VAE 通过把每个分子编码成高斯云团并施加 KL 散度约束，逼迫潜空间紧致地聚拢在标准正态分布内部。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "SELFIES: 100% Valence-Valid Molecular Grammar",
            "Why parallel non-autoregressive VAEs crash on SMILES—and how finite-state SELFIES solves syntax",
            "Thiophene & BTBT · 500-trial mutation (20.4% vs 100.0%) · CEP (29,978 × 1,488)",
            PARTS,
            "第二部分直击化学分子生成的核心工程难题：如果并行解码器一次性吐出全部字符，SMILES 的括号和环号几乎必然崩溃。为此我们引入 100% 化合价合法的 SELFIES 形式语法。",
            6, total
        ),
        split_slide(
            "SMILES Fragility vs. SELFIES Finite-State Grammar",
            fig_07_selfies_grammar(),
            code_panel(
                "09a · 500-Trial Single-Token Mutation Test",
                '''import random, selfies as sf
from rdkit import Chem

btbt = "c1ccc2c(c1)sc1c3ccccc3sc21"
btbt_sf = sf.encoder(btbt)  # finite-state valence tokens
tokens = list(sf.split_selfies(btbt_sf))
alphabet = sorted(set(tokens) | {"[C]", "[N]", "[O]", "[S]"})

random.seed(0)
# Mutate 1 random character in SMILES vs 1 token in SELFIES
# Run 500 trials and check Chem.MolFromSmiles(...) is not None''',
                '''500-trial single-token mutation on BTBT:
  SMILES  valid rate:  20.4%  (398 syntax crashes!)
  SELFIES valid rate: 100.0%  (0 crashes)''',
                badge="CELL 14–15", accent=NAVY, font_size=11.5
            ),
            "VALIDITY ≠ REALISM",
            "SELFIES eliminates syntax crashes via a valence state machine (100% valid under mutation), but valence validity does not guarantee realistic materials.",
            "SMILES 依赖成对的括号和数字来闭合环，哪怕随机改动一个字符，500 次实验里就有近八成直接语法崩溃，有效率仅 20.4%。SELFIES 用有限状态机追踪原子剩余化合价并采用相对索引，单点随机突变仍保持 100.0% 合法——但请注意，“语法合法”不等于“材料合理”。",
            7, total
        ),
        split_slide(
            "Tokenizing Harvard CEP (N = 29,978) for Parallel Decoding",
            fig_08_cep_tokenization(),
            code_panel(
                "09a · Encoding Harvard CEP into 1,488D Tensors",
                '''import pandas as pd, torch
import torch.nn.functional as F

df = pd.read_csv("data/cep.csv")  # 29,978 OPV donors
sf_list = [sf.encoder(s) for s in df["smiles"]]
alphabet = ["[nop]"] + sorted(
    sf.get_alphabet_from_selfies(sf_list) - {"[nop]"}
)  # 24 unique tokens, max_len = 62 (mean = 46.4)

idx_mat = encode_padded(sf_list, alphabet, max_len=62)
X = F.one_hot(idx_mat, num_classes=24).float()
X = X.reshape(len(df), -1)  # shape: (29978, 1488)
print("X.shape:", tuple(X.shape))''',
                '''Vocab size: 24 | Max len: 62 | Mean len: 46.4
X.shape: (29978, 1488)
Split -> Train: 26,978 | Test: 3,000''',
                badge="CELL 12–19", accent=CORAL, font_size=11.5
            ),
            "TENSOR ENCODING",
            "Every CEP molecule becomes a fixed 62 × 24 one-hot matrix (1,488 dims) using [nop] padding, ready for a feed-forward MLP VAE.",
            "哈佛清洁能源计划 CEP 数据集包含 29,978 个有机光伏给体分子。把它们全部转成 SELFIES 后，词表仅 24 个词元、最大长度 62 位，统一用空白符 [nop] 补齐并展开成 1,488 维独热张量，正好送入多层感知机并行编码和解码。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "β-VAE Math & MolecularVAE Training",
            "Deriving the ELBO, routing gradients via reparameterization, and preventing posterior collapse",
            "1,887,440 params · β = 0.05 · Epoch 13 KL warm-up · 98.7% valid reconstruction",
            PARTS,
            "第三部分拆解 β-VAE 的数学心脏：ELBO 损失函数由重构交叉熵与解析 KL 散度组成，通过重参数化技巧打通反向传播梯度，并在训练初期用 KL Warm-up 防止后验坍缩。",
            9, total
        ),
        split_slide(
            "ELBO, KL Warm-up & The Reparameterization Trick",
            fig_10_vae_reparam(),
            code_panel(
                "09a · MolecularVAE Architecture (1.89M Params)",
                '''class MolecularVAE(nn.Module):
    def __init__(self, seq_len=62, vocab=24, latent=128):
        super().__init__()
        self.enc = mlp(seq_len * vocab, [512, 256])
        self.fc_mu = nn.Linear(256, latent)
        self.fc_logvar = nn.Linear(256, latent)
        self.dec = mlp(latent, [256, 512, seq_len * vocab])

    def reparameterize(self, mu, logvar):
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + std * eps  # gradients flow to mu, logvar''',
                '''Model parameters: 1,887,440
Forward output logits: (B, 62, 24)
Decode: logits.argmax(dim=-1) -> SELFIES -> RDKit Mol''',
                badge="CELL 20", accent=NAVY, font_size=11.5
            ),
            "GRADIENT FLOW",
            "Sampling z = μ + σ ⊙ ε moves stochasticity into parameter-free noise ε, letting gradients flow cleanly to the encoder.",
            "为什么直接采样 z 无法反向传播？因为随机抽样节点没有导数。重参数化技巧把随机性外包给无参数噪声 ε，网络只计算确定性的均值 μ 和对数方差 log σ²，再做平移缩放，从而让梯度畅通无阻地回传给编码器。",
            10, total
        ),
        split_slide(
            "Training Curves, Reconstruction & The β Regularization Tradeoff",
            fig_11_training_recon(),
            code_panel(
                "09a · KL Warm-up Training & Test Reconstruction",
                '''# 40 epochs, BETA = 0.05, linear warm-up epochs 1..13
B = len(xb)
beta_cur = BETA * min(1.0, epoch / 13.0)
ce_loss = F.cross_entropy(
    logits.view(-1, 24), target.view(-1), reduction="sum"
) / B
kl_loss = -0.5 * torch.sum(1 + lv - mu**2 - lv.exp()) / B
loss = ce_loss + beta_cur * kl_loss

# Ex 09a-1: test beta=0.05 vs beta=0.50 (15 epochs)
# High beta collapses mu_test.std(dim=0).mean() -> 0''',
                '''Pretrained cep_vae.pt (1,000 test molecules):
  Test Reconstruction Validity:   0.987 (98.7%)
  Exact Canonical Match Rate:     0.179 (17.9%)''',
                badge="CELL 21–24", accent=CORAL, font_size=11.5
            ),
            "RECON vs. KL",
            "KL warm-up prevents early posterior collapse; parallel argmax preserves conjugated scaffolds (98.7% valid) while swapping local heteroatoms (17.9% exact).",
            "如果一开始就施加完整 KL 惩罚，模型会偷懒把所有分子都压到原点造成后验坍缩，因此前 13 轮需要线性升温 β。测试集上分子有效率高达 98.7%，而精确全等率为 17.9%，因为并行解码完美保住了稠环共轭骨架，但偶尔会在局部把 S、O 或 NH 互换。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "128D Hyperspherical Geometry & The Prior Hole",
            "Why straight-line interpolation collapses in high dimensions—and why 92.2% validity can still lie",
            "Lerp (0.707r) vs. Slerp · PCA [0.075, 0.068] · 3-shell diagnosis (6.1 / 8.5 / 11.3)",
            PARTS,
            "第四部分进入高维几何深水区：128 维潜空间与二维平面直觉截然相反。直线插值会掉进中心空腔，而标准正态随机采样则会落入半径 11.3 的外层荒原。",
            12, total
        ),
        split_slide(
            "128D Lerp Norm Collapse (0.707r) vs. Spherical Slerp",
            fig_13_lerp_slerp(),
            code_panel(
                "09a · Spherical Linear Interpolation (Slerp)",
                '''def slerp(z_a, z_b, t):
    r_a, r_b = z_a.norm(), z_b.norm()
    u_a, u_b = z_a / (r_a + 1e-8), z_b / (r_b + 1e-8)
    dot = torch.clamp((u_a * u_b).sum(), -0.9999, 0.9999)
    omega = torch.acos(dot)  # ~90 deg in R^128!
    r_t = (1.0 - t) * r_a + t * r_b
    dir_t = (torch.sin((1-t)*omega)*u_a
             + torch.sin(t*omega)*u_b) / torch.sin(omega)
    return r_t * dir_t

# Ex 09a-2: Ridge(alpha=1.0) latent grad: z0 + alpha*w_hat''',
                '''Lerp midpoint ||(z_A + z_B)/2||_2 = 0.707 * r (~6.1)
Slerp preserves ||z(t)||_2 ~ 8.5 & keeps rings intact''',
                badge="CELL 26–29", accent=NAVY, font_size=11.5
            ),
            "HIGH-DIM GEOMETRY",
            "Orthogonal vectors in R¹²⁸ make linear midpoints collapse to 0.707r inside an empty cavity—always interpolate along the shell via Slerp.",
            "在 128 维空间中，两个随机编码分子向量几乎总是相互正交（夹角接近 90 度）。直接做线性插值，中点模长会缩水为半径的 0.707 倍，一头扎进毫无分子分布的空心内腔导致芳香环崩解；用球面线性插值 Slerp 沿大圆弧旋转，就能平稳过渡共轭骨架。",
            13, total
        ),
        split_slide(
            "Diagnosing the Prior Hole & Local Neighborhood Sampling (σ = 0.3)",
            fig_14_prior_hole(),
            code_panel(
                "09a · Prior Hole Audit vs. Local Seed Sampling",
                '''# Global Prior N(0, I_128): radius peaks at sqrt(128)~11.3
z_prior = torch.randn(1000, 128)

# Local Neighborhood around encoded CEP seeds (radius ~ 8.5)
z_local = mu_seed + 0.30 * torch.randn_like(mu_seed)

# Noise sweep (n = 300): sigma in {0.0, 0.3, 1.0, 3.0}
# sigma=0.0: Valid 0.993 | Identical 0.160 | Rings 4.87
# sigma=0.3: Valid 0.987 | Identical 0.073 | Rings 4.27
# sigma=1.0: Valid 0.937 | Identical 0.000 | Rings 1.06''',
                '''Global Prior: Valid 0.922, Novel 1.00 -> Rings = 0.36!
CEP Training: Arom. Rings = 5.73 | sp3 C = 0.02
Local (0.30): Arom. Rings = 4.09 | sp3 C = 0.07 (intact)''',
                badge="CELL 31–32", accent=CORAL, font_size=11.5
            ),
            "PRIOR HOLE LESSON",
            "Prior draws hit 92.2% validity / 100% novelty yet collapse to 0.36 aromatic rings in the √128 outer wasteland; seed-local sampling (σ = 0.3) preserves scaffolds.",
            "这是 09a 最发人深省的实验：从标准正态先验采样 1,000 次，合法率 92.2%、新颖度 100%，论文指标看似满分；但一查化学结构，平均芳香环数从 5.73 暴跌到 0.36！原因是先验样本全部集中在半径 11.3 的外层荒原。改用已知种子邻域 σ=0.3 采样即可保住 4.09 个芳香环，而彻底消除先验空洞要靠 09c 的扩散与流匹配。",
            14, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 09a",
            [
                ("01 · DAE & VAE", "Bottlenecks & KL", ["Conv1D_DAE: 15.3× cleaner", "Zero-label OOD AUC = 1.000", "KL packs clouds inside N(0,I)"], NAVY),
                ("02 · SELFIES", "100% Valid Grammar", ["Finite-state valence rules", "Mutation: 20.4% → 100.0%", "CEP → (29978, 1488) tensor"], CORAL),
                ("03 · β-VAE", "ELBO & Warm-up", ["z = μ + σ ⊙ ε gradient flow", "Epoch 13 KL warm-up", "98.7% valid / 17.9% exact"], NAVY),
                ("04 · 128D SHELL", "Slerp & Prior Holes", ["Lerp dips to 0.707r cavity", "Prior √128 wasteland: 0.36 rings", "Local σ = 0.3 keeps 4.09 rings"], CORAL),
            ],
            "NEXT LECTURE · 09b",
            "09b_inverse_design_and_reward_hacking.ipynb — Goal-Directed PCE Optimization & Defending Against Surrogate Hacking",
            "PRACTICE",
            "Complete Exercises 09a-1 through 09a-3 in the notebook before tackling PCE inverse design in 09b.",
            "总结 09a 四大核心认知：去噪瓶颈抓异常、SELFIES 保语法合法但非物理合理、重参数化与 KL 升温防坍缩、高维球壳要用 Slerp 且警惕“高有效率下的先验空洞”。请完成练习 09a-1 至 09a-3，下一节 09b 我们进入目标导向逆向设计与代理欺骗防御！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "09a · Autoencoders, SELFIES & Molecular VAEs — AI for Materials Science",
        "Slide Overview · 09a Autoencoders & Molecular VAEs",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
