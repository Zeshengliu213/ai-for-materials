#!/usr/bin/env python3
"""Build 09c · Diffusion, Flow Matching & Crystal Generation HTML Slide Deck (oe-course-slides style)."""
import html
import math
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · EM Super-Res"),
    (2, "02 · GAN & Hallucination"),
    (3, "03 · DDPM Diffusion"),
    (4, "04 · Flow & 3D Crystals"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 09C ───────────────────────────────────────────

def fig_04_sr_rescnn() -> str:
    """Slide 4: Low-dose EM degradation, SR-ResCNN residual architecture & PSNR/MAE/Sobel gains."""
    b = []
    # Top card: Degradation & Residual Super-Resolution pipeline
    b.append(svg_card(12, 8, 696, 224, "Low-Dose SEM Degradation & Residual Super-Resolution (SR-ResCNN)",
                      "Fast 2× coarse scan cuts electron beam dose by 75%; CNN predicts edge residual ΔI", NAVY))
    # HR 32x32 -> LR 16x16 -> Bicubic + Residual -> SR 32x32
    steps = [
        (28,  78, 118, 92, "HR Truth",    "32×32 two-phase", NAVY),
        (178, 92, 102, 64, "LR Fast Scan","16×16 (-75% dose)", CORAL),
        (316, 78, 148, 92, "Bicubic 2× +", "4× Conv2d Residual", NAVY_MID),
        (500, 78, 186, 92, "SR-ResCNN Output", "24.23 dB (+5.45 dB)", NAVY),
    ]
    for x, y, w, h, t1, t2, col in steps:
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+w/2:.1f}" y="{y+h/2-6:.1f}" text-anchor="middle" font-size="11.5" fill="{col}">{t1}</text>')
        b.append(f'<text x="{x+w/2:.1f}" y="{y+h/2+14:.1f}" text-anchor="middle" font-size="10" fill="{MUTED}">{t2}</text>')

    b.append(f'<line x1="146" y1="124" x2="174" y2="124" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="160" y="114" text-anchor="middle" font-size="9.5" fill="{CORAL}">↓2×+η</text>')
    b.append(f'<line x1="280" y1="124" x2="312" y2="124" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="464" y1="124" x2="496" y2="124" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    # Skip connection arrow
    b.append(f'<path d="M 390 170 L 390 194 L 593 194 L 593 174" fill="none" stroke="{NAVY}" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="491" y="212" text-anchor="middle" font-size="10.5" fill="{NAVY}">Residual Skip: I_SR = Bicubic(I_LR) + ΔI_θ</text>')

    # Bottom card: Quantitative Test Metrics (160 two-phase test fields)
    b.append(svg_card(12, 248, 696, 208, "Quantitative Microstructure Benchmark (160 Held-Out Test Fields)", None, CORAL))
    metrics = [
        ("PSNR (dB ↑)",       "18.78 dB", "24.23 dB", 0.62, 0.88, "+5.45 dB gain"),
        ("Phase MAE (% ↓)",   "0.49%",    "0.37%",    0.72, 0.54, "Volume fraction"),
        ("Sobel Edge L1 (↓)", "0.6314",   "0.2750",   0.85, 0.37, "Sharp interfaces"),
    ]
    for i, (mname, v_bic, v_sr, r_bic, r_sr, note) in enumerate(metrics):
        y = 314 + i * 46
        b.append(f'<text x="158" y="{y+14}" text-anchor="end" font-size="11.5" fill="{INK}">{mname}</text>')
        b.append(f'<rect x="174" y="{y}" width="{r_bic*240:.1f}" height="12" rx="3" fill="{BORDER}"/>')
        b.append(f'<text x="{180+r_bic*240:.1f}" y="{y+10}" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">Bicubic: {v_bic}</text>')
        b.append(f'<rect x="174" y="{y+16}" width="{r_sr*240:.1f}" height="12" rx="3" fill="{NAVY}" fill-opacity="0.85"/>')
        b.append(f'<text x="{180+r_sr*240:.1f}" y="{y+26}" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">SR-ResCNN: {v_sr} ({note})</text>')
    return svg_wrap("\n".join(b))


def fig_06_gan_collapse() -> str:
    """Slide 6: 8-mode symmetric crystal ring mode collapse (1/8) + Minimax loop."""
    b = []
    # Left card: 8-mode crystal phase ring
    b.append(svg_card(12, 8, 356, 448, "8-Mode Symmetric Crystal Phase Ring",
                      "Vanilla GAN drops 7 of 8 equivalent basins", CORAL))
    cx, cy, R = 190, 238, 112.0
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R:.1f}" fill="none" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 3"/>')
    counts = [34, 12, 5, 0, 0, 0, 0, 0]
    rng = np.random.default_rng(21)
    for k in range(8):
        ang = k * (math.pi / 4.0)
        mx = cx + R * math.cos(ang)
        my = cy - R * math.sin(ang)
        covered = k == 0
        b.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="18" fill="{NAVY_TINT if covered else WHITE}" fill-opacity="0.45" stroke="{NAVY if covered else MUTED}" stroke-width="1.3" stroke-dasharray="{"" if covered else "3 2"}"/>')
        b.append(f'<text x="{mx:.1f}" y="{my-22:.1f}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{CORAL if covered else MUTED}">M{k}: {counts[k]}</text>')
        if counts[k] > 0:
            pts_x = mx + rng.normal(0, 5.5, counts[k])
            pts_y = my + rng.normal(0, 5.5, counts[k])
            for px, py in zip(pts_x, pts_y):
                b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="{CORAL}" fill-opacity="0.78"/>')
    b.append(f'<text x="{cx}" y="416" text-anchor="middle" font-size="11.5" fill="{CORAL}">Mode Coverage: 1 / 8 symmetric modes</text>')
    b.append(f'<text x="{cx}" y="436" text-anchor="middle" font-size="10.5" fill="{MUTED}">Fails to explore equivalent polymorphs</text>')

    # Right card: Minimax G vs D dynamics
    b.append(svg_card(382, 8, 326, 448, "Adversarial Minimax Game",
                      "min_G max_D V(D, G) instability", NAVY))
    b.append(f'<rect x="424" y="96" width="242" height="62" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="545" y="122" text-anchor="middle" font-size="12" fill="{NAVY}">Generator G_θ(z)</text>')
    b.append(f'<text x="545" y="142" text-anchor="middle" font-size="10.5" fill="{MUTED}">Maps z ~ N(0, I) → fake sample</text>')

    b.append(f'<line x1="545" y1="158" x2="545" y2="206" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="556" y="186" font-size="10.5" fill="{CORAL}">fool D</text>')

    b.append(f'<rect x="424" y="210" width="242" height="62" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="545" y="236" text-anchor="middle" font-size="12" fill="{CORAL}">Discriminator D_ψ(x)</text>')
    b.append(f'<text x="545" y="256" text-anchor="middle" font-size="10.5" fill="{MUTED}">Real data (1) vs. Generated (0)</text>')

    b.append(f'<rect x="404" y="302" width="282" height="132" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="545" y="328" text-anchor="middle" font-size="11.5" fill="{CORAL}">Why Mode Collapse Happens</text>')
    b.append(f'<text x="545" y="354" text-anchor="middle" font-size="10.5" fill="{INK}">· D has no incentive to demand diversity</text>')
    b.append(f'<text x="545" y="376" text-anchor="middle" font-size="10.5" fill="{INK}">· G parks every z onto 1 safe basin</text>')
    b.append(f'<text x="545" y="398" text-anchor="middle" font-size="10.5" fill="{INK}">· Sharp textures != physical accuracy</text>')
    b.append(f'<text x="545" y="420" text-anchor="middle" font-size="10.5" fill="{MUTED}">→ Need likelihood / score matching (DDPM)</text>')
    return svg_wrap("\n".join(b))


