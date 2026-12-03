#!/usr/bin/env python3
"""Build 07c · CNNs, ResNet & Microstructure Segmentation Slide Deck (oe-course-slides style)."""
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
    (1, "01 · 2D Conv Bias"),
    (2, "02 · CNN & D4 Group"),
    (3, "03 · ResNet & Transfer"),
    (4, "04 · U-Net Stereology"),
]


# ── BESPOKE VECTOR FIGURES FOR 07C ───────────────────────────────────────────

def fig_04_mlp_vs_conv() -> str:
    b = []
    # Left card: Flattened MLP disaster
    b.append(svg_card(12, 8, 340, 448, "Flattened MLP: 33.5M Params &amp; Fragile",
                      "Destroys 2D adjacency; binds weights to pixels", CORAL))
    b.append(f'<rect x="34" y="82" width="108" height="108" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<circle cx="72" cy="120" r="14" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<circle cx="108" cy="154" r="11" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="88" y="208" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">256×256 SEM</text>')

    b.append(f'<line x1="146" y1="136" x2="188" y2="136" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="194" y="82" width="136" height="108" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="262" y="114" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">flatten(65,536)</text>')
    b.append(f'<text x="262" y="138" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">× 512 hidden</text>')
    b.append(f'<text x="262" y="164" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">33,554,944 p!</text>')

    b.append(f'<rect x="34" y="242" width="296" height="190" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="270" text-anchor="middle" font-size="12.5" fill="{CORAL}">4-Pixel Shift Test (Cell 10)</text>')
    b.append(f'<text x="182" y="302" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">torch.roll(x_demo - 0.4, 4)</text>')
    b.append(f'<text x="182" y="336" text-anchor="middle" font-size="15" font-family="Consolas, monospace" fill="{CORAL}">cos_sim = 0.434</text>')
    b.append(f'<text x="182" y="368" text-anchor="middle" font-size="11.5" fill="{MUTED}">Severe mismatch after 4-px shift!</text>')
    b.append(f'<text x="182" y="400" text-anchor="middle" font-size="11" fill="{INK}">Small isolated particle drops near 0</text>')

    # Right card: 2D Conv2d inductive bias
    b.append(svg_card(368, 8, 340, 448, "Conv2d: 160 Params &amp; Shift Equivariant",
                      "Local 3×3 receptive field + weight sharing", NAVY))
    b.append(f'<rect x="390" y="82" width="108" height="108" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<circle cx="430" cy="122" r="14" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<rect x="434" y="114" width="24" height="24" fill="none" stroke="{CORAL}" stroke-width="1.8"/>')
    b.append(f'<text x="444" y="208" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">3×3 sliding kernel</text>')

    b.append(f'<line x1="502" y1="136" x2="544" y2="136" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="550" y="82" width="136" height="108" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="618" y="114" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">Conv2d(1, 16, 3)</text>')
    b.append(f'<text x="618" y="138" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">16 × (9 + 1)</text>')
    b.append(f'<text x="618" y="164" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">160 params!</text>')

    b.append(f'<rect x="390" y="242" width="296" height="190" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="270" text-anchor="middle" font-size="12.5" fill="{NAVY}">Translation Equivariance</text>')
    b.append(f'<text x="538" y="302" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">shift(conv(x)) == conv(shift(x))</text>')
    b.append(f'<text x="538" y="336" text-anchor="middle" font-size="15" font-family="Consolas, monospace" fill="{NAVY}">equiv_l1 = 0.00e+00</text>')
    b.append(f'<text x="538" y="368" text-anchor="middle" font-size="11.5" fill="{MUTED}">209,718× fewer params in layer 1</text>')
    b.append(f'<text x="538" y="400" text-anchor="middle" font-size="11" fill="{NAVY}">Detects precipitates anywhere!</text>')
    return svg_wrap("\n".join(b))


