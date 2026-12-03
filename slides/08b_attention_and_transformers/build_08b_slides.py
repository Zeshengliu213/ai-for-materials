#!/usr/bin/env python3
"""Build 08b · Attention Mechanisms & Transformers Slide Deck."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Scaled Attention"),
    (2, "02 · Multi-Head & Block"),
    (3, "03 · Families & KV-Cache"),
    (4, "04 · Reaction Translation"),
]


# ── BESPOKE VECTOR FIGURES FOR 08B ───────────────────────────────────────────

def fig_04_scaled_attention() -> str:
    b = []
    # Top Card: 4-step QKV Pipeline + SMILES O(1) Ring Closure Shortcut
    b.append(svg_card(12, 8, 696, 252, "4-Step QKV Pipeline: Attention(Q, K, V) = softmax(Q Kᵀ / √d_k + M) V",
                      "SMILES ring-closure token c1 queries position 1 directly in O(1) path length", NAVY))

    boxes = [
        ("1. Linear Proj", "X → Q, K, V\nQuery / Key / Val", NAVY, WHITE),
        ("2. Dot Product", "S = Q Kᵀ / √d_k\nVar(q·k): d_k → 1", NAVY, WHITE),
        ("3. Mask + Softmax", "A = softmax(S + M)\nRow sums = 1.0", CORAL, CORAL_TINT),
        ("4. Weighted Sum", "Out = A · V\nContext mix", NAVY, WHITE),
    ]
    for i, (hd, sub, col, fill) in enumerate(boxes):
        bx = 28 + i * 168
        fop = "0.45" if fill == CORAL_TINT else "1.0"
        b.append(f'<rect x="{bx}" y="76" width="144" height="84" rx="7" fill="{fill}" fill-opacity="{fop}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{bx+72}" y="98" text-anchor="middle" font-size="11.5" fill="{col}">{hd}</text>')
        for j, ln in enumerate(sub.split("\n")):
            b.append(f'<text x="{bx+72}" y="{120 + j*18}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{ln}</text>')
        if i < 3:
            b.append(f'<line x1="{bx+146}" y1="118" x2="{bx+165}" y2="118" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')

    # Direct O(1) ring-closure arc on SMILES
    b.append(f'<rect x="28" y="176" width="664" height="68" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="44" y="218" font-size="13" font-family="Consolas, monospace" fill="{INK}">SMILES: </text>')
    b.append(f'<text x="112" y="218" font-size="14" font-family="Consolas, monospace" fill="{CORAL}">c1</text>')
    b.append(f'<text x="132" y="218" font-size="14" font-family="Consolas, monospace" fill="{INK}">ccc(-c2cccs2)cc</text>')
    b.append(f'<text x="268" y="218" font-size="14" font-family="Consolas, monospace" fill="{CORAL}">1</text>')
    b.append(f'<path d="M 122 200 Q 196 170 271 198" fill="none" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="330" y="206" font-size="11.5" fill="{NAVY}">Direct O(1) interaction across 17 characters</text>')
    b.append(f'<text x="330" y="226" font-size="10.5" fill="{MUTED}">No O(T) RNN sequential forgetting along the ring!</text>')

    # Bottom Card: Entropy Check (d_k = 256, T = 16)
    b.append(svg_card(12, 276, 696, 180, "Quantitative Saturation Proof (d_k = 256, T = 16, max entropy = 2.773)", None, CORAL))

    # Left metric (Unscaled)
    b.append(f'<rect x="28" y="330" width="320" height="110" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="188" y="352" text-anchor="middle" font-size="12.5" fill="{CORAL}">Unscaled (Q Kᵀ)  →  Var = 256</text>')
    b.append(f'<rect x="48" y="366" width="280" height="16" rx="4" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<rect x="48" y="366" width="6" height="16" rx="3" fill="{CORAL}"/>')
    b.append(f'<text x="188" y="404" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">Mean Entropy = 0.050 (Collapsed!)</text>')
    b.append(f'<text x="188" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Near one-hot saturation → vanishing gradients</text>')

    # Right metric (Scaled)
    b.append(f'<rect x="372" y="330" width="320" height="110" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="532" y="352" text-anchor="middle" font-size="12.5" fill="{NAVY}">Scaled (Q Kᵀ / √256)  →  Var = 1</text>')
    b.append(f'<rect x="392" y="366" width="280" height="16" rx="4" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<rect x="392" y="366" width="235" height="16" rx="4" fill="{NAVY}" opacity="0.85"/>')
    b.append(f'<text x="532" y="404" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{NAVY}">Mean Entropy = 2.326 (Healthy!)</text>')
    b.append(f'<text x="532" y="424" text-anchor="middle" font-size="10.5" fill="{MUTED}">Smooth attention weights → stable backprop</text>')
    return svg_wrap("\n".join(b))


def fig_05_causal_mask() -> str:
    b = []
    # Top Card: 6x6 Upper-Triangular Causal Mask + Perturbation Test
    b.append(svg_card(12, 8, 696, 286, "Upper-Triangular Causal Mask M (6 × 6 Matrix)",
                      "Setting M[i, j &gt; i] = −∞ forces future softmax weights strictly to 0.0", NAVY))

    # 6x6 matrix on left
    cell = 30
    gx, gy = 54, 92
    for i in range(6):
        b.append(f'<text x="{gx - 10}" y="{gy + i*cell + 20}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">q{i}</text>')
        b.append(f'<text x="{gx + i*cell + 15}" y="{gy - 7}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">k{i}</text>')
        for j in range(6):
            cx = gx + j * cell
            cy = gy + i * cell
            masked = j > i
            fill = CORAL_TINT if masked else NAVY_TINT
            stroke = CORAL if masked else NAVY
            txt = "−∞" if masked else "✓"
            tcol = CORAL if masked else NAVY
            b.append(f'<rect x="{cx+1}" y="{cy+1}" width="{cell-2}" height="{cell-2}" rx="3" fill="{fill}" fill-opacity="0.6" stroke="{stroke}" stroke-width="0.9"/>')
            b.append(f'<text x="{cx+15}" y="{cy+19}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{tcol}">{txt}</text>')

    # Perturbation test on right
    b.append(f'<rect x="282" y="84" width="406" height="44" rx="7" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="485" y="103" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Perturbation Test: V_pert[:, t=5, :] += 100.0</text>')
    b.append(f'<text x="485" y="120" text-anchor="middle" font-size="10.5" fill="{MUTED}">Does changing the last future token affect output at t = 0?</text>')

    b.append(f'<line x1="385" y1="130" x2="385" y2="156" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="585" y1="130" x2="585" y2="156" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')

    b.append(f'<rect x="282" y="160" width="194" height="114" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="379" y="184" text-anchor="middle" font-size="12" fill="{NAVY}">With Causal Mask</text>')
    b.append(f'<text x="379" y="214" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">||Δout_(t=0)||₂</text>')
    b.append(f'<text x="379" y="236" text-anchor="middle" font-size="15" font-family="Consolas, monospace" fill="{NAVY}">= 0.000000</text>')
    b.append(f'<text x="379" y="260" text-anchor="middle" font-size="10.5" fill="{MUTED}">Strict zero future leak!</text>')

    b.append(f'<rect x="494" y="160" width="194" height="114" rx="7" fill="{CORAL_TINT}" fill-opacity="0.38" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="591" y="184" text-anchor="middle" font-size="12" fill="{CORAL}">Without Mask</text>')
    b.append(f'<text x="591" y="214" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">||Δout_(t=0)||₂</text>')
    b.append(f'<text x="591" y="236" text-anchor="middle" font-size="15" font-family="Consolas, monospace" fill="{CORAL}">= 3.720</text>')
    b.append(f'<text x="591" y="260" text-anchor="middle" font-size="10.5" fill="{CORAL}">Future answer leaked!</text>')

    # Bottom Card: Bidirectional vs Causal Usage
    b.append(svg_card(12, 310, 696, 146, "Bidirectional vs. Causal Attention Design Choice", None, CORAL))
    b.append(f'<rect x="28" y="364" width="322" height="76" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="388" text-anchor="middle" font-size="12" fill="{NAVY}">Encoder-Only (MatSciBERT / ChemBERTa)</text>')
    b.append(f'<text x="189" y="410" text-anchor="middle" font-size="11" fill="{INK}">No causal mask — sees left &amp; right context</text>')
    b.append(f'<text x="189" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">Best for property prediction &amp; paper NER</text>')

    b.append(f'<rect x="370" y="364" width="322" height="76" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="531" y="388" text-anchor="middle" font-size="12" fill="{CORAL}">Decoder-Only (GPT / Llama / ChemLLM)</text>')
    b.append(f'<text x="531" y="410" text-anchor="middle" font-size="11" fill="{INK}">Causal mask M — token t sees only 0…t</text>')
    b.append(f'<text x="531" y="428" text-anchor="middle" font-size="10.5" fill="{MUTED}">Enables parallel Teacher Forcing without peeking</text>')
    return svg_wrap("\n".join(b))


def fig_07_multihead() -> str:
    b = []
    # Top Card: Multi-Head Subspace Split & Merge
    b.append(svg_card(12, 8, 696, 268, "Subspace Splitting: (B, T, d_model) → (B, h, T, d_k) → Concat · W_O",
                      "Example: d_model = 128 split into h = 4 parallel heads (d_k = 32 each)", NAVY))

    # Left Input Block
    b.append(f'<rect x="26" y="114" width="112" height="92" rx="7" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="82" y="148" text-anchor="middle" font-size="12" fill="{NAVY}">Input X</text>')
    b.append(f'<text x="82" y="168" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">(B, T, 128)</text>')
    b.append(f'<text x="82" y="188" text-anchor="middle" font-size="9.5" fill="{MUTED}">view+transpose</text>')

    # 4 Head Cards in center
    heads = [
        ("Head 1 (d_k=32)", "Ring closure c1…1", NAVY),
        ("Head 2 (d_k=32)", "Functional -B(OH)₂", NAVY),
        ("Head 3 (d_k=32)", "Conjugated π chain", CORAL),
        ("Head 4 (d_k=32)", "Branch parens (…)", NAVY),
    ]
    for i, (htitle, hsub, col) in enumerate(heads):
        hy = 74 + i * 46
        b.append(f'<line x1="140" y1="160" x2="210" y2="{hy+18}" stroke="{NAVY}" stroke-width="1.1" marker-end="url(#aNavy)"/>')
        b.append(f'<rect x="214" y="{hy}" width="256" height="36" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="226" y="{hy+22}" font-size="11" font-family="Consolas, monospace" fill="{col}">{htitle}</text>')
        b.append(f'<text x="458" y="{hy+22}" text-anchor="end" font-size="10.5" fill="{INK}">{hsub}</text>')
        b.append(f'<line x1="472" y1="{hy+18}" x2="536" y2="160" stroke="{CORAL}" stroke-width="1.1" marker-end="url(#aCoral)"/>')

    # Right Concat Block
    b.append(f'<rect x="540" y="114" width="152" height="92" rx="7" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="616" y="144" text-anchor="middle" font-size="11.5" fill="{CORAL}">Concat · W_O</text>')
    b.append(f'<text x="616" y="166" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">(B, T, 128)</text>')
    b.append(f'<text x="616" y="188" text-anchor="middle" font-size="9.5" fill="{MUTED}">Fuses 4 subspaces</text>')

    # Bottom Card: Positional Encoding (Acetaldehyde CC=O vs O=CC)
    b.append(svg_card(12, 292, 696, 164, "Why Self-Attention Needs Positional Encoding (Cell 12–13)", None, CORAL))
    b.append(f'<rect x="28" y="346" width="322" height="94" rx="7" fill="{CORAL_TINT}" fill-opacity="0.38" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="189" y="369" text-anchor="middle" font-size="12" fill="{CORAL}">Without PE: Acetaldehyde Order-Blind!</text>')
    b.append(f'<text x="189" y="393" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">"CC=O" vs "O=CC": max|Δ| = 3.58e-07</text>')
    b.append(f'<text x="189" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">Pure QKᵀ treats a sequence as an unordered bag</text>')

    b.append(f'<rect x="370" y="346" width="322" height="94" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="531" y="369" text-anchor="middle" font-size="12" fill="{NAVY}">With Sinusoidal PE (Cell 13)</text>')
    b.append(f'<text x="531" y="393" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">"CC=O" vs "O=CC": max|Δ| = 1.792 ✓</text>')
    b.append(f'<text x="531" y="418" text-anchor="middle" font-size="10.5" fill="{MUTED}">PE(pos, 2i) = sin(pos / 10000^(2i/d))</text>')
    return svg_wrap("\n".join(b))


def fig_08_transformer_block() -> str:
    b = []
    # Left Card: Pre-LayerNorm Residual Block (bottom-to-top flow)
    b.append(svg_card(12, 8, 344, 448, "Pre-LayerNorm Transformer Block", "Standard in GPT, Llama & ChemLLM", NAVY))

    # Flow boxes (bottom to top)
    b.append(f'<rect x="78" y="392" width="212" height="36" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="184" y="415" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">Input x + PosEnc</text>')

    b.append(f'<line x1="184" y1="390" x2="184" y2="364" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="78" y="328" width="212" height="32" rx="6" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="184" y="348" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">LayerNorm₁ → Multi-Head Attn</text>')

    b.append(f'<line x1="184" y1="326" x2="184" y2="300" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<circle cx="184" cy="284" r="14" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="184" y="289" text-anchor="middle" font-size="14" fill="{CORAL}">+</text>')
    # Residual 1 bypass
    b.append(f'<path d="M 78 378 L 44 378 L 44 284 L 166 284" fill="none" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="44" y="274" text-anchor="middle" font-size="10" fill="{CORAL}">+x</text>')

    b.append(f'<line x1="184" y1="268" x2="184" y2="240" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="78" y="204" width="212" height="32" rx="6" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="184" y="224" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">LayerNorm₂ → FFN (d → 4d → d)</text>')

    b.append(f'<line x1="184" y1="202" x2="184" y2="176" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<circle cx="184" cy="160" r="14" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="184" y="165" text-anchor="middle" font-size="14" fill="{CORAL}">+</text>')
    # Residual 2 bypass
    b.append(f'<path d="M 184 256 L 44 256 L 44 160 L 166 160" fill="none" stroke="{CORAL}" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="44" y="150" text-anchor="middle" font-size="10" fill="{CORAL}">+x</text>')

    b.append(f'<line x1="184" y1="144" x2="184" y2="116" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="78" y="80" width="212" height="34" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="184" y="102" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">Block Output (× L layers)</text>')

    # Right Card: LayerNorm vs BatchNorm
    b.append(svg_card(372, 8, 336, 448, "Why LayerNorm Beats BatchNorm", "Variable SMILES lengths &amp; B=1 inference", CORAL))

    # BatchNorm visual
    b.append(f'<rect x="392" y="76" width="296" height="168" rx="8" fill="{CORAL_TINT}" fill-opacity="0.38" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="98" text-anchor="middle" font-size="12" fill="{CORAL}">BatchNorm1d — ✗ &lt;PAD&gt; Pollution</text>')
    for r in range(3):
        for c in range(5):
            bx = 444 + c * 38
            by = 112 + r * 24
            hl = (c == 1)
            b.append(f'<rect x="{bx}" y="{by}" width="32" height="18" rx="3" fill="{CORAL if hl else WHITE}" fill-opacity="{0.25 if hl else 1}" stroke="{CORAL if hl else BORDER}" stroke-width="1"/>')
    b.append(f'<text x="540" y="204" text-anchor="middle" font-size="10.5" fill="{INK}">x_pad_alt[1, 2:, :] = 50.0 (Cell 15)</text>')
    b.append(f'<text x="540" y="224" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Pollutes sample 0 by 2.9046!</text>')

    # LayerNorm visual
    b.append(f'<rect x="392" y="264" width="296" height="174" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="540" y="286" text-anchor="middle" font-size="12" fill="{NAVY}">LayerNorm — ✓ Zero Cross-Sample Leak</text>')
    for r in range(3):
        for c in range(5):
            bx = 444 + c * 38
            by = 300 + r * 24
            hl = (r == 1 and c == 2)
            b.append(f'<rect x="{bx}" y="{by}" width="32" height="18" rx="3" fill="{NAVY if hl else WHITE}" fill-opacity="{0.28 if hl else 1}" stroke="{NAVY if hl else BORDER}" stroke-width="{1.4 if hl else 1}"/>')
    b.append(f'<text x="540" y="392" text-anchor="middle" font-size="10.5" fill="{INK}">Normalizes inside each token (dim=-1)</text>')
    b.append(f'<text x="540" y="414" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">Sample 0 drift = 0.000000 (strict!)</text>')
    return svg_wrap("\n".join(b))


def fig_10_three_families() -> str:
    b = []
    cols = [
        ("Encoder-Only", "Bidirectional Mask", "Pre-train: MLM (Cloze)", ["BERT · RoBERTa", "MatSciBERT (150k papers)", "ChemBERTa (77M SMILES)", "Tasks: NER &amp; property"], NAVY, "full"),
        ("Encoder-Decoder", "Enc + Cross-Attn + Dec", "Pre-train: Seq2Seq Span", ["T5 · BART", "Molecular Transformer", "Top-1 &gt; 90% on USPTO", "Tasks: Rxn &amp; Retrosynth"], NAVY, "cross"),
        ("Decoder-Only", "Lower-Triangular Mask", "Pre-train: Next-Token", ["GPT · Llama-3 · Qwen", "ChemLLM · Scientific LLMs", "KV-Cache O(T²) → O(T)", "Tasks: Reasoning &amp; Gen"], CORAL, "causal"),
    ]
    for idx, (title, sub, pt, bullets, accent, mode) in enumerate(cols):
        cx = 12 + idx * 237
        b.append(svg_card(cx, 8, 222, 448, title, sub, accent))
        b.append(f'<rect x="{cx+18}" y="72" width="186" height="28" rx="5" fill="{WHITE}" stroke="{accent}" stroke-width="1.1"/>')
        b.append(f'<text x="{cx+111}" y="90" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{accent}">{pt}</text>')

        # 4x4 attention mask icon
        gx, gy, cs = cx + 65, 118, 22
        for r in range(4):
            for c in range(4):
                if mode == "full":
                    on = True
                elif mode == "causal":
                    on = (c <= r)
                else:
                    on = (r >= 2 or c <= r)
                fill = (CORAL_TINT if accent == CORAL else NAVY_TINT) if on else WHITE
                st = accent if on else BORDER
                b.append(f'<rect x="{gx + c*cs}" y="{gy + r*cs}" width="{cs-2}" height="{cs-2}" rx="3" fill="{fill}" fill-opacity="0.7" stroke="{st}" stroke-width="0.9"/>')

        b.append(f'<text x="{cx+111}" y="224" text-anchor="middle" font-size="10" fill="{MUTED}">Attention Visibility Grid</text>')
        b.append(f'<line x1="{cx+20}" y1="238" x2="{cx+202}" y2="238" stroke="{BORDER}" stroke-width="1"/>')

        for j, line in enumerate(bullets):
            tcol = accent if j in (1, 2) else INK
            b.append(f'<text x="{cx+20}" y="{274 + j*42}" font-size="11.5" fill="{tcol}">· {line}</text>')
    return svg_wrap("\n".join(b))


def fig_11_kv_cache() -> str:
    b = []
    # Top Card: KV-Cache Mechanism
    b.append(svg_card(12, 8, 696, 260, "KV-Cache: Cache Past K_{1:t-1}, V_{1:t-1} Instead of Recomputing",
                      "At step t, only the newest query q_t (length 1) attends to cached Keys &amp; Values", NAVY))

    # Left: Without cache
    b.append(f'<rect x="28" y="76" width="290" height="174" rx="8" fill="{CORAL_TINT}" fill-opacity="0.35" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="173" y="98" text-anchor="middle" font-size="12" fill="{CORAL}">Without Cache: O(T²) per step</text>')
    b.append(f'<text x="173" y="124" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">Recomputes Q₁..ₜ, K₁..ₜ every step</text>')
    b.append(f'<text x="173" y="148" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">T=128: 84.4 ms</text>')
    b.append(f'<text x="173" y="174" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">T=256: 362.8 ms</text>')
    b.append(f'<text x="173" y="212" text-anchor="middle" font-size="10.5" fill="{MUTED}">Quadratic CPU/GPU blowup with T!</text>')

    # Right: With KV-Cache
    b.append(f'<rect x="338" y="76" width="354" height="174" rx="8" fill="{NAVY_TINT}" fill-opacity="0.3" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="515" y="98" text-anchor="middle" font-size="12" fill="{NAVY}">With KV-Cache: O(T) per step</text>')
    b.append(f'<rect x="356" y="114" width="150" height="46" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="431" y="133" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">Cached K_past, V_past</text>')
    b.append(f'<text x="431" y="150" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">shape (B, h, t-1, d_k)</text>')
    b.append(f'<rect x="528" y="114" width="146" height="46" rx="6" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.1"/>')
    b.append(f'<text x="601" y="133" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">New q_t, k_t, v_t</text>')
    b.append(f'<text x="601" y="150" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">len = 1 only</text>')
    b.append(f'<line x1="508" y1="137" x2="526" y2="137" stroke="{CORAL}" stroke-width="1.2" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="515" y="184" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">T=128: 23.6 ms (3.57×) | T=256: 53.1 ms (6.84×)</text>')
    b.append(f'<text x="515" y="214" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">T=80 equivalence: max|Δ| = 2.09e-07</text>')

    # Bottom Card: 32k Context VRAM Bill (EX 08b-2)
    b.append(svg_card(12, 284, 696, 172, "The Memory Trade-Off: 32k Context KV-Cache VRAM (32 Layers, fp16, d_k=128)", None, CORAL))
    b.append(f'<text x="360" y="348" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">VRAM = 2 (K &amp; V) × 32 layers × H_kv × 128 × 32,768 × 2 bytes</text>')

    b.append(f'<text x="172" y="384" text-anchor="end" font-size="11.5" fill="{CORAL}">MHA (32 KV heads):</text>')
    b.append(f'<rect x="184" y="369" width="380" height="20" rx="4" fill="{CORAL}" opacity="0.85"/>')
    b.append(f'<text x="574" y="384" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">16.00 GB / user!</text>')

    b.append(f'<text x="172" y="420" text-anchor="end" font-size="11.5" fill="{NAVY}">GQA (8 KV, Llama-3):</text>')
    b.append(f'<rect x="184" y="405" width="95" height="20" rx="4" fill="{NAVY}" opacity="0.88"/>')
    b.append(f'<text x="289" y="420" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">4.00 GB (4× saved!)</text>')
    return svg_wrap("\n".join(b))


def fig_13_reaction_translation() -> str:
    b = []
    # Top Card: Chemoselective Suzuki Coupling via RDKit
    b.append(svg_card(12, 8, 696, 268, "Suzuki Cross-Coupling as Sequence-to-Sequence Translation",
                      "Chemoselective C–Br coupling retains Ar–Cl (RDKit-verified substrates &amp; product)", NAVY))

    # Reactant 1
    b.append(f'<rect x="24" y="72" width="155" height="114" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("Brc1ccc(Cl)s1", tx=30, ty=76, w=143, h=86, bond_len=17, stroke_color=NAVY))
    b.append(f'<text x="101" y="178" text-anchor="middle" font-size="10.5" fill="{NAVY}">Ar₁–Br (keeps Cl)</text>')

    b.append(f'<text x="188" y="128" text-anchor="middle" font-size="16" fill="{INK}">+</text>')

    # Reactant 2
    b.append(f'<rect x="198" y="72" width="165" height="114" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("CC(C)(C)c1csc(B(O)O)c1", tx=202, ty=76, w=157, h=86, bond_len=15, stroke_color=NAVY))
    b.append(f'<text x="280" y="178" text-anchor="middle" font-size="10.5" fill="{NAVY}">Ar₂–B(OH)₂</text>')

    # Cross-Attention arrow
    b.append(f'<line x1="370" y1="126" x2="438" y2="126" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="404" y="114" text-anchor="middle" font-size="10" fill="{CORAL}">Cross-Attn</text>')
    b.append(f'<text x="404" y="146" text-anchor="middle" font-size="9.5" fill="{MUTED}">C–Br + C–B</text>')

    # Product
    b.append(f'<rect x="446" y="72" width="244" height="114" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(rdkit_svg_group("CC(C)(C)c1csc(-c2ccc(Cl)s2)c1", tx=452, ty=74, w=232, h=88, bond_len=15, stroke_color=CORAL))
    b.append(f'<text x="568" y="178" text-anchor="middle" font-size="10.5" fill="{CORAL}">Biaryl product (new C–C)</text>')

    # USPTO + ReactionTransformer Reality Strip
    b.append(f'<rect x="24" y="200" width="666" height="58" rx="6" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="357" y="221" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">ReactionTransformer (669,467 params, val_loss 0.777→0.183): Cross-Attn aligns Br &amp; B(OH)₂</text>')
    b.append(f'<text x="357" y="242" text-anchor="middle" font-size="10.5" fill="{CORAL}">Greedy decode keeps Cl (True) but RDKit valid=False → Beam Search + RDKit check mandatory!</text>')

    # Bottom Card: Clean vs Real USPTO Bars
    b.append(svg_card(12, 292, 696, 164, "Quantitative Reality Check: Clean Suzuki vs. Real USPTO Patents", None, CORAL))
    bars = [
        ("SMARTS on Clean Suzuki (n=200)", 100.0, NAVY, "100.0%"),
        ("SMARTS on Real USPTO (n=50)", 2.0, CORAL, "2.0% (Spectators &amp; new rxns break rules!)"),
        ("MolTransformer (Schwaller 2019)", 90.0, NAVY_MID, "&gt;90% Top-1 (Reverse = Retrosynthesis)"),
    ]
    for i, (lbl, pct, col, val) in enumerate(bars):
        y = 346 + i * 34
        bw = (pct / 100.0) * 230
        b.append(f'<text x="246" y="{y+16}" text-anchor="end" font-size="11" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="256" y="{y+3}" width="{max(bw, 6):.1f}" height="16" rx="4" fill="{col}" opacity="0.88"/>')
        b.append(f'<text x="{264+max(bw, 6):.1f}" y="{y+16}" font-size="11" font-family="Consolas, monospace" fill="{col}">{val}</text>')
    return svg_wrap("\n".join(b))


# ── BUILD DECK ───────────────────────────────────────────────────────────────

def main() -> None:
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 08B",
            "Attention Mechanisms & Transformers",
            "From Scaled Dot-Product & Multi-Head Blocks to KV-Cache and Molecular Reaction Translation",
            "Companion Notebook: 08b_attention_and_transformers.ipynb",
            "欢迎来到第八讲第二节 08b。上一节我们用 GRU 处理分子序列，但循环网络必须逐个词元串行传递，长距离闭环依赖很容易在几十步后衰减。今天我们打开 Vaswani 2017 年提出并彻底重塑现代 AI 的 Transformer 引擎：从缩放点积注意力、多头子空间与 Pre-LayerNorm，一路讲到三大流派、KV-Cache 推理加速与端到端化学反应翻译。",
            total,
        ),
        roadmap_slide(
            "Lecture 08b Roadmap: Inside the Transformer Engine",
            [
                ("PART 01", "Scaled Attention", ["Q / K / V projection", "1 / √d_k variance fix", "Softmax entropy check", "Causal mask M (no peeking)"], NAVY),
                ("PART 02", "Multi-Head & Block", ["Split d_model into h heads", "Positional encoding (sin/cos)", "Pre-LayerNorm stability", "Residual +x & FFN MLP"], CORAL),
                ("PART 03", "3 Families & KV-Cache", ["Encoder-Only (MatSciBERT)", "Encoder-Decoder (T5)", "Decoder-Only (GPT / Llama)", "KV-Cache O(T²) → O(T)"], NAVY),
                ("PART 04", "Reaction Translation", ["SMILES-to-SMILES seq2seq", "SMARTS rules vs. USPTO", "Cross-attention bond map", "Retrosynthesis reversal"], CORAL),
            ],
            "CORE SHIFT",
            "Replace O(T) sequential hidden-state relays with O(1) parallel all-to-all token interactions—at the cost of O(T²) attention memory.",
            "看清今天 08b 的四部分递进路径：第一部分剖开单头注意力的数学内核与防偷看掩码；第二部分组装完整的多头残差积木并对比 LayerNorm；第三部分厘清 BERT、T5、GPT 三大架构流派及 KV-Cache 显存账单；第四部分把化学反应预测变成端到端序列翻译，直击传统规则模板在真实专利库上的溃败。",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01",
            "Scaled Dot-Product Attention & Causal Masking",
            "Why every token queries every other token in O(1) path length—and why √d_k saves gradients",
            "Query / Key / Value · Variance = d_k · Softmax saturation · Upper-triangular mask M",
            PARTS,
            "进入第一部分：缩放点积注意力与因果掩码。自注意力让 SMILES 里相距很远的两个闭环数字一步直连，但其中有两个精巧的数学开关决定它能否顺利收敛。",
            3, total,
        ),
        split_slide(
            "Scaled Dot-Product Attention & Why √d_k Matters",
            fig_04_scaled_attention(),
            code_panel(
                "08b · Scaling Factor Sweep (Cells 07–08)",
                '''import math, torch, torch.nn.functional as F

torch.manual_seed(42)
_ = [torch.randn(2, 6, 16) for _ in range(3)]  # C07
def entropy(logits):
    w = F.softmax(logits, dim=-1)
    return float(-(w * (w + 1e-12).log()).sum(-1).mean())

for dk in [4, 16, 64, 256]:
    q, k, _ = (torch.randn(1, 16, dk) for _ in range(3))
    raw = q @ k.transpose(-2, -1)
    u, s = entropy(raw), entropy(raw / math.sqrt(dk))
print(f"Unscaled entropy: {u:.3f}  (collapsed!)")
print(f"Scaled   entropy: {s:.3f}  (max = ln 16 = 2.773)")''',
                '''Unscaled entropy: 0.050  (collapsed!)
Scaled   entropy: 2.326  (max = ln 16 = 2.773)''',
                badge="§1.1 CELL 07–08", accent=NAVY, font_size=11.0,
            ),
            "VARIANCE CONTROL",
            "Because Var(q·k) = d_k, dividing by √d_k keeps Softmax out of the 0-gradient saturation zone—verified as entropy jumps from 0.050 to 2.326.",
            "自注意力可以类比成图书馆检索：每个词元同时派出查询向量 Q、索引标签 K 和内容向量 V。但请注意关键细节：两个独立标准正态向量的点积方差恰好等于维度 d_k！当 d_k=256 时点积标准差高达 16，直接送入 Softmax 会把概率挤成近似 One-Hot 的死区，平均熵暴跌到 0.050、梯度几乎消失；除以根号 256 后方差回到 1，熵立刻恢复为健康的 2.326（满熵 2.773）。",
            4, total,
        ),
        split_slide(
            "Causal Masking: Enforcing Autoregressive Order",
            fig_05_causal_mask(),
            code_panel(
                "08b · Causal Mask Zero-Leakage Proof",
                '''def scaled_attn(q, k, v, causal=True):
    s = (q @ k.transpose(-2, -1)) / math.sqrt(q.size(-1))
    if causal:
        T = q.size(-2)
        m = torch.triu(torch.ones(T, T), 1).bool()
        s = s.masked_fill(m, float("-inf"))
    return F.softmax(s, dim=-1) @ v

v_pert = v.clone(); v_pert[:, -1, :] += 100.0
dm = scaled_attn(q, k, v, True) - scaled_attn(q, k, v_pert, True)
df = scaled_attn(q, k, v, False) - scaled_attn(q, k, v_pert, False)
print("Masked   ||Delta||_2:", f"{dm[:, 0].norm():.6f}")
print("Unmasked ||Delta||_2:", f"{df[:, 0].norm():.3f}")''',
                '''Masked   ||Delta||_2: 0.000000  (strictly zero leak!)
Unmasked ||Delta||_2: 3.720     (future leaked to t=0!)''',
                badge="§1.2 CELL 10 / 08b-1", accent=CORAL, font_size=11.2,
            ),
            "NO PEEKING",
            "Adding −∞ above the diagonal via torch.triu(..., diagonal=1) guarantees exact zero leakage from future tokens—tested to 0.000000 L2 drift vs. 3.720.",
            "训练自回归生成模型时，全序列是一次性并行输入矩阵的，怎样防止第 0 个位置“偷看”后面第 5 个位置的答案？答案是在 Softmax 之前，用上三角矩阵把未来位置全部填成负无穷，exp 负无穷严格等于零！右边这条反例实验把最后一个词元的 V 强行加 100：加了因果掩码后第 0 步输出变化为 0.000000，不加掩码则瞬间被污染到 3.720。",
            5, total,
        ),
        section_divider_slide(
            2, "PART 02",
            "Multi-Head Subspaces & Transformer Block",
            "Splitting d_model across specialized attention heads, positional encoding & Pre-LayerNorm",
            "MultiHeadAttention · Positional Encoding · LayerNorm vs. BatchNorm · Residual + FFN",
            PARTS,
            "第二部分我们把单头注意力升级为多头并行，并拼装出一整块现代大模型通用的 Pre-LayerNorm Transformer Block。",
            6, total,
        ),
        split_slide(
            "Multi-Head Attention & Sinusoidal Positional Encoding",
            fig_07_multihead(),
            code_panel(
                "08b · Multi-Head Split & Acetaldehyde PE",
                '''class CausalMultiHeadAttention(nn.Module):
    def __init__(self, d_model=128, n_heads=4):
        super().__init__()
        self.h, self.dk = n_heads, d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.proj = nn.Linear(d_model, d_model)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).chunk(3, dim=-1)
        def sp(t):
            return t.view(B, T, self.h, self.dk).transpose(1, 2)
        out = scaled_attn(sp(q), sp(k), sp(v))
        m = out.transpose(1, 2).contiguous().view(B, T, C)
        return self.proj(m)''',
                '''Input x: (1, 12, 128) -> Q,K,V: (1, 4, 12, 32)
Scores : (1, 4, 12, 12) -> Merged: (1, 12, 128)
Acetaldehyde "CC=O" vs "O=CC": 3.58e-07 -> 1.792 w/ PE''',
                badge="§2.1–2.2 CELL 12–16", accent=NAVY, font_size=11.2,
            ),
            "PARALLEL SPECIALISTS & ORDER",
            "Splitting d_model into h independent (B, h, T, d_k) subspaces captures diverse chemical rules, while Sinusoidal PE breaks order-blindness on 'CC=O' vs 'O=CC'.",
            "单个注意力头每次只能按一套相似度标准算权重。多头注意力的妙处在于“总维数不变、拆分并行”：把 (1, 12, 128) 切成 4 个 32 维的独立头，最后拼回 (1, 12, 128)。同时别忘了：纯自注意力对词序完全置换不变，不加位置编码时，乙醛 'CC=O' 与逆序 'O=CC' 的注意力输出差异只有 3.58e-07；叠加正弦余弦位置编码后，差异立刻拉开到 1.792！",
            7, total,
        ),
        split_slide(
            "Pre-LayerNorm Block: LayerNorm vs. BatchNorm <PAD> Leak",
            fig_08_transformer_block(),
            code_panel(
                "08b · Pre-LN Block & PAD Pollution Test",
                '''class PreLNBlock(nn.Module):
    def __init__(self, d=64, h=4):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.attn = CausalMultiHeadAttention(d, h)
        self.ffn = nn.Sequential(
            nn.Linear(d, 4*d), nn.GELU(), nn.Linear(4*d, d)
        )
    def forward(self, x):
        x = x + self.attn(self.ln1(x))
        return x + self.ffn(self.ln2(x))

# Cell 15: perturb sample 1's <PAD> positions to 50.0
x_alt = x_pad.clone(); x_alt[1, 2:, :] = 50.0
bn_d = (bn(x_pad.mT)[0,:,0] - bn(x_alt.mT)[0,:,0]).abs().max()
ln_d = (ln(x_pad)[0, 0] - ln(x_alt)[0, 0]).abs().max()''',
                '''BatchNorm1d sample-0 drift : 2.9046 (cross-sample <PAD> leak!)
LayerNorm   sample-0 drift : 0.000000 (strictly isolated!)''',
                badge="§2.2 CELL 15–16", accent=CORAL, font_size=11.0,
            ),
            "SEQUENCE NORMALIZATION",
            "LayerNorm normalizes inside each token's d_model vector (0.000000 leak), preventing BatchNorm1d's cross-sample <PAD> pollution (2.9046 drift).",
            "为什么图像 CNN 爱用 BatchNorm，而序列 Transformer 全员改用 LayerNorm？Cell 15 做了一个绝佳反例实验：把第 1 条样本末尾的 PAD 填充位改成 50.0，结果跨样本求统计量的 BatchNorm1d 竟把第 0 条样本的有效词元污染出了 2.9046 的误差！而只在每个词元自身特征维内部归一化的 LayerNorm，误差严格等于 0.000000，配合 Pre-LN 残差通路稳如磐石。",
            8, total,
        ),
        section_divider_slide(
            3, "PART 03",
            "Three Transformer Families & KV-Cache",
            "Encoder-Only vs. Encoder-Decoder vs. Decoder-Only—and the O(T²) → O(T) inference trick",
            "MatSciBERT (MLM) · Molecular Transformer (Seq2Seq) · GPT (Causal) · KV-Cache VRAM",
            PARTS,
            "第三部分，我们按编码器、解码器与注意力掩码的不同组合，梳理现代科学 AI 的三大主流架构，并揭秘大模型推理加速的核心工程技巧 KV-Cache。",
            9, total,
        ),
        split_slide(
            "Three Transformer Families in Materials & Chemistry",
            fig_10_three_families(),
            code_panel(
                "08b · Picking the Right Architecture",
                '''MODEL_GUIDE = {
    "Paper NER / Property": (
        "Encoder-Only", "MatSciBERT (150k papers) / ChemBERTa",
        "Bidirectional MLM; no causal mask"
    ),
    "Reaction Translation": (
        "Encoder-Decoder", "Molecular Transformer (USPTO >90%)",
        "Bidirectional enc + causal dec cross-attn"
    ),
    "Reasoning / Molecule Gen": (
        "Decoder-Only", "GPT / Llama-3 / ChemLLM",
        "Autoregressive causal mask + KV-Cache"
    ),
}
for task, (arch, model, rule) in MODEL_GUIDE.items():
    print(f"{task:24s} -> {arch:15s} | {model}")''',
                '''Paper NER / Property     -> Encoder-Only    | MatSciBERT (150k papers) / ChemBERTa
Reaction Translation     -> Encoder-Decoder | Molecular Transformer (USPTO >90%)
Reasoning / Molecule Gen -> Decoder-Only    | GPT / Llama-3 / ChemLLM''',
                badge="§3.1 ARCH / CELL 17", accent=NAVY, font_size=11.3,
            ),
            "CHOOSE BY TASK",
            "Use Encoder-Only (MatSciBERT) for bidirectional understanding, Encoder-Decoder for reaction mapping, and Decoder-Only for generation & reasoning.",
            "同样的注意力积木按可见性分成了三大流派：第一类 Encoder-Only 如基于 15 万篇材料全文训练的 MatSciBERT 和 ChemBERTa，不加因果掩码、左右通看，最擅长阅读理解和性质回归；第二类 Encoder-Decoder 如 Molecular Transformer，编码器看全反应物、解码器靠交叉注意力写出产物；第三类 Decoder-Only 则是 GPT、Llama 等通用推理生成主力。",
            10, total,
        ),
        split_slide(
            "KV-Cache: O(T²) → O(T) Speedup & VRAM Trade-off",
            fig_11_kv_cache(),
            code_panel(
                "08b · KV-Cache Step & Scaling (Cells 18–19)",
                '''# Inside CausalMultiHeadAttention(x_t, kv_cache)
if kv_cache is not None:
    k_prev, v_prev = kv_cache
    k = torch.cat([k_prev, k], dim=2)  # append k_t
    v = torch.cat([v_prev, v], dim=2)  # append v_t
new_cache = (k, v)

# Only newest q_t (len=1) attends to full (k, v)
scores = (q @ k.transpose(-2, -1)) / math.sqrt(dk)
out_step = F.softmax(scores, dim=-1) @ v''',
                '''Cell 18 (T=80): max|Delta| = 2.09e-07 (< 1e-5, exact!)
Cell 19 T=128 : 84.4 ms -> 23.6 ms (3.57x speedup)
Cell 19 T=256 : 362.8 ms -> 53.1 ms (6.84x speedup)''',
                badge="§3.1 CELL 18–19", accent=CORAL, font_size=11.5,
            ),
            "SPACE FOR TIME",
            "KV-Cache cuts per-step decoding from O(T²) to O(T) (3.57× at T=128, 6.84× at T=256, T=80 max|Δ|=2.09e-07)—while 32k context explains GQA's 4× VRAM savings.",
            "自回归生成第 t 个词元时，前面历史词元的 K 和 V 向量根本没变！KV-Cache 把历史 K、V 缓存下来，每步只算新词元的 q_t、k_t、v_t 再拼接，Cell 18 在 T=80 实测数值最大误差仅 2.09e-07，Cell 19 基准测试在 T=128 提速 3.57 倍（84.4 降至 23.6 毫秒）、T=256 提速高达 6.84 倍（362.8 降至 53.1 毫秒）！而练习 08b-2 则揭示了代价：32 层 32k 上下文单用户标准多头缓存要 16 GB 显存，这正是 Llama-3 改用 GQA 压到 4 GB 的原因。",
            11, total,
        ),
        section_divider_slide(
            4, "PART 04",
            "Chemical Reaction Prediction as Translation",
            "Molecular Transformer, cross-attention reaction centers, and SMARTS vs. USPTO",
            "SMARTS (2.0% USPTO) · ReactionTransformer (669,467 params) · Cross-Attention & RDKit Check",
            PARTS,
            "第四部分，我们把有机化学合成预测直接建模成一种序列翻译任务，看看为什么基于交叉注意力的 ReactionTransformer 能在真实专利反应中全面超越传统手写规则。",
            12, total,
        ),
        split_slide(
            "SMARTS Rules (2.0% USPTO) vs. ReactionTransformer",
            fig_13_reaction_translation(),
            code_panel(
                "08b · SMARTS vs. ReactionTransformer",
                '''# Cell 22: Fixed SMARTS collapses on USPTO (n=50)
pat = "[c:1][Br].[c:2]B(O)O>>[c:1]-[c:2]"
rxn = AllChem.ReactionFromSmarts(pat)

# Cell 25-26: Pretrained suzuki_transformer.pt
rt = ReactionTransformer(len(v_rxn))  # 669,467 params
rt.load_state_dict(ckpt_rxn["model_state_dict"])
pred, src, ptoks, cross_w = greedy_predict_reaction(
    "Brc1ccc(Cl)s1.CC(C)(C)c1csc(B(O)O)c1"
)
# Cross-attention weights focus on -Br & -B(OH)2''',
                '''Clean Suzuki (n=200): 100.0% | Real USPTO (n=50): 2.0%
ReactionTransformer (15 epochs): val_loss 0.777 -> 0.183
Greedy decode: CC(C)(C)c1cc(-c2ccc(Cl)s2)s1
Cl kept: True | RDKit valid: False (needs Beam+RDKit!)''',
                badge="§4.1–4.2 CELL 21–27", accent=CORAL, font_size=11.0,
            ),
            "TEMPLATE-FREE AI + VALIDATION",
            "Fixed SMARTS collapse to 2.0% on USPTO; ReactionTransformer (669k params, val_loss 0.777→0.183) learns Cross-Attention selectivity—always pair with Beam Search + RDKit check.",
            "在干净的 Suzuki 测试集上，手写 SMARTS 模板能拿 100%，但扔进真实 USPTO 专利库命中率瞬间跌到 2.0%！Cells 24 到 27 带大家加载了预训练的 ReactionTransformer（data/suzuki_transformer.pt，669,467 参数、2 层编码器+2 层解码器，15 轮验证损失从 0.777 降到 0.183）。在双卤竞争底物上，解码器通过交叉注意力精准学会断掉溴而保留氯（Cl kept = True），但也同时演示了 15 轮小模型贪心解码会出现 RDKit valid = False 的环闭合瑕疵——这正是工业级 Molecular Transformer 必须搭配 Beam Search 与 RDKit 化合价校验的原因！",
            13, total,
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 08b",
            [
                ("01 · ATTENTION", "Scaled & Causal", ["Path length O(1) vs RNN O(T)", "1/√d_k stops collapse (0.05→2.33)", "triu(-inf) gives 0.000000 leak"], NAVY),
                ("02 · ARCHITECTURE", "Multi-Head & Block", ["Split d_model into h subspaces", "PE splits CC=O vs O=CC (1.792)", "LayerNorm avoids 2.9046 PAD leak"], CORAL),
                ("03 · FAMILIES", "Models & KV-Cache", ["MatSciBERT · MolTrans · GPT", "KV-Cache: 3.57×@128, 6.84×@256", "GQA saves 4× cache VRAM (4 GB)"], NAVY),
                ("04 · REACTIONS", "ReactionTransformer", ["SMARTS fails on USPTO (2.0%)", "669k params, val 0.777 → 0.183", "Cross-Attn + Beam/RDKit guard"], CORAL),
            ],
            "NEXT LECTURE · 08C",
            "08c_scientific_llms_rag_and_agents.ipynb — Scientific LLM Training, Zero-Hallucination Extraction, Hybrid RAG & ReAct Agents",
            "PRACTICE",
            "Complete Exercises 08b-1 (mask leak), 08b-2 (32k KV-Cache VRAM) & 08b-3 (dihalide selectivity + USPTO top-8 spectators), plus 08d Exercises 5–8.",
            "总结 08b 全节：我们从缩放点积（0.050 到 2.326）和因果掩码（零泄露）出发，看清了乙醛位置编码与 LayerNorm 防跨样本 PAD 污染（0.000000 vs 2.9046）的原理，掌握了三大流派与最高 6.84 倍的 KV-Cache 加速，并实测了 66.9 万参数的 ReactionTransformer 交叉注意力与 RDKit 校验边界。请依次完成练习 08b-1、08b-2 与 08b-3（双卤选择性与 USPTO Top-8 高频试剂解析）及 08d 习题后，进入 08c 收官课！",
            14, total,
        ),
    ]

    html_text = render_deck_html(
        "08b · Attention Mechanisms & Transformers — AI for Materials Science",
        "Slide Overview · 08b Attention & Transformers",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