def fig_07_steel_audit() -> str:
    """Slide 7: Perception-Distortion Trade-Off on Real Low-Carbon Steel Fracture SEM."""
    b = []
    # Top card: 4-panel visual schematic of SEM degradation & hallucination
    b.append(svg_card(12, 8, 696, 240, "Real Low-Carbon Steel Ductile Fracture SEM Audit (128×128 Crop)",
                      "Visually crisp fake tear ridges drop pixel-level PSNR by -1.99 dB vs. Bicubic", CORAL))
    panels = [
        (28,  "1. Ground Truth", "Real ductile dimples", NAVY, "truth"),
        (196, "2. Fast Scan LR", "64×64 (σ = 0.03)",   MUTED, "lr"),
        (364, "3. Bicubic 2×",   "20.50 dB (blurry)",   NAVY_MID, "bic"),
        (532, "4. Sharp Halluc.", "18.51 dB (FAKE!)",   CORAL, "halluc"),
    ]
    rng = np.random.default_rng(5)
    for px, title, sub, col, kind in panels:
        b.append(f'<rect x="{px}" y="74" width="154" height="156" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{px+77}" y="94" text-anchor="middle" font-size="11" fill="{col}">{title}</text>')
        # Draw stylized fracture micrograph box
        gx, gy, gs = px + 22, 104, 110
        b.append(f'<rect x="{gx}" y="{gy}" width="{gs}" height="{gs}" rx="4" fill="#F1F5F9" stroke="{BORDER}" stroke-width="1"/>')
        if kind == "truth":
            for cx_o, cy_o, rr in [(34, 34, 16), (72, 42, 20), (48, 78, 18), (82, 80, 14)]:
                b.append(f'<circle cx="{gx+cx_o}" cy="{gy+cy_o}" r="{rr}" fill="none" stroke="{NAVY}" stroke-width="1.4"/>')
        elif kind == "lr":
            for cx_o, cy_o, rr in [(34, 34, 16), (72, 42, 20), (48, 78, 18)]:
                b.append(f'<circle cx="{gx+cx_o}" cy="{gy+cy_o}" r="{rr}" fill="none" stroke="{MUTED}" stroke-width="2.2" opacity="0.5"/>')
        elif kind == "bic":
            for cx_o, cy_o, rr in [(34, 34, 16), (72, 42, 20), (48, 78, 18)]:
                b.append(f'<circle cx="{gx+cx_o}" cy="{gy+cy_o}" r="{rr}" fill="none" stroke="{NAVY_MID}" stroke-width="1.8" opacity="0.65"/>')
        else:
            # Fake sinusoidal tear ridges!
            for y_off in range(18, 100, 14):
                xs_r = np.linspace(gx + 8, gx + gs - 8, 22)
                ys_r = gy + y_off + 4.5 * np.sin(0.25 * (xs_r - gx))
                b.append(f'<path d="{pts_to_path(xs_r, ys_r)}" fill="none" stroke="{CORAL}" stroke-width="1.5"/>')
        b.append(f'<text x="{px+77}" y="224" text-anchor="middle" font-size="10" fill="{col}">{sub}</text>')

    # Bottom card: PSNR Audit Bars
    b.append(svg_card(12, 264, 696, 192, "Perception–Distortion Audit: Never Confuse Visual Sharpness with Physical Fidelity", None, NAVY))
    audit_bars = [
        ("Bicubic 2× Baseline",       20.50, NAVY),
        ("Cross-Domain SR-ResCNN",    20.01, NAVY_MID),
        ("Hallucinated Sharp Prior",  18.51, CORAL),
    ]
    for i, (lbl, db, col) in enumerate(audit_bars):
        y = 330 + i * 38
        bw = ((db - 15.0) / 7.0) * 340
        b.append(f'<text x="236" y="{y+16}" text-anchor="end" font-size="11.5" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="252" y="{y}" width="{bw:.1f}" height="22" rx="4" fill="{col}" fill-opacity="0.82"/>')
        tag = "  (-1.99 dB vs. Bicubic!)" if db < 19.0 else ""
        b.append(f'<text x="{260+bw:.1f}" y="{y+16}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{db:.2f} dB{tag}</text>')
    return svg_wrap("\n".join(b))