def fig_05_sobel_and_formula() -> str:
    b = []
    # Top card: Sobel-X phase boundary filter
    b.append(svg_card(12, 8, 696, 232, "Physical Convolution Kernels: Sobel-X Phase Boundary Detector",
                      "Uniform matrix cancels to 0; bright/dark precipitate rims light up (+/-)", NAVY))
    # Input precipitate schematic
    b.append(f'<rect x="36" y="76" width="136" height="136" rx="8" fill="#E8EDF2" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<circle cx="104" cy="144" r="34" fill="{NAVY}" opacity="0.22" stroke="{NAVY}" stroke-width="1.5"/>')
    b.append(f'<text x="104" y="228" text-anchor="middle" font-size="11" fill="{INK}">Input SEM (32×32)</text>')

    b.append(f'<text x="196" y="150" text-anchor="middle" font-size="18" fill="{MUTED}">*</text>')

    # 3x3 Sobel-X grid
    sobel = [["-1", "0", "+1"], ["-2", "0", "+2"], ["-1", "0", "+1"]]
    gx, gy = 222, 92
    for r in range(3):
        for c in range(3):
            v = sobel[r][c]
            col = CORAL if v.startswith("-") else (NAVY if v.startswith("+") else MUTED)
            b.append(f'<rect x="{gx+c*40}" y="{gy+r*36}" width="36" height="32" rx="4" fill="{WHITE}" stroke="{col}" stroke-width="1.1"/>')
            b.append(f'<text x="{gx+c*40+18}" y="{gy+r*36+21}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{v}</text>')
    b.append(f'<text x="280" y="228" text-anchor="middle" font-size="11" fill="{NAVY}">Sobel-X Kernel (3×3)</text>')

    b.append(f'<line x1="352" y1="144" x2="404" y2="144" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    # Output response map
    b.append(f'<rect x="414" y="76" width="268" height="136" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<path d="M 526 112 A 34 34 0 0 0 526 176" fill="none" stroke="{NAVY}" stroke-width="4"/>')
    b.append(f'<path d="M 566 112 A 34 34 0 0 1 566 176" fill="none" stroke="{CORAL}" stroke-width="4"/>')
    b.append(f'<text x="466" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">+edge</text>')
    b.append(f'<text x="628" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">−edge</text>')
    b.append(f'<text x="548" y="198" text-anchor="middle" font-size="10.5" fill="{MUTED}">Flat interior = 0 (cancelled)</text>')

    # Bottom card: Output dimension & parameter formula + 07c-1 check
    b.append(svg_card(12, 256, 696, 200, "Engineer's Formula Sheet: Output Size &amp; Parameter Count", None, CORAL))
    b.append(f'<rect x="34" y="314" width="340" height="124" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="204" y="344" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">H_out = ⌊(H + 2p − k)/s⌋ + 1</text>')
    b.append(f'<text x="204" y="374" text-anchor="middle" font-size="11.5" fill="{INK}">Same-size trick: k=3, p=1, s=1 → H_out = H</text>')
    b.append(f'<text x="204" y="402" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">params = C_out · (C_in · k² + 1)</text>')

    b.append(f'<rect x="394" y="314" width="292" height="124" rx="8" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="342" text-anchor="middle" font-size="12" fill="{CORAL}">Exercise 07c-1 RGB Check</text>')
    b.append(f'<text x="540" y="370" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">(8,3,64,64) → k=5, s=2, p=1, C=24</text>')
    b.append(f'<text x="540" y="396" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">out = (8, 24, 31, 31)</text>')
    b.append(f'<text x="540" y="420" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">params = 24×(3×25+1) = 1,824</text>')
    return svg_wrap("\n".join(b))


def fig_07_hierarchy_d4() -> str:
    b = []
    # Top card: Hierarchical CNN + GAP pipeline
    b.append(svg_card(12, 8, 696, 186, "Hierarchical Visual Abstraction + Global Average Pooling (GAP)",
                      "Receptive field grows across depth; GAP removes huge Flatten layer", NAVY))
    stages = [
        ("Conv1 (1→16)", "32×32", "Edges &amp; rims", 28, NAVY),
        ("Conv2 (16→32)", "16×16", "Lamellae &amp; grains", 196, NAVY_MID),
        ("Conv3 (32→32)", "8×8", "Needles &amp; clusters", 364, CORAL),
        ("GAP → Linear", "32D → 4", "Resolution-free!", 532, NAVY),
    ]
    for idx, (t1, t2, t3, sx, col) in enumerate(stages):
        b.append(f'<rect x="{sx}" y="78" width="152" height="92" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{sx+76}" y="106" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{col}">{t1}</text>')
        b.append(f'<text x="{sx+76}" y="128" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{t2}</text>')
        b.append(f'<text x="{sx+76}" y="150" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t3}</text>')
        if idx < 3:
            b.append(f'<line x1="{sx+154}" y1="124" x2="{sx+166}" y2="124" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    # Bottom-left: D4 Physics-Compliant Augmentation
    b.append(svg_card(12, 210, 340, 246, "✓ Physics-Safe D₄ Group (8×)", "Isotropic microstructure symmetries", NAVY))
    b.append(f'<rect x="34" y="276" width="296" height="68" rx="7" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="304" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">4 × 90° Rotations × 2 Flips = 8×</text>')
    b.append(f'<text x="182" y="328" text-anchor="middle" font-size="11" fill="{INK}">Zero interpolation blur (exact grid)</text>')
    b.append(f'<text x="36" y="376" font-size="12" fill="{INK}">· Grain size &amp; aspect ratio preserved</text>')
    b.append(f'<text x="36" y="402" font-size="12" fill="{INK}">· Phase area fraction A_A invariant</text>')
    b.append(f'<text x="36" y="428" font-size="12" fill="{NAVY}">· Scale bar calibration untouched</text>')

    # Bottom-right: Forbidden Augmentations
    b.append(svg_card(368, 210, 340, 246, "✗ Forbidden Distortions", "Corrupts materials physics labels", CORAL))
    b.append(f'<rect x="390" y="276" width="296" height="68" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="538" y="304" text-anchor="middle" font-size="12.5" fill="{CORAL}">Anisotropic Stretch / Shear</text>')
    b.append(f'<text x="538" y="328" text-anchor="middle" font-size="11" fill="{INK}">Turns equiaxed grains into laths!</text>')
    b.append(f'<text x="392" y="376" font-size="12" fill="{INK}">· Heavy brightness/contrast jitter</text>')
    b.append(f'<text x="392" y="402" font-size="12" fill="{INK}">  breaks etching/phase contrast</text>')
    b.append(f'<text x="392" y="428" font-size="12" fill="{CORAL}">· Arbitrary angle blur softens edges</text>')
    return svg_wrap("\n".join(b))


def fig_08_4class_benchmark() -> str:
    b = []
    # Top card: 4 synthetic alloy microstructure classes
    b.append(svg_card(12, 8, 696, 178, "4-Class Synthetic Alloy Microstructures (32×32, N_train=260, N_test=100)", None, NAVY))
    classes = [
        ("0: Precipitates", "Spherical bright dots", 28, NAVY),
        ("1: Pearlite", "Oriented lamellae", 196, NAVY_MID),
        ("2: Martensite", "Acicular needles", 364, CORAL),
        ("3: Equiaxed", "Coarse grain network", 532, CORAL_MID),
    ]
    for nm, desc, cx, col in classes:
        b.append(f'<rect x="{cx}" y="68" width="152" height="100" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx+76}" y="94" text-anchor="middle" font-size="12" fill="{col}">{nm}</text>')
        b.append(f'<text x="{cx+76}" y="116" text-anchor="middle" font-size="10.5" fill="{MUTED}">{desc}</text>')
        # Mini motif inside box
        if nm.startswith("0"):
            for dx, dy in [(52,144),(76,138),(100,148)]:
                b.append(f'<circle cx="{cx+dx}" cy="{dy}" r="5" fill="{NAVY}" opacity="0.7"/>')
        elif nm.startswith("1"):
            for k in range(-2, 3):
                b.append(f'<line x1="{cx+50+k*10}" y1="156" x2="{cx+70+k*10}" y2="130" stroke="{NAVY_MID}" stroke-width="2"/>')
        elif nm.startswith("2"):
            b.append(f'<line x1="{cx+40}" y1="154" x2="{cx+112}" y2="132" stroke="{CORAL}" stroke-width="2"/>')
            b.append(f'<line x1="{cx+46}" y1="132" x2="{cx+106}" y2="154" stroke="{CORAL}" stroke-width="2"/>')
        else:
            b.append(f'<polygon points="{cx+52},132 {cx+84},128 {cx+104},148 {cx+74},158 {cx+46},148" fill="none" stroke="{CORAL_MID}" stroke-width="1.8"/>')

    # Bottom card: 40-epoch Test Accuracy Benchmark (Cell 21)
    b.append(svg_card(12, 202, 696, 254, "40-Epoch Benchmark (Cell 21): 14k CNN + D₄ Crushes 148k MLP",
                      "+65.0% accuracy jump with 10.3× fewer parameters", CORAL))
    bars = [
        ("Flattened MLP (148,180 params)", 0.35, "35.0%", CORAL),
        ("CNN + D₄ Aug  ( 14,340 params)", 1.00, "100.0%", NAVY),
    ]
    for i, (lbl, val, txt, col) in enumerate(bars):
        y = 278 + i * 58
        bw = val * 340
        b.append(f'<text x="258" y="{y+20}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="270" y="{y}" width="{bw:.1f}" height="28" rx="5" fill="{col}" opacity="0.86"/>')
        b.append(f'<text x="{282+bw:.1f}" y="{y+20}" font-size="13" font-family="Consolas, monospace" fill="{col}">{txt}</text>')

    b.append(f'<rect x="34" y="396" width="652" height="42" rx="7" fill="{NAVY_TINT}" fill-opacity="0.38" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="360" y="421" text-anchor="middle" font-size="11.5" fill="{NAVY}">Literature link: Azimi et al. (Sci. Rep. 2018) pushed real steel SEM from ~50% → 93.94% via FCNN</text>')
    return svg_wrap("\n".join(b))


def fig_10_resnet_highway() -> str:
    b = []
    # Top card: ResBlock architecture + Jacobian +I
    b.append(svg_card(12, 8, 696, 224, "ResNet Identity Highway: y = x + 0.3 · F(x)",
                      "Derivative ∂y/∂x = I + 0.3·∂F/∂x guarantees an unblocked gradient path", NAVY))
    b.append(f'<rect x="34" y="106" width="76" height="44" rx="7" fill="{WHITE}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<text x="72" y="133" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">x</text>')

    # Main branch F(x)
    b.append(f'<line x1="112" y1="128" x2="174" y2="128" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="180" y="96" width="236" height="64" rx="8" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="298" y="124" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">0.3 · Conv → Tanh → Conv</text>')
    b.append(f'<text x="298" y="144" text-anchor="middle" font-size="11" fill="{MUTED}">residual correction F(x)</text>')
    b.append(f'<line x1="418" y1="128" x2="480" y2="128" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    # Skip identity highway (coral curve over top)
    b.append(f'<path d="M 140 128 L 140 72 L 504 72 L 504 102" fill="none" stroke="{CORAL}" stroke-width="2.2" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="322" y="64" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Identity skip (+x) — gradient highway (+I)</text>')

    # Plus circle & y output
    b.append(f'<circle cx="504" cy="128" r="18" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.6"/>')
    b.append(f'<text x="504" y="133" text-anchor="middle" font-size="16" fill="{CORAL}">+</text>')
    b.append(f'<line x1="524" y1="128" x2="574" y2="128" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="580" y="106" width="104" height="44" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="632" y="133" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">y = x+0.3F</text>')

    b.append(f'<text x="360" y="206" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">∂L/∂x = ∂L/∂y · (I + 0.3·∂F/∂x)  →  +I term never vanishes!</text>')

    # Bottom card: 20-layer Conv Stem Gradient Probe (Cell 27)
    b.append(svg_card(12, 248, 696, 208, "20-Layer Deep Conv Probe (Cell 27): Stem Layer ‖∇W‖",
                      "Identical depth &amp; Tanh activation — skip connection lifts stem gradient by &gt;168,000×", CORAL))
    b.append(f'<text x="230" y="334" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">PlainConv (20 layers):</text>')
    b.append(f'<rect x="244" y="316" width="18" height="24" rx="4" fill="{CORAL}" opacity="0.88"/>')
    b.append(f'<text x="274" y="334" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">2.06e-07  (stem dead!)</text>')

    b.append(f'<text x="230" y="392" text-anchor="end" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">ResNet Highway (20L):</text>')
    b.append(f'<rect x="244" y="374" width="240" height="24" rx="4" fill="{NAVY}" opacity="0.88"/>')
    b.append(f'<text x="496" y="392" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">3.47e-02  (&gt;168,000×!)</text>')
    return svg_wrap("\n".join(b))


def fig_11_transfer_and_proj() -> str:
    b = []
    # Top card: 1x1 stride=2 DownsampleResBlock (07c-2)
    b.append(svg_card(12, 8, 696, 178, "Dimension Alignment (07c-2): DownsampleResBlock with 1×1 Projection",
                      "When H, W shrink &amp; C doubles, skip branch uses 1×1 Conv (stride=2) + BN", NAVY))
    b.append(f'<rect x="32" y="96" width="136" height="44" rx="7" fill="{WHITE}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<text x="100" y="123" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">x (4,16,48,48)</text>')

    b.append(f'<line x1="170" y1="118" x2="220" y2="118" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="226" y="96" width="218" height="44" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="335" y="123" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Main: 3×3 Conv (s=2) + 3×3</text>')

    b.append(f'<path d="M 192 118 L 192 70 L 478 70 L 478 98" fill="none" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="248" y="56" width="176" height="24" rx="5" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="336" y="72" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Skip: 1×1 Conv (s=2) + BN</text>')

    b.append(f'<line x1="446" y1="118" x2="462" y2="118" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<circle cx="478" cy="118" r="15" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.4"/>')
    b.append(f'<text x="478" y="123" text-anchor="middle" font-size="14" fill="{CORAL}">+</text>')
    b.append(f'<line x1="495" y1="118" x2="534" y2="118" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="540" y="96" width="144" height="44" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="612" y="123" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">out (4,32,24,24)</text>')

    # Bottom card: 12-Shot Target Transfer (Cell 30)
    b.append(svg_card(12, 202, 696, 254, "12-Shot Low-Contrast SEM Transfer (Source 200 imgs 99.0% → 80 Target Test)",
                      "Stage 1 freezes backbone (lr=1e-2); Stage 2 at epoch 15 unfreezes proj+b2 (lr=1e-3 / 3e-3)", CORAL))
    bars = [
        ("Scratch (all random, lr=3e-3)", 0.788, "78.8%", MUTED),
        ("Head-Only (freeze trunk, lr=1e-2)", 0.875, "87.5%", NAVY_MID),
        ("Two-Stage (ep 15 unfreeze, 1e-3/3e-3)", 0.913, "91.3%", NAVY),
    ]
    for i, (lbl, val, txt, col) in enumerate(bars):
        y = 278 + i * 54
        bw = val * 300
        b.append(f'<text x="292" y="{y+19}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="304" y="{y+2}" width="{bw:.1f}" height="24" rx="4" fill="{col}" opacity="0.86"/>')
        b.append(f'<text x="{314+bw:.1f}" y="{y+19}" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{txt}</text>')
    return svg_wrap("\n".join(b))


def fig_13_mini_unet() -> str:
    b = []
    # Top card: U-Net encoder-decoder + skip concatenation
    b.append(svg_card(12, 8, 696, 256, "Mini U-Net (23,073 params): Context Bottleneck + Skip Concatenation",
                      "cat([u1, e1], dim=1) restores crisp precipitate boundaries lost during pooling", NAVY))
    # Encoder e1
    b.append(f'<rect x="34" y="84" width="144" height="58" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="106" y="108" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">e1 (16, 32×32)</text>')
    b.append(f'<text x="106" y="128" text-anchor="middle" font-size="10.5" fill="{MUTED}">high-res rims</text>')

    # Down arrow to bottleneck
    b.append(f'<line x1="106" y1="144" x2="180" y2="190" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="114" y="178" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">MaxPool(2)</text>')

    # Bottleneck
    b.append(f'<rect x="184" y="182" width="166" height="58" rx="7" fill="{NAVY_TINT}" fill-opacity="0.48" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="267" y="206" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">bot (32, 16×16)</text>')
    b.append(f'<text x="267" y="226" text-anchor="middle" font-size="10.5" fill="{MUTED}">global shading context</text>')

    # Up arrow to u1/cat
    b.append(f'<line x1="352" y1="190" x2="416" y2="144" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="412" y="178" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">ConvTranspose2d</text>')

    # Skip concatenation dashed coral line
    b.append(f'<line x1="180" y1="113" x2="394" y2="113" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="287" y="103" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">cat([u1, e1], dim=1)</text>')

    # Decoder cat -> out
    b.append(f'<rect x="400" y="84" width="142" height="58" rx="7" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="471" y="108" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">cat (32, 32×32)</text>')
    b.append(f'<text x="471" y="128" text-anchor="middle" font-size="10.5" fill="{MUTED}">edges + context</text>')

    b.append(f'<line x1="544" y1="113" x2="574" y2="113" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="580" y="84" width="106" height="58" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="633" y="108" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">out (1,32×32)</text>')
    b.append(f'<text x="633" y="128" text-anchor="middle" font-size="10.5" fill="{MUTED}">mask logits</text>')

    # Bottom card: 07c-3 Skip Ablation
    b.append(svg_card(12, 280, 696, 176, "Ablation Proof (Exercise 07c-3): Why Skip Concatenation Matters", None, CORAL))
    b.append(f'<rect x="34" y="338" width="314" height="98" rx="8" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="366" text-anchor="middle" font-size="12.5" fill="{CORAL}">Plain Autoencoder (use_skip=False)</text>')
    b.append(f'<text x="191" y="394" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{CORAL}">Test IoU = 0.927</text>')
    b.append(f'<text x="191" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">Blurry precipitate boundaries</text>')

    b.append(f'<rect x="372" y="338" width="314" height="98" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="529" y="366" text-anchor="middle" font-size="12.5" fill="{NAVY}">Mini U-Net (use_skip=True)</text>')
    b.append(f'<text x="529" y="394" text-anchor="middle" font-size="14" font-family="Consolas, monospace" fill="{NAVY}">Test IoU = 0.965</text>')
    b.append(f'<text x="529" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">Crisp high-resolution boundaries</text>')
    return svg_wrap("\n".join(b))


def fig_14_otsu_vs_unet() -> str:
    b = []
    # Top card: Uneven illumination SEM segmentation benchmark (Cells 39 & 42)
    b.append(svg_card(12, 8, 696, 266, "Shaded SEM Benchmark (40 test imgs, ±0.45 ramp, True A_A = 15.7%)",
                      "Dummy PixelAcc trap vs. Otsu global failure vs. Mini U-Net (60 ep)", NAVY))
    rows = [
        ("Dummy All-Zero", "84.8% (trap!)", "0.000", "0.000", "15.2%", MUTED),
        ("Otsu Threshold", "79.2%",         "0.495", "0.634", "20.6%", CORAL),
        ("Mini U-Net (60ep)", "98.0%",      "0.876", "0.933", "1.2%",  NAVY),
    ]
    for i, (nm, acc, iou, dice, aa, col) in enumerate(rows):
        y = 80 + i * 58
        b.append(f'<rect x="28" y="{y}" width="664" height="44" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="42" y="{y+27}" font-size="12.5" fill="{col}">{nm}</text>')
        b.append(f'<text x="278" y="{y+27}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Acc={acc}</text>')
        b.append(f'<text x="394" y="{y+27}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{col}">IoU={iou}</text>')
        b.append(f'<text x="514" y="{y+27}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">Dice={dice}</text>')
        b.append(f'<text x="678" y="{y+27}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{col}">A_A err={aa}</text>')

    # Bottom card: Metrics & Delesse stereology theorem
    b.append(svg_card(12, 290, 696, 166, "Quantitative Alloy Stereology: From Masks to 3D Volume Fraction", None, CORAL))
    b.append(f'<rect x="34" y="346" width="314" height="92" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="191" y="372" text-anchor="middle" font-size="12" fill="{NAVY}">Overlap Metrics (Minority Phase)</text>')
    b.append(f'<text x="191" y="396" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">IoU = |P ∩ G| / |P ∪ G|</text>')
    b.append(f'<text x="191" y="420" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">Dice = 2|P ∩ G| / (|P| + |G|)</text>')

    b.append(f'<rect x="372" y="346" width="314" height="92" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="529" y="372" text-anchor="middle" font-size="12" fill="{CORAL}">Delesse Principle &amp; Sizing</text>')
    b.append(f'<text x="529" y="396" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">V_V (3D vol) = A_A (2D area)</text>')
    b.append(f'<text x="529" y="420" text-anchor="middle" font-size="11" fill="{NAVY}">A_A err 1.2% (~17× Otsu) · R_eq 3.08 vs 3.12</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 07C",
            "CNNs, ResNet & Microstructure Segmentation",
            "2D Inductive Bias, D4 Symmetry, Skip Highways & U-Net Alloy Stereology",
            "Companion Notebook: 07c_cnn_resnet_and_microstructure_segmentation.ipynb",
            "大家好，欢迎回到《材料科学中的人工智能》第七章第三节 07c：卷积神经网络、残差连接与显微组织语义分割。当数据切换到金相、SEM 和 TEM 显微图像时，深度学习凭借空间归纳偏置展现出绝对统治力。",
            total
        ),
        roadmap_slide(
            "Lecture 07c Roadmap: Materials Computer Vision",
            [
                ("PART 01", "2D Conv Bias", ["Flatten MLP: 33.5M params!", "3×3 Conv2d: only 160 params", "Shift equivariance: L1=0", "Sobel & conv size formula"], NAVY),
                ("PART 02", "CNN & D4 Group", ["Conv1→Conv2→Conv3→GAP", "8× lossless D4 symmetry", "4-class alloy benchmark", "CNN 100.0% vs MLP 35.0%"], CORAL),
                ("PART 03", "ResNet & Transfer", ["y = x + 0.3·F(x) highway", "20-layer stem: +168,000×", "1×1 stride-2 projection", "12-shot 2-stage: 91.3%"], NAVY),
                ("PART 04", "U-Net Stereology", ["Encoder-decoder + skips", "Skip ablation: 0.927→0.965", "Beats Otsu shaded SEM", "IoU 0.876, A_A err 1.2%"], CORAL),
            ],
            "GOAL",
            "Exploit 2D translation equivariance and D4 symmetry for tiny-data microscopy, stabilize depth with ResNet, and quantify phase fractions via U-Net.",
            "07c 节分四部分：第一部分算清展平 MLP 的三千万参数灾难与卷积平移等变性；第二部分结合 D4 群 8 倍无损增强以 1.4 万参数 CNN 在四类金相拿满分；第三部分用 ResNet 残差高速路和 12-shot 两阶段迁移微调达到 91.3%；第四部分用 Mini U-Net 击败非均匀光照下的 Otsu 提取体视学体积分数。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Inductive Bias of 2D Convolutions",
            "Local receptive fields, weight sharing, and translation equivariance",
            "33,554,944 vs 160 params · 4-px shift cos=0.434 vs equiv_l1=0.00e+00 · Sobel filter",
            PARTS,
            "第一部分深入二维卷积的物理归纳偏置：像素具有严格的二维空间邻接关系，局部感受野和权重共享是显微图像理解的基石。",
            3, total
        ),
        split_slide(
            "Flattened MLP Disaster vs. 2D Conv Inductive Bias",
            fig_04_mlp_vs_conv(),
            code_panel(
                "07c · 4-Pixel Shift Vulnerability vs. Conv2d",
                '''x_shifted = torch.roll(x_demo, shifts=4, dims=-1)
cos_flatten = F.cosine_similarity(
    (x_demo - 0.4).flatten(),
    (x_shifted - 0.4).flatten(), dim=0).item()

orig_s = torch.roll(F.conv2d(x_demo, kernels[1:2], padding=1), 4, -1)
shif_c = F.conv2d(x_shifted, kernels[1:2], padding=1)
equiv_l1 = (orig_s[:,:,2:-2,5:-2] - shif_c[:,:,2:-2,5:-2]).abs().mean()''',
                '''Flatten cos_sim (bg-sub, 4px shift) : 0.434 (mismatch!)
Conv2d interior equivariance L1     : 0.00e+00 (exact!)
Layer-1 params: Flatten MLP 33,554,944 vs Conv2d 160''',
                badge="CELL 10", accent=CORAL, font_size=12.0
            ),
            "INDUCTIVE BIAS",
            "Flattening binds weights to fixed pixel indices (cos_sim=0.434 after 4-px shift); 3×3 Conv2d cuts params 209,718× with 0.00e+00 shift error.",
            "把 256×256 电镜图直接展平送进 512 神经元全连接层需要 3,355 万参数，且仅仅把析出相平移 4 个像素，去背景后的展平向量余弦相似度就跌到 0.434；而 16 个 3×3 卷积核仅 160 参数，平移等变误差严格为 0.00e+00。",
            4, total
        ),
        split_slide(
            "2D Conv Output Formula & Sobel Phase-Boundary Filter",
            fig_05_sobel_and_formula(),
            code_panel(
                "07c · Shape Trace & Global Average Pooling",
                '''c1  = nn.Conv2d(1, 16, kernel_size=3, padding=1)
p1  = nn.MaxPool2d(2)
c2  = nn.Conv2d(16, 32, kernel_size=3, padding=1)
gap = nn.AdaptiveAvgPool2d(1)

z1 = F.relu(c1(x_trace))   # (4, 16, 32, 32)
z2 = F.relu(c2(p1(z1)))    # (4, 32, 16, 16)
z_gap = gap(z2).flatten(1) # (4, 32)''',
                '''Input : (4,  1, 32, 32)
Conv1 : (4, 16, 32, 32) (params=160)
Conv2 : (4, 32, 16, 16) (params=4640)
GAP   : (4, 32) -> 07c-1: (8,24,31,31), 1824 params''',
                badge="CELL 08–14", accent=NAVY, font_size=12.2
            ),
            "DIMENSIONS & FILTERS",
            "Conv2d learns generalized Sobel filters; use H_out = floor((H+2p-k)/s)+1 and GAP to decouple parameters from image resolution.",
            "Sobel 垂直边缘核扫过平坦基体时正负抵消为零，跨过析出相左右界面时瞬间亮起。记住输出尺寸公式 floor((H+2p-k)/s)+1，并验证练习 07c-1：3 通道 64×64 经 k=5, s=2, p=1, C_out=24 输出为 (8, 24, 31, 31)，参数量 1,824 个。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Hierarchical Features & D4 Physics Augmentation",
            "Multi-scale microstructure abstraction and lossless symmetry expansion",
            "Conv1→Conv2→Conv3→GAP · D4 8× symmetry · 4-class alloy classification benchmark",
            PARTS,
            "第二部分展示多层卷积如何由浅入深捕获边缘、片层与马氏体针束，并用严格遵守物理定律的 D4 对称群完成 8 倍无损增强。",
            6, total
        ),
        split_slide(
            "CNN Feature Hierarchy & D4 Physics-Compliant Augmentation",
            fig_07_hierarchy_d4(),
            code_panel(
                "07c · Lossless D4 Dihedral Symmetry Augment",
                '''def d4_augment(xb):
    # Random 90-deg rotations (k=0,1,2,3)
    k = int(torch.randint(0, 4, (1,)).item())
    out = torch.rot90(xb, k=k, dims=(-2, -1))
    # Random horizontal reflection (x2 -> 8 symmetries)
    if torch.rand(1).item() < 0.5:
        out = torch.flip(out, dims=(-1,))
    return out''',
                '''D4 symmetries = 4 rotations x 2 flips = 8x lossless
Preserves grain size, aspect ratio & scale bar!''',
                badge="CELL 19", accent=NAVY, font_size=12.2
            ),
            "PHYSICS AUGMENTATION",
            "For isotropic micrographs, D4 rotations & flips give 8× lossless data without distorting grain aspect ratios or etching contrast.",
            "各向同性金相照片在 4 次 90° 旋转乘以水平翻转构成的 D4 群下物理完全等效，提供 8 倍零插值模糊的无损扩充，晶粒尺寸、面积分数和标尺比例毫发无伤；而自然图像常用的不等比拉伸或大幅亮度抖动会直接破坏组织物理特征。",
            7, total
        ),
        split_slide(
            "4-Class Microstructure Benchmark: 14k CNN vs. 148k MLP",
            fig_08_4class_benchmark(),
            code_panel(
                "07c · Flattened MLP vs. CNN + D4 (40 Epochs)",
                '''mlp_cls = nn.Sequential(
    nn.Flatten(), nn.Linear(32*32, 144),
    nn.ReLU(), nn.Linear(144, 4))
cnn_cls = nn.Sequential(
    nn.Conv2d(1,16,3,padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(16,32,3,padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(32,32,3,padding=1), nn.BatchNorm2d(32), nn.ReLU(),
    nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(32, 4))''',
                '''Flattened MLP | params = 148,180 | Test Acc =  35.0%
CNN + D4      | params =  14,340 | Test Acc = 100.0% (+65%!)''',
                badge="CELL 21", accent=CORAL, font_size=12.0
            ),
            "EFFICIENCY & ACCURACY",
            "With 10.3× fewer parameters (14,340 vs 148,180) and 40 epochs of D4 training, CNN hits 100.0% vs Flattened MLP's 35.0%.",
            "在球状析出相、珠光体、马氏体和等轴晶四类随机位置与朝向的金相测试集上，148,180 参数的展平 MLP 仅拿到 35.0% 准确率；而仅 14,340 参数的轻量 CNN 配合 D4 增强训练 40 轮即拿下 100.0% 满分！",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "ResNet Identity Highways & Few-Shot Transfer",
            "Solving 20-layer gradient decay and fine-tuning on 12 micrographs",
            "y = x + 0.3·F(x) · 1×1 stride-2 projection · 12-shot two-stage fine-tuning",
            PARTS,
            "第三部分攻克超深网络训练退化与极小样本迁移难题：用一行 +x 恒等高速公路拯救 20 层网络，并在每类仅 3 张图的 12-shot 目标域上实现高精微调。",
            9, total
        ),
        split_slide(
            "ResNet Identity Highway: The +x Gradient Shortcut",
            fig_10_resnet_highway(),
            code_panel(
                "07c · 20-Layer Deep Conv Gradient Probe",
                '''class ResBlock(nn.Module):
    def __init__(self, ch):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(ch, ch, 3, padding=1), nn.Tanh(),
            nn.Conv2d(ch, ch, 3, padding=1))
    def forward(self, x):
        return x + 0.3 * self.net(x)  # +I highway!

g_plain = check_deep_grad_profile(PlainBlock, n_blocks=10)
g_res   = check_deep_grad_profile(ResBlock,   n_blocks=10)''',
                '''PlainConv (20 layers) stem ||dW|| = 2.06e-07 (vanished!)
ResNet    (20 layers) stem ||dW|| = 3.47e-02 (>168,000x!)''',
                badge="CELL 27", accent=NAVY, font_size=12.0
            ),
            "IDENTITY HIGHWAY",
            "Adding +x creates an identity +I term in backpropagation, boosting 20-layer stem gradients >168,000× (2.06e-07 → 3.47e-02).",
            "在相同 20 层与 Tanh 激活下，普通直连网络反向传回最浅层 stem 时梯度萎缩至 2.06e-07；仅加上一句 x + 0.3*F(x)，求导出现单位阵 +I 恒等高速路，stem 梯度稳稳保持在 3.47e-02，暴增十六万八千多倍！",
            10, total
        ),
        split_slide(
            "1×1 Projection & 12-Shot Two-Stage Transfer Protocol",
            fig_11_transfer_and_proj(),
            code_panel(
                "07c · 12-Shot Two-Stage Fine-Tuning",
                '''# Stage 1 (ep 0..14): freeze trunk, train head (lr=1e-2)
for p in m.parameters(): p.requires_grad = False
for p in m.head.parameters(): p.requires_grad = True
opt1 = torch.optim.Adam(m.head.parameters(), lr=1e-2)

# Stage 2 (ep 15..39): unfreeze proj + b2 at 1e-3 / 3e-3
if mode == "Two-Stage" and ep == 15:
    for p in m.proj.parameters(): p.requires_grad = True
    for p in m.b2.parameters(): p.requires_grad = True''',
                '''12-shot Target [Scratch  ] -> Test Acc = 78.8%
12-shot Target [Head-Only] -> Test Acc = 87.5%
12-shot Target [Two-Stage] -> Test Acc = 91.3%''',
                badge="CELL 30 & 07c-2", accent=CORAL, font_size=12.0
            ),
            "FEW-SHOT TRANSFER",
            "Use 1×1 stride-2 shortcuts when resolution halves; on 12 micrographs, freeze trunk first (87.5%) then unfreeze gently (91.3%).",
            "降采样残差块需用 stride=2 的 1×1 卷积+BN 对齐通道与分辨率 (07c-2)。面对每类仅 3 张的 12-shot 低衬度电镜图，切忌一开始全网解冻冲毁主干滤波器：先冻结主干以 lr=1e-2 训分类头拿到 87.5%（胜过从头训的 78.8%），第 15 轮再以 1e-3/3e-3 低学习率两阶段解冻高层至 91.3%。",
            11, total
        ),
        section_divider_slide(
            4, "PART 04", "U-Net Segmentation & Alloy Stereology",
            "Pixel-wise phase segmentation under harsh uneven SEM illumination",
            "Encoder-decoder · cat([u1, e1]) skips · BCE + 0.5 Soft Dice · Delesse V_V = A_A",
            PARTS,
            "第四部分从整图分类迈向像素级语义分割与材料体视学定量分析：用 Mini U-Net 在强非均匀光照电镜图上击败传统 Otsu 算法，精确提取体积分数与颗粒等效半径。",
            12, total
        ),
        split_slide(
            "Mini U-Net: Encoder–Decoder & Skip Concatenation",
            fig_13_mini_unet(),
            code_panel(
                "07c · MiniUNet Forward & Tensor Trace",
                '''class MiniUNet(nn.Module):
    def forward(self, x):
        e1  = self.enc1(x)              # (B, 16, 32, 32)
        b   = self.bot(self.pool(e1))   # (B, 32, 16, 16)
        u1  = self.up(b)                # (B, 16, 32, 32)
        cat = torch.cat([u1, e1], dim=1)# (B, 32, 32, 32)
        return self.dec1(cat)           # (B,  1, 32, 32)''',
                '''e1=(2,16,32,32) -> bot=(2,32,16,16) -> cat=(2,32,32,32)
MiniUNet params = 23,073 | Skip ablation: 0.927 -> 0.965 IoU''',
                badge="CELL 41 & 07c-3", accent=NAVY, font_size=12.2
            ),
            "SKIP CONCATENATION",
            "U-Net's torch.cat([u1, e1], dim=1) fuses global shading context with crisp shallow edges, lifting ablation IoU from 0.927 to 0.965.",
            "Mini U-Net 先下采样压缩提取大尺度照明背景上下文，再转置卷积上采样恢复原图尺寸，并利用 torch.cat([u1, e1], dim=1) 把浅层高分辨率边缘直接拼接过来。练习 07c-3 消融证实：砍掉跳跃拼接后边缘发糊，IoU 从 0.965 跌至 0.927。",
            13, total
        ),
        split_slide(
            "Beating Uneven Illumination: Otsu Failure vs. U-Net",
            fig_14_otsu_vs_unet(),
            code_panel(
                "07c · BCE + Soft Dice Training (60 Epochs)",
                '''DICE_WEIGHT = 0.5
for _ in range(60):
    logits = unet(Xtr_s)
    probs = torch.sigmoid(logits)
    soft_dice = 1.0 - (2.0*(probs*Mtr_s).sum() + 1e-5) / (
        probs.sum() + Mtr_s.sum() + 1e-5)
    loss = F.binary_cross_entropy_with_logits(logits, Mtr_s)
    loss = loss + DICE_WEIGHT * soft_dice''',
                '''Dummy All-Zero    | Acc=84.8% (trap!) | IoU=0.000 | A_A=15.2%
Otsu Global       | Acc=79.2%         | IoU=0.495 | A_A=20.6%
Mini U-Net (60ep) | Acc=98.0%         | IoU=0.876 | A_A= 1.2%''',
                badge="CELL 39–42", accent=CORAL, font_size=12.0
            ),
            "STEREOLOGY LOOP",
            "PixelAcc misleads on sparse phases (Dummy=84.8%, IoU=0); 60-ep Mini U-Net reaches IoU=0.876, Dice=0.933, and 1.2% A_A err (~17× Otsu).",
            "在 ±0.45 强斜坡光照测试集（真实 A_A=15.7%）上，全零哑模型 PixelAcc 虚高达 84.8% 但 IoU=0；Otsu 全局阈值把亮处基体误判为析出相，IoU 仅 0.495、A_A 误差达 20.6%。仅 2.3 万参数的 Mini U-Net 经 60 轮 BCE+Soft Dice 训练后，PixelAcc=98.0%、IoU=0.876、Dice=0.933，A_A 平均误差压低到 1.2%（约 17 倍提升），由 Delesse 定理即得三维体积分数与等效半径 R_eq！",
            14, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 07c",
            [
                ("01 · CONV2D", "Inductive Bias", ["33.5M → 160 params", "4-px shift: cos=0.434 vs L1=0", "Sobel & conv size formula"], NAVY),
                ("02 · D4 + GAP", "4-Class Benchmark", ["Conv1→Conv2→Conv3→GAP", "8× lossless D4 symmetry", "CNN 100.0% vs MLP 35.0%"], CORAL),
                ("03 · RESNET", "Deep & Few-Shot", ["y = x + 0.3F(x) (+168,000×)", "1×1 stride-2 projection", "12-shot: 78.8→87.5→91.3%"], NAVY),
                ("04 · U-NET", "Alloy Stereology", ["Skip cat([u1, e1]) → 0.965", "60-ep IoU 0.876 (vs Otsu 0.495)", "A_A err 1.2% (~17× better)"], CORAL),
            ],
            "NEXT CHAPTER · 08a",
            "08a_tokenization_embeddings_and_seq_probe.ipynb — SMILES Tokenization, Embeddings & Attention",
            "PRACTICE",
            "Complete Exercises 07c-1..3 (conv shape, DownsampleResBlock, U-Net skip ablation) and 07d Ex 6–8.",
            "总结今天 07c 四大收获：二维卷积平移等变且省参数、D4 群 8 倍无损增强配合 GAP 在四类金相拿 100.0%、ResNet 恒等高速路配合两阶段微调在 12-shot 达到 91.3%、Mini U-Net 在非均匀光照下 IoU=0.876 并把体视学误差压到 1.2%。下一章第 08 讲见！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "07c · CNNs, ResNet & Microstructure Segmentation — AI for Materials Science",
        "Slide Overview · 07c CNNs, ResNet & Microstructure Segmentation",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