def fig_09_ddpm_forward() -> str:
    """Slide 9: DDPM closed-form forward noising + SNR decay (+40 -> -6.2 dB) + zero prior holes."""
    b = []
    # Top card: Forward Chain Timeline
    b.append(svg_card(12, 8, 696, 184, "Closed-Form Forward Chain: q(x_t | x_0) = N(√ᾱ_t · x_0, (1 - ᾱ_t)I)",
                      "Guaranteed convergence to isotropic Gaussian N(0, I) — ZERO Prior Holes", NAVY))
    stages = [
        (36,  "t = 0 (Clean x_0)", "SNR = +40.0 dB", NAVY, "clean"),
        (274, "t = 18 (Noisy x_t)", "√ᾱ_t x_0 + √(1-ᾱ_t) ε", NAVY_MID, "mid"),
        (512, "t = 39 (Pure x_T)", "SNR = -6.2 dB · N(0,I)", CORAL, "noise"),
    ]
    rng = np.random.default_rng(33)
    for sx, t1, t2, col, mode in stages:
        b.append(f'<rect x="{sx}" y="74" width="172" height="106" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{sx+86}" y="93" text-anchor="middle" font-size="11" fill="{col}">{t1}</text>')
        # 6x6 stylized grid inside
        gx0, gy0, cell = sx + 56, 100, 10
        for r in range(6):
            for c in range(6):
                if mode == "clean":
                    val = 0.9 if (r + c) % 3 == 0 or (r in (2, 3) and c in (2, 3)) else 0.15
                elif mode == "mid":
                    base = 0.8 if (r + c) % 3 == 0 else 0.2
                    val = float(np.clip(base + rng.normal(0, 0.25), 0.1, 0.95))
                else:
                    val = float(rng.uniform(0.1, 0.9))
                b.append(f'<rect x="{gx0+c*cell}" y="{gy0+r*cell}" width="{cell-1}" height="{cell-1}" fill="{NAVY if mode!="noise" else CORAL}" fill-opacity="{val:.2f}"/>')
        b.append(f'<text x="{sx+86}" y="172" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{t2}</text>')

    b.append(f'<line x1="208" y1="127" x2="270" y2="127" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="446" y1="127" x2="508" y2="127" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    # Bottom card: SNR(t) decay & Terminal Norm Alignment
    b.append(svg_card(12, 208, 696, 248, "SNR Decay & Terminal Norm Alignment (Exercise 09c-2)",
                      "Median ||x_T||₂ = 15.63 matches pure N(0, I) median 16.01 (vs. VAE Prior Hole)", CORAL))
    ox, oy, pw, ph = 78, 414, 360, 134
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    ts = np.arange(0, 40)
    betas = np.linspace(1e-4, 0.18, 40)
    abar = np.cumprod(1.0 - betas)
    snr_db = 10.0 * np.log10(np.clip(abar / (1.0 - abar), 1e-3, 1e4))
    xs = [ox + (t / 39.0) * pw for t in ts]
    ys = [oy - ((s + 8.0) / 50.0) * ph for s in snr_db]
    b.append(f'<path d="{pts_to_path(xs, ys)}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    b.append(f'<text x="{ox+8}" y="{ys[0]+14:.1f}" font-size="10.5" fill="{NAVY}">+40.0 dB (t=0)</text>')
    b.append(f'<text x="{ox+pw-6}" y="{ys[-1]-8:.1f}" text-anchor="end" font-size="10.5" fill="{CORAL}">-6.2 dB (t=39)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+20}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Diffusion Step t (0 → 39)</text>')

    # Right side box: Norm alignment vs VAE
    b.append(f'<rect x="466" y="282" width="222" height="148" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="577" y="308" text-anchor="middle" font-size="12" fill="{NAVY}">Terminal Radius Check</text>')
    b.append(f'<text x="577" y="338" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">DDPM ||x_T||₂: 15.63</text>')
    b.append(f'<text x="577" y="362" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">N(0,I) √256:  16.01</text>')
    b.append(f'<text x="577" y="394" text-anchor="middle" font-size="10.5" fill="{CORAL}">✓ Zero Prior Holes!</text>')
    b.append(f'<text x="577" y="414" text-anchor="middle" font-size="10" fill="{MUTED}">Compare 09a VAE (8.5 vs 11.3)</text>')
    return svg_wrap("\n".join(b))


def fig_10_conditional_unet() -> str:
    """Slide 10: ConditionalMicroUNet architecture + phase-fraction φ ∈ {0.30, 0.50, 0.70} sculpting."""
    b = []
    # Top card: U-Net Architecture
    b.append(svg_card(12, 8, 696, 224, "ConditionalMicroUNet(x_t, t/T, φ): Sculpting Two-Phase Morphologies",
                      "Condition MLP injects (t/T, φ) into GroupNorm/SiLU encoder–bottleneck–decoder with skip links", NAVY))
    # Encoder -> Mid -> Decoder
    b.append(f'<rect x="34" y="92" width="124" height="58" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="96" y="116" text-anchor="middle" font-size="11.5" fill="{NAVY}">Enc 16×16</text>')
    b.append(f'<text x="96" y="136" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">32 ch + cond</text>')

    b.append(f'<line x1="158" y1="121" x2="210" y2="146" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="216" y="128" width="134" height="58" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="283" y="152" text-anchor="middle" font-size="11.5" fill="{CORAL}">Down 8×8 Mid</text>')
    b.append(f'<text x="283" y="172" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">64 ch bottleneck</text>')

    b.append(f'<line x1="350" y1="146" x2="402" y2="121" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="408" y="92" width="134" height="58" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="475" y="116" text-anchor="middle" font-size="11.5" fill="{NAVY}">Up 16×16</text>')
    b.append(f'<text x="475" y="136" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">ConvTranspose2d</text>')

    # Skip connection
    b.append(f'<line x1="158" y1="106" x2="404" y2="106" stroke="{NAVY}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="283" y="98" text-anchor="middle" font-size="10" fill="{NAVY}">Skip Concatenation (preserves spatial phase edges)</text>')

    b.append(f'<line x1="542" y1="121" x2="574" y2="121" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="580" y="92" width="108" height="58" rx="7" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="634" y="116" text-anchor="middle" font-size="11.5" fill="{CORAL}">Noise ε̂_θ</text>')
    b.append(f'<text x="634" y="136" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{INK}">16×16 → SR 32</text>')

    # Cond MLP badge
    b.append(f'<rect x="216" y="196" width="260" height="26" rx="13" fill="{WHITE}" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="346" y="213" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">cond_mlp([t/T, φ_target]) → SiLU → bias</text>')

    # Bottom card: 3 Target Volume Fractions
    b.append(svg_card(12, 248, 696, 208, "Reverse Denoising + SR-ResCNN Upscaling (φ_target ∈ {0.30, 0.50, 0.70})",
                      "Iterative reverse steps carve desired bright/dark phase fraction from white noise", CORAL))
    targets = [
        (36,  "φ_target = 0.30", "Sparse bright islands", 0.30, NAVY),
        (262, "φ_target = 0.50", "Bicontinuous network",  0.50, NAVY_MID),
        (488, "φ_target = 0.70", "Dense bright matrix",   0.70, CORAL),
    ]
    rng = np.random.default_rng(9)
    for tx, lbl, desc, phi, col in targets:
        b.append(f'<rect x="{tx}" y="314" width="196" height="126" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{tx+98}" y="334" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')
        gx0, gy0, cell = tx + 54, 344, 11
        for r in range(6):
            for c in range(8):
                on = rng.random() < phi
                b.append(f'<rect x="{gx0+c*cell}" y="{gy0+r*cell}" width="{cell-1}" height="{cell-1}" fill="{col if on else "#E2E8F0"}" fill-opacity="{0.82 if on else 0.7}"/>')
        b.append(f'<text x="{tx+98}" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_12_flow_matching() -> str:
    """Slide 12: DDPM curved SDE vs Flow Matching straight ODE + 8/8 mode coverage."""
    b = []
    # Left card: Curved DDPM vs Straight Flow Matching
    b.append(svg_card(12, 8, 342, 448, "SDE Diffusion vs. Straight ODE Flow",
                      "x_t = (1 − t)x_0 + t·x_1 · u_t = x_1 − x_0", NAVY))
    # Prior x_0 on left, Data x_1 on right
    b.append(f'<rect x="34" y="102" width="84" height="310" rx="8" fill="{CORAL_TINT}" fill-opacity="0.35" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="76" y="92" text-anchor="middle" font-size="11" fill="{CORAL}">Prior p_0 (t=0)</text>')
    b.append(f'<rect x="248" y="102" width="84" height="310" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="290" y="92" text-anchor="middle" font-size="11" fill="{NAVY}">Data p_1 (t=1)</text>')

    # Curved jittery SDE path (top)
    xs_c = np.linspace(86, 280, 28)
    ys_c = 172 - 22 * np.sin(0.03 * (xs_c - 86)) + np.array([0, 9, -8, 12, -10, 7, -9, 11, -7, 8, -10, 9, -6, 8, -9, 7, -5, 9, -7, 6, -5, 8, -6, 4, -5, 4, -2, 0])
    b.append(f'<path d="{pts_to_path(xs_c, ys_c)}" fill="none" stroke="{CORAL}" stroke-width="1.8"/>')
    b.append(f'<text x="183" y="132" text-anchor="middle" font-size="10.5" fill="{CORAL}">DDPM SDE: 200–1,000 jittery steps</text>')

    # Straight ODE rays (bottom)
    for y0, y1 in [(254, 240), (306, 306), (362, 376)]:
        b.append(f'<line x1="88" y1="{y0}" x2="276" y2="{y1}" stroke="{NAVY}" stroke-width="2.0" marker-end="url(#aNavy)"/>')
        b.append(f'<circle cx="88" cy="{y0}" r="4" fill="{CORAL}"/>')
        b.append(f'<circle cx="280" cy="{y1}" r="4" fill="{NAVY}"/>')
    b.append(f'<text x="183" y="400" text-anchor="middle" font-size="10.5" fill="{NAVY}">Flow ODE: 12 straight Euler steps</text>')

    # Right card: 8/8 Mode Coverage
    b.append(svg_card(368, 8, 340, 448, "Flow Matching (12 Euler Steps): 8 / 8 Modes",
                      "Counts: [43, 45, 35, 30, 48, 33, 40, 46]", CORAL))
    cx, cy, R = 538, 244, 112.0
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R:.1f}" fill="none" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 3"/>')
    fm_counts = [43, 45, 35, 30, 48, 33, 40, 46]
    rng = np.random.default_rng(77)
    for k, cnt in enumerate(fm_counts):
        ang = k * (math.pi / 4.0)
        mx = cx + R * math.cos(ang)
        my = cy - R * math.sin(ang)
        b.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="16" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="{mx:.1f}" y="{my-20:.1f}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{NAVY}">M{k}:{cnt}</text>')
        for px, py in zip(mx + rng.normal(0, 4.5, 16), my + rng.normal(0, 4.5, 16)):
            b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.4" fill="{NAVY}" fill-opacity="0.78"/>')
    b.append(f'<text x="{cx}" y="418" text-anchor="middle" font-size="11.5" fill="{NAVY}">Mode Coverage: 8 / 8 symmetric modes ✓</text>')
    b.append(f'<text x="{cx}" y="438" text-anchor="middle" font-size="10.5" fill="{MUTED}">Zero mode collapse · 12-step deterministic ODE</text>')
    return svg_wrap("\n".join(b))


def fig_13_torus_pbc() -> str:
    """Slide 13: 3D flat torus T^3 minimum-image periodic velocity (0.95 -> 0.03) + Fourier + Gauge."""
    b = []
    # Top card: Periodic wraparound diagram
    b.append(svg_card(12, 8, 696, 252, "Periodic Unit Cell Wraparound on Flat Torus T³ (Exercise 09c-4a)",
                      "Fractional coordinate f0 = 0.95 → f1 = 0.03: cross the boundary (+0.08), never cross the cell (-0.92)", NAVY))
    x0, x1, y_ax = 72, 648, 152
    b.append(f'<line x1="{x0}" y1="{y_ax}" x2="{x1}" y2="{y_ax}" stroke="{INK}" stroke-width="1.5"/>')
    for frac, lbl in [(0.0, "0.0"), (0.5, "0.5"), (1.0, "1.0 ≡ 0.0")]:
        px = x0 + frac * (x1 - x0)
        b.append(f'<line x1="{px:.1f}" y1="{y_ax-10}" x2="{px:.1f}" y2="{y_ax+10}" stroke="{INK}" stroke-width="1.3"/>')
        b.append(f'<text x="{px:.1f}" y="{y_ax+28}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">{lbl}</text>')

    p_f0 = x0 + 0.95 * (x1 - x0)
    p_f1 = x0 + 0.03 * (x1 - x0)
    p_naive = x0 + 0.49 * (x1 - x0)
    # Naive Euclidean path (wrong!)
    b.append(f'<path d="M {p_f0:.1f} {y_ax-8} Q {p_naive:.1f} {y_ax-66} {p_f1+6:.1f} {y_ax-8}" fill="none" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="5 3" marker-end="url(#aCoral)"/>')
    b.append(f'<circle cx="{p_naive:.1f}" cy="{y_ax-37}" r="4.5" fill="{CORAL}"/>')
    b.append(f'<text x="{p_naive:.1f}" y="{y_ax-52}" text-anchor="middle" font-size="11" fill="{CORAL}">Naive Euclidean: Δf = -0.92, mid = 0.49 (Wrong!)</text>')

    # Torus shortest geodesic across boundary
    b.append(f'<line x1="{p_f0:.1f}" y1="{y_ax}" x2="{x1+14:.1f}" y2="{y_ax}" stroke="{NAVY}" stroke-width="2.2" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="{x0-16:.1f}" y1="{y_ax}" x2="{p_f1-6:.1f}" y2="{y_ax}" stroke="{NAVY}" stroke-width="2.2" marker-end="url(#aNavy)"/>')
    b.append(f'<circle cx="{p_f0:.1f}" cy="{y_ax}" r="5.5" fill="{NAVY}"/>')
    b.append(f'<text x="{p_f0:.1f}" y="{y_ax+46}" text-anchor="middle" font-size="11" fill="{NAVY}">f0 = 0.95</text>')
    b.append(f'<circle cx="{p_f1:.1f}" cy="{y_ax}" r="5.5" fill="{NAVY}"/>')
    b.append(f'<text x="{p_f1:.1f}" y="{y_ax+46}" text-anchor="middle" font-size="11" fill="{NAVY}">f1 = 0.03</text>')
    b.append(f'<text x="360" y="232" text-anchor="middle" font-size="11.5" fill="{NAVY}">✓ Minimum-Image Torus Geodesic: Δf = +0.08, midpoint = 0.99</text>')

    # Bottom 3 cards: Three Core Periodic Flow Mechanisms
    mechs = [
        ("1. Min-Image Velocity", "(f₁ - f₀ + 0.5) mod 1 - 0.5", "Shortest path on T³", NAVY),
        ("2. Fourier Features",   "[sin(2πF), cos(2πF)]",        "Smooth across 0 ↔ 1", CORAL),
        ("3. Translation Gauge",  "Anchor atom 0 at (0,0,0)",    "Eliminates zero-mode", NAVY),
    ]
    for i, (t1, fml, sub, col) in enumerate(mechs):
        x = 12 + i * 236
        b.append(svg_card(x, 276, 224, 180, t1, sub, col))
        b.append(f'<text x="{x+112}" y="380" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{fml}</text>')
        b.append(f'<text x="{x+112}" y="422" text-anchor="middle" font-size="10.5" fill="{MUTED}">Crystal tuple C = (A, L, F)</text>')
    return svg_wrap("\n".join(b))


def fig_14_crystal_flow() -> str:
    """Slide 14: Random gas (93.8% clash) -> 20-step periodic flow -> ABX3 (0.0%) & Rocksalt (0.0%)."""
    b = []
    # Top card: 3-stage unit-cell evolution
    b.append(svg_card(12, 8, 696, 240, "PeriodicCrystalFlowNet: Relaxing Random Atomic Gas to Wyckoff Crystals",
                      "Joint flow over lattice lengths L and torus fractional coordinates F ∈ T³ (20 Euler steps)", NAVY))
    # Stage 1: Random Gas t=0.0
    b.append(f'<rect x="34" y="76" width="166" height="154" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="117" y="96" text-anchor="middle" font-size="11" fill="{CORAL}">t = 0.0 Random Gas</text>')
    b.append(f'<rect x="64" y="106" width="106" height="90" fill="none" stroke="{BORDER}" stroke-width="1.2"/>')
    gas_pts = [(82, 126), (92, 132), (138, 122), (144, 130), (112, 166)]
    for gx, gy in gas_pts:
        b.append(f'<circle cx="{gx}" cy="{gy}" r="6" fill="{CORAL}" fill-opacity="0.8"/>')
    b.append(f'<text x="117" y="218" text-anchor="middle" font-size="10.5" fill="{CORAL}">Clash: 93.8% (d_min=1.05 Å)</text>')

    b.append(f'<line x1="204" y1="152" x2="254" y2="152" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="229" y="142" text-anchor="middle" font-size="10" fill="{NAVY}">t=0.5</text>')

    # Stage 2: Intermediate t=0.5
    b.append(f'<rect x="260" y="76" width="166" height="154" rx="7" fill="{WHITE}" stroke="{NAVY_MID}" stroke-width="1.2"/>')
    b.append(f'<text x="343" y="96" text-anchor="middle" font-size="11" fill="{NAVY_MID}">t = 0.5 Periodic ODE</text>')
    b.append(f'<rect x="290" y="106" width="106" height="90" fill="none" stroke="{BORDER}" stroke-width="1.2"/>')
    mid_pts = [(294, 110), (344, 146), (344, 112), (294, 152), (386, 152)]
    for gx, gy in mid_pts:
        b.append(f'<circle cx="{gx}" cy="{gy}" r="5.5" fill="{NAVY_MID}" fill-opacity="0.8"/>')
    b.append(f'<text x="343" y="218" text-anchor="middle" font-size="10.5" fill="{MUTED}">Repulsion &amp; lattice stretch</text>')

    b.append(f'<line x1="430" y1="152" x2="480" y2="152" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="455" y="142" text-anchor="middle" font-size="10" fill="{NAVY}">t=1.0</text>')

    # Stage 3: Ordered ABX3 Perovskite
    b.append(f'<rect x="486" y="76" width="198" height="154" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="585" y="96" text-anchor="middle" font-size="11" fill="{NAVY}">t = 1.0 ABX3 Perovskite</text>')
    b.append(f'<rect x="532" y="106" width="106" height="90" fill="none" stroke="{NAVY}" stroke-width="1.3"/>')
    # Corner A, Center B, Face-center X
    b.append(f'<circle cx="532" cy="106" r="6" fill="{NAVY}"/>')
    b.append(f'<circle cx="585" cy="151" r="6.5" fill="{CORAL}"/>')
    for x_x, x_y in [(585, 106), (532, 151), (638, 151)]:
        b.append(f'<circle cx="{x_x}" cy="{x_y}" r="5" fill="{NAVY_MID}"/>')
    b.append(f'<text x="585" y="218" text-anchor="middle" font-size="10.5" fill="{NAVY}">Clash: 0.0% (d_min=1.82 Å)</text>')

    # Bottom card: Results & Wyckoff Convergence
    b.append(svg_card(12, 264, 696, 192, "Crystal Generation Benchmark (n_gen = 80, 20 Euler Steps) & Convergence", None, CORAL))
    cols = [34, 240, 356, 466, 578]
    for cx_i, hd in zip(cols, ["Crystal Family", "Median d_min", "Clash (&lt;1.5Å)", "Bond / Lattice", "Status"]):
        b.append(f'<text x="{cx_i}" y="324" font-size="11" fill="{MUTED}">{hd}</text>')
    b.append(f'<line x1="30" y1="332" x2="688" y2="332" stroke="{BORDER}" stroke-width="1"/>')
    rows = [
        ("Random Gas Prior (t=0)", "1.05 Å", "93.8%", "—", "Steric clash", CORAL),
        ("Generated ABX3 Perovskite", "1.82 Å", "0.0%", "B-X: 1.933 Å", "Wyckoff valid", NAVY),
        ("Generated AB Rocksalt",     "2.02 Å", "0.0%", "a = 4.290 Å", "FCC sublattice", NAVY),
    ]
    for idx, (fam, dm, cl, bl, st, col) in enumerate(rows):
        ry = 358 + idx * 28
        for cx_i, v in zip(cols, [fam, dm, cl, bl, st]):
            b.append(f'<text x="{cx_i}" y="{ry}" font-size="11" font-family="Consolas, monospace" fill="{col}">{v}</text>')
    b.append(f'<text x="360" y="442" text-anchor="middle" font-size="10.5" fill="{MUTED}">Ex 09c-4b Wyckoff error: K=2 (0.0125) → K=5 (0.0035) → K=10 (0.0010) → K=20 (0.0002)</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "LECTURE 09C · GENERATIVE MODELS IN MATERIALS",
            "Diffusion, Flow Matching & Crystal Generation",
            "From Electron Microscopy Super-Resolution to 3D Periodic Lattices",
            "Companion Notebook: 09c_diffusion_flow_and_crystal_generation.ipynb · SR-ResCNN · GAN · DDPM · Periodic Flow",
            "欢迎来到第 09 章的压轴课时 09c！本节将研究对象从一维分子序列彻底拓宽到二维电镜显微组织图像和三维周期性无机晶体。我们将走过四级技术演进：低剂量电镜残差超分、GAN 模式坍缩与伪纹理幻觉审计、零先验空洞的 DDPM 扩散，以及基于三维平环面的流匹配晶体生成。",
            total
        ),
        roadmap_slide(
            "09c Roadmap: Four Leaps in Spatial Materials Generation",
            [
                ("PART 01", "EM Super-Res", ["Low-dose 2× scan (-75%)", "SR-ResCNN edge residual", "+5.45 dB PSNR (24.23 dB)", "Sobel edge L1: 0.63 → 0.27"], NAVY),
                ("PART 02", "GAN Pitfalls", ["Minimax mode collapse (1/8)", "Steel fracture SEM audit", "Sharp fake ridges (-1.99 dB)", "Perception vs. distortion"], CORAL),
                ("PART 03", "DDPM Diffusion", ["Closed-form q(x_t | x_0)", "SNR +40 dB → -6.2 dB", "Zero prior holes (15.6 vs 16.0)", "φ-conditioned MicroUNet"], NAVY),
                ("PART 04", "Flow & Crystals", ["12-step ODE (8/8 modes)", "Flat torus T³ min-image", "ABX3 & Rocksalt 0.0% clash", "DiffCSP / MatterGen bridge"], CORAL),
            ],
            "GOAL",
            "Diffusion and periodic flow matching overcome VAE prior holes and GAN mode collapse for 2D/3D materials.",
            "本节路线图由四部分组成：第一部分用残差卷积修复低剂量电镜降质；第二部分揭示 GAN 在多晶型覆盖和显微图像造假上的硬伤；第三部分用 DDPM 扩散从根本上消除先验空洞；第四部分用流匹配把扩散加速到 12 步，并推广到三维周期性晶体生成。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Low-Dose EM Degradation & Super-Resolution",
            "Restoring 32×32 two-phase interfaces from noisy 16×16 fast-scan micrographs",
            "Beam damage mitigation · Bicubic + residual CNN · PSNR & Sobel gradient fidelity",
            PARTS,
            "第一部分聚焦表征物理痛点：在扫描电镜和透射电镜中，高像素慢扫会打坏敏感材料，而 2 倍快扫能减少 75% 电子束损伤，但图像会模糊带噪。看残差 CNN 如何无损恢复相界。",
            3, total
        ),
        split_slide(
            "SR-ResCNN: Learning High-Frequency Phase Boundaries",
            fig_04_sr_rescnn(),
            code_panel(
                "09c · MicrostructureSRNet Residual Architecture",
                '''class MicrostructureSRNet(nn.Module):
    def __init__(self, ch=32):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, ch, 3, padding=1), nn.ReLU(),
            nn.Conv2d(ch, ch, 3, padding=1), nn.ReLU(),
            nn.Conv2d(ch, ch, 3, padding=1), nn.ReLU(),
            nn.Conv2d(ch, 1, 3, padding=1),
        )
    def forward(self, x_lr):
        up = F.interpolate(
            x_lr, scale_factor=2, mode="bicubic"
        )
        return torch.clamp(up + self.net(up), 0.0, 1.0)''',
                '''Test PSNR: Bicubic 18.78 dB -> SR-ResCNN 24.23 dB (+5.45)
Phase MAE: 0.49% -> 0.37% | Sobel L1: 0.6314 -> 0.2750''',
                badge="CELL 07–09", accent=NAVY, font_size=11.5
            ),
            "RESIDUAL LEARNING",
            "Predicting only the high-frequency edge residual atop bicubic upsampling boosts PSNR by +5.45 dB and halves Sobel edge error.",
            "残差超分网络不让卷积从零瞎猜所有像素，而是先把双三次插值当成底座，只预测丢失的高频相界残差 ΔI。测试集 PSNR 从 18.78 dB 跃升至 24.23 dB，相体积分数误差降到 0.37%，Sobel 边缘梯度误差砍半以上。",
            4, total
        ),
        section_divider_slide(
            2, "PART 02", "GAN Pitfalls: Mode Collapse & Sharp Hallucinations",
            "Why minimax adversarial training drops polymorphs and fabricates fake textures",
            "8-mode symmetric ring · Perception–Distortion trade-off · Real steel fracture SEM audit",
            PARTS,
            "第二部分解释为什么今天生成式材料大模型纷纷放弃 GAN、转向扩散模型：在材料科学里，GAN 的两个致命缺陷——丢模态和造假纹理——都是科研红线。",
            5, total
        ),
        split_slide(
            "GAN Mode Collapse: Missing 7 of 8 Symmetric Polymorphs",
            fig_06_gan_collapse(),
            code_panel(
                "09c · Vanilla GAN on 8-Mode Symmetric Crystal Ring",
                '''# 8 symmetric crystal basins at radius=2.0, std=0.08
for step in range(320):
    # Train D_gan to distinguish real ring pts vs G_gan(z)
    d_loss = (bce(D_gan(x_real), 1)
              + bce(D_gan(G_gan(z).detach()), 0))
    # Train G_gan to fool D_gan
    g_loss = bce(D_gan(G_gan(z)), 1)

# Generator finds 1 safe mode and parks every z there!''',
                '''Vanilla GAN Mode Coverage: 1 / 8 symmetric modes covered
Counts per mode: [34, 12, 5, 0, 0, 0, 0, 0]''',
                badge="CELL 10–11", accent=CORAL, font_size=11.5
            ),
            "MODE COLLAPSE",
            "Once G finds one mode that fools D, minimax gradients collapse all prior z onto that single basin.",
            "在对称多晶型材料能量面上，存在 8 个物理完全等价的极小值盆地。但由于对抗损失只要求骗过判别器、不考核样本覆盖度，普通 GAN 一旦在某一个盆地得手，就会把所有噪声都坍缩进去，8 个模态直接丢掉 7 个。",
            6, total
        ),
        split_slide(
            "Perception–Distortion Trade-Off: Steel SEM Hallucination Audit",
            fig_07_steel_audit(),
            code_panel(
                "09c · Real Low-Carbon Steel Ductile Fracture Audit",
                '''# 128x128 crop: steel fracture SEM -> 64x64 LR input
bicubic_sr = F.interpolate(
    steel_lr, scale_factor=2, mode="bicubic"
)
cross_sr = sr_net(steel_lr)  # trained on synthetic fields

# Simulate GAN sharp prior: unsharp + sin-ridge bias
steel_halluc = torch.clamp(
    bicubic_sr + 0.14*unsharp + 0.08*sin_ridge, 0.0, 1.0
)
print("Bicubic:", psnr(bicubic_sr),
      "Halluc:", psnr(steel_halluc))''',
                '''Real Steel Fracture SEM Audit:
  Bicubic: 20.50 dB | Cross-Domain SR: 20.01 dB
  Hallucinated Sharp Prior: 18.51 dB (-1.99 dB pixel error!)''',
                badge="CELL 12–13", accent=CORAL, font_size=11.5
            ),
            "SCIENTIFIC RED LINE",
            "Visually crisp GAN textures can drop pixel PSNR by ~2 dB via fabricated ridges—never publish unaudited SR micrographs as raw proof.",
            "把真实的低碳钢韧性断裂电镜图降采样后，对比普通插值与模拟 GAN 的锐化先验。后者虽然肉眼看起来充满清晰的撕裂棱、十分逼真，但定量一算像素级 PSNR 反而比模糊的 Bicubic 暴跌了 1.99 dB！这就是感知–失真权衡：绝不能把未经验证的 AI 超分图直接当作实验证据。",
            7, total
        ),
        section_divider_slide(
            3, "PART 03", "Denoising Diffusion Probabilistic Models (DDPM)",
            "Analytical Gaussian noise alignment & conditional microstructure carving",
            "Closed-form q(x_t | x_0) · Zero prior holes · ConditionalMicroUNet(x_t, t, φ)",
            PARTS,
            "第三部分请出扩散模型 DDPM：它不用对抗博弈，也不压缩成低维窄瓶颈，而是通过物理热力学式的加噪与逆向去噪，同时根治 VAE 先验空洞与 GAN 模式坍缩。",
            8, total
        ),
        split_slide(
            "DDPM Forward Chain: Eliminating Prior Holes Analytically",
            fig_09_ddpm_forward(),
            code_panel(
                "09c · Closed-Form Forward Jumping & SNR Audit",
                '''betas = torch.linspace(1e-4, 0.18, 40)
alphas_bar = torch.cumprod(1.0 - betas, dim=0)

def q_sample(x0, t_idx):
    ab = alphas_bar[t_idx].view(-1, 1, 1, 1)
    eps = torch.randn_like(x0)
    return torch.sqrt(ab) * x0 + torch.sqrt(1.0 - ab) * eps

# Ex 09c-2: Check SNR(t) and terminal norm alignment ||x_T||_2''',
                '''SNR(t=0) = +40.0 dB  -->  SNR(t=39) = -6.2 dB
Terminal Median ||x_T||_2 = 15.63  vs.  N(0, I) Median = 16.01''',
                badge="CELL 14–15", accent=NAVY, font_size=11.5
            ),
            "ZERO PRIOR HOLES",
            "Closed-form jumping guarantees x_T converges to N(0, I) analytically—eliminating VAE Prior Holes and GAN mode collapse.",
            "DDPM 前向过程不需要训练任何神经网络，靠连乘累积信号保留率 α_bar 就可一步跳到任意时刻的加噪图像。到终点 t=39 时，信噪比降到负 6.2 dB，实测终点模长中位数 15.63 与纯高斯分布 16.01 完美重合，彻底消灭了 09a 中的先验空洞。",
            9, total
        ),
        split_slide(
            "Reverse Denoising: Phase-Controlled Microstructure U-Net",
            fig_10_conditional_unet(),
            code_panel(
                "09c · ConditionalMicroUNet Reverse Sampling",
                '''# Reverse step t -> t-1 conditioned on phase fraction phi
for t in reversed(range(T)):
    eps_hat = unet(x, t_norm=t/T, phi=phi_target)
    numer = x - (beta_t / torch.sqrt(1 - ab_t)) * eps_hat
    mean = numer / torch.sqrt(alpha_t)
    noise = torch.sqrt(beta_t) * torch.randn_like(x)
    x = mean + (noise if t > 0 else 0.0)

# Upscale 16x16 morphology to 32x32 via SR-ResCNN
hr_gen = sr_net(x * 0.5 + 0.5)  # check phi_hat vs target''',
                '''Conditioned on phi in {0.30, 0.50, 0.70}:
  Carves sparse islands -> bicontinuous -> dense matrix''',
                badge="CELL 14–16", accent=CORAL, font_size=11.5
            ),
            "CONDITIONAL SCULPTING",
            "Conditioning the U-Net on target phase fraction φ lets DDPM sculpt tailored two-phase morphologies from pure white noise.",
            "在逆向去噪阶段，带跳跃连接的条件 U-Net 同时接收加噪图像、时间步和目标相体积分数 φ，一步步把白噪声里的伪影抠掉，雕刻出指定体积分数 0.30、0.50 或 0.70 的逼真双相显微组织，再串联前面的残差超分网升采样到高分辨率。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "Flow Matching & 3D Periodic Crystal Generation",
            "Straight ODE velocity fields on Euclidean space and the 3D flat torus T³",
            "Conditional Flow Matching · Minimum-image velocity · DiffCSP / MatterGen principles",
            PARTS,
            "第四部分步入全章最前沿：先用流匹配把几百步弯弯曲曲的随机扩散拉直成 12 步确定性 ODE，再把这套速度场搬上三维平环面 T³，从一团碰撞原子气体生成零碰撞钙钛矿与岩盐晶体！",
            11, total
        ),
        split_slide(
            "Flow Matching: 12 Straight ODE Steps Cover All 8 Modes",
            fig_12_flow_matching(),
            code_panel(
                "09c · Conditional Flow Matching & Euler Integration",
                '''# Training: regress constant straight velocity (x1 - x0)
t = torch.rand(B, 1)
xt = (1.0 - t) * x0 + t * x1
loss = F.mse_loss(fm_2d(xt, t), x1 - x0)

# Inference: deterministic Euler ODE in just 12 steps!
x = torch.randn(320, 2)
dt = 1.0 / 12
for k in range(12):
    x = x + dt * fm_2d(x, torch.full((320, 1), k * dt))''',
                '''Flow Matching (12 Euler Steps): 8 / 8 symmetric modes covered!
Counts: [43, 45, 35, 30, 48, 33, 40, 46] (nearly uniform)''',
                badge="CELL 17–18", accent=NAVY, font_size=11.5
            ),
            "STRAIGHT ODE PATHS",
            "Regressing constant velocity (x_1 − x_0) turns 1,000-step noisy diffusion into a deterministic 12-step straight ODE.",
            "流匹配的思想大道至简：既然两点之间直线最短，那就直接在先验噪声 x0 和真实数据 x1 之间连一条直线，让神经网络去学习恒定速度场 x1 − x0。推理时只需短短 12 步确定性欧拉积分，就完美覆盖了全部 8 个对称模态。",
            12, total
        ),
        split_slide(
            "Crystal Topology on T³: Minimum-Image Periodic Velocity",
            fig_13_torus_pbc(),
            code_panel(
                "09c · Torus Minimum-Image Diff & Fourier Encoding",
                '''def wrap_frac(f):
    return torch.remainder(f, 1.0)

def min_image_diff(f1, f0):
    # Shortest vector on periodic torus T^3 in [-0.5, 0.5)
    return torch.remainder(f1 - f0 + 0.5, 1.0) - 0.5

# Fourier features ensure C^inf continuity across 0 <-> 1
feat = torch.cat([
    torch.sin(2 * math.pi * F),
    torch.cos(2 * math.pi * F),
], dim=-1)
# Translation gauge fixing: anchor atom 0 at (0, 0, 0)''',
                '''Ex 09c-4a (f0=0.95 -> f1=0.03):
  Naive Euclidean midpoint: 0.49 (crosses wrong side of cell!)
  Torus Min-Image midpoint: 0.99 (crosses boundary by +0.08)''',
                badge="CELL 19 & 23", accent=CORAL, font_size=11.5
            ),
            "TORUS GEOMETRY",
            "On periodic torus T³, minimum-image displacement and Fourier features prevent artificial cross-cell jumps.",
            "把流匹配推广到三维周期性晶体，绝不能直接用欧氏减法！因为分数坐标 0.95 和 0.03 在周期边界下其实紧挨着，普通欧氏中点会算成 0.49 从晶胞正中间穿过去。必须改用最小镜像周期位移、周期性正余弦傅里叶编码，并把 0 号原子锚定原点消除全局平漂。",
            13, total
        ),
        split_slide(
            "PeriodicCrystalFlowNet: Relaxing Gas to Zero-Clash Crystals",
            fig_14_crystal_flow(),
            code_panel(
                "09c · Joint Lattice + Torus Coordinate Flow Net",
                '''# Predict branch-cut-free endpoint trig (sin, cos 2pi F1)
angle = torch.atan2(sin_f1, cos_f1) / (2.0 * math.pi)
F1_hat = wrap_frac(angle)
v_F = min_image_diff(F1_hat, F_t) / max(1.0 - t, 0.05)

# 20-step Euler ODE from random gas (N=80 per family)
# Frontier: DiffCSP (NeurIPS 23) & MatterGen (Nature 25)
# add SE(3)-equivariant GNNs + species diffusion + E_hull''',
                '''[Random Gas]   Median d_min=1.05 A | Clash (<1.5A)=93.8%
[ABX3 Perovsk] Median d_min=1.82 A | Clash=0.0% | B-X=1.93A
[AB Rocksalt]  Median d_min=2.02 A | Clash=0.0% | a=4.290 A''',
                badge="CELL 20–22", accent=NAVY, font_size=11.5
            ),
            "3D CRYSTAL GENERATION",
            "20-step periodic Euler flow transforms colliding atomic gas (93.8% clash) into 0.0%-clash Wyckoff crystals.",
            "这套仅 60 行的纯 PyTorch 晶体流匹配网络，用三角函数分支无断点地预测终点坐标，仅需 20 步欧拉积分就把碰撞率高达 93.8% 的随机原子气体弛豫为零碰撞的标准钙钛矿与岩盐晶体；工业级 DiffCSP 和 MatterGen 则在此基础上进一步接入等变图网络与 DFT 凸包能筛选。",
            14, total
        ),
        summary_slide(
            "Ch 08–09 Panorama: Choosing the Right Materials Generator",
            [
                ("DAE & β-VAE (09a)", "Bottlenecks & Shells", ["XRD anomaly AUC = 1.000", "SELFIES 100% + Slerp arc", "Guard against Prior Holes"], NAVY),
                ("Autoregressive (09b)", "Sequence Inverse Design", ["Top-10% RNN boosts D–A", "AD >= 0.40 + LCB defense", "SA Score < 4.5 + DFT loop"], CORAL),
                ("GAN (09c)", "Fast Adversarial Textures", ["Minimax drops modes (1/8)", "Steel hallucination -1.99 dB", "Never skip pixel audits"], CORAL),
                ("DDPM & Flow (09c)", "2D/3D Frontier Models", ["Zero prior holes, 8/8 modes", "12–20 step torus T³ ODE", "DiffCSP / MatterGen + E_hull"], NAVY),
            ],
            "NEXT MODULE · Ch 10",
            "Graph Neural Networks & Machine-Learning Interatomic Potentials (CGCNN / PaiNN / MACE)",
            "GRAND SYNTHESIS",
            "Match the generator to the manifold—and always close the loop with physical geometry, uncertainty, and first-principles DFT.",
            "第 09 章生成式材料模型到此圆满收官！我们对比了五大生成范式：没有放之四海而皆准的模型，关键在于让生成架构贴合材料流形（序列、显微场、三维周期环面），并用适用域、不确定性、可合成性与 DFT 闭环把好科学关。下一章第 10 讲，我们将深入支撑晶体生成与分子动力学的图神经网络与机器学习原子势（CGCNN / PaiNN / MACE）！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "09c · Diffusion, Flow Matching & Crystal Generation — AI for Materials Science",
        "Slide Overview · 09c Diffusion, Flow & Crystal Generation",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
