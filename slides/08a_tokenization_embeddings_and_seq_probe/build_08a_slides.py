#!/usr/bin/env python3
"""Build 08a · Chemical Tokenization, Embeddings & Sequence Probes Slide Deck."""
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
    (1, "01 · Tokenization & BPE"),
    (2, "02 · Embeddings & Mat2Vec"),
    (3, "03 · SMILES LM & NLL Probe"),
    (4, "04 · Fine-Tuning & Forgetting"),
]


# ── BESPOKE VECTOR FIGURES FOR 08A ───────────────────────────────────────────

def fig_04_char_vs_regex() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 224, 'Tokenizing "Clc1ccc([SiH2]Br)cc1": Character Trap vs. CHEM_REGEX',
                      "Naive character splitting tears multi-letter elements apart; regex preserves chemical atoms", NAVY))

    # Row 1: Naive char split (20 tokens, highlight Cl and [SiH2]Br traps)
    b.append(f'<text x="26" y="88" font-size="11.5" fill="{CORAL}">Naive list(smi) → 20 chars (✗ chemical split!)</text>')
    naive_toks = ["C", "l", "c", "1", "c", "c", "c", "(", "[", "S", "i", "H", "2", "]", "B", "r", ")", "c", "c", "1"]
    bad_idx = {0, 1, 8, 9, 10, 11, 12, 13, 14, 15}
    x0 = 26
    for i, tok in enumerate(naive_toks):
        x = x0 + i * 33.4
        is_bad = i in bad_idx
        col = CORAL if is_bad else BORDER
        fill = CORAL_TINT if is_bad else WHITE
        tcol = CORAL if is_bad else INK
        b.append(f'<rect x="{x:.1f}" y="98" width="29" height="28" rx="4" fill="{fill}" fill-opacity="0.65" stroke="{col}" stroke-width="1.1"/>')
        b.append(f'<text x="{x+14.5:.1f}" y="116" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{tcol}">{tok}</text>')
    b.append(f'<text x="58" y="142" text-anchor="middle" font-size="10" fill="{CORAL}">Cl → C + l</text>')
    b.append(f'<text x="380" y="142" text-anchor="middle" font-size="10" fill="{CORAL}">[SiH2] shattered into 6 chars</text>')
    b.append(f'<text x="536" y="142" text-anchor="middle" font-size="10" fill="{CORAL}">Br → Boron + r</text>')

    # Row 2: CHEM_REGEX (13 tokens)
    b.append(f'<text x="26" y="172" font-size="11.5" fill="{NAVY}">CHEM_REGEX → 13 valid chemical tokens (✓ lossless round-trip)</text>')
    reg_toks = ["Cl", "c", "1", "c", "c", "c", "(", "[SiH2]", "Br", ")", "c", "c", "1"]
    rx = 26
    for tok in reg_toks:
        w = 60 if len(tok) > 3 else (38 if len(tok) == 2 else 32)
        hi = len(tok) >= 2
        col = NAVY if hi else BORDER
        fill = NAVY_TINT if hi else WHITE
        tcol = NAVY if hi else INK
        b.append(f'<rect x="{rx}" y="182" width="{w}" height="32" rx="5" fill="{fill}" fill-opacity="0.55" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{rx + w/2:.1f}" y="202" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{tcol}">{tok}</text>')
        rx += w + 8

    # Bottom Left: RDKit molecule
    b.append(svg_card(12, 248, 286, 208, "Target Molecule (RDKit)", "Clc1ccc([SiH2]Br)cc1", NAVY))
    b.append(rdkit_svg_group("Clc1ccc([SiH2]Br)cc1", tx=28, ty=308, w=254, h=136, bond_len=21, stroke_color=NAVY))

    # Bottom Right: Regex Priority Order
    b.append(svg_card(314, 248, 394, 208, "Regex Alternation Priority (Left → Right)", None, CORAL))
    rules = [
        (r"1. \[[^\]]+\]", "Bracket atoms: [SiH2], [nH], [O-]", NAVY),
        (r"2. Br|Cl|Si|Se", "Two-letter elements before C/B/S", CORAL),
        (r"3. %\d{2}", "Two-digit ring closures: %10, %12", NAVY),
        (r"4. .", "Single atoms, bonds, digits, ( )", MUTED),
    ]
    for i, (pat, desc, col) in enumerate(rules):
        ry = 302 + i * 36
        b.append(f'<rect x="326" y="{ry}" width="110" height="26" rx="5" fill="{WHITE}" stroke="{col}" stroke-width="1.1"/>')
        b.append(f'<text x="381" y="{ry+17}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{col}">{pat}</text>')
        b.append(f'<line x1="438" y1="{ry+13}" x2="454" y2="{ry+13}" stroke="{NAVY}" stroke-width="1.2" marker-end="url(#aNavy)"/>')
        b.append(f'<text x="460" y="{ry+17}" font-size="10.2" fill="{INK}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_05_bpe_cep() -> str:
    b = []
    # Top Card: BPE Loop + Compression Bar + CEP Sample Molecule
    b.append(svg_card(12, 8, 696, 232, "Byte Pair Encoding (BPE) on 800 Real CEP Organic Photovoltaics",
                      "25 greedy merge steps cut average sequence length nearly in half", NAVY))

    steps = [
        ("1. Init", "Regex tokens\nmean = 47.0", NAVY),
        ("2. Count", "Adjacent pairs\n(seq[i], seq[i+1])", NAVY),
        ("3. Merge", "Top freq pair\nrepeat × 25", CORAL),
        ("4. Output", "Subword tokens\nmean = 24.4", NAVY),
    ]
    for i, (hd, sub, col) in enumerate(steps):
        sx = 28 + i * 116
        b.append(f'<rect x="{sx}" y="78" width="96" height="62" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{sx+48}" y="97" text-anchor="middle" font-size="11.5" fill="{col}">{hd}</text>')
        for j, ln in enumerate(sub.split("\n")):
            b.append(f'<text x="{sx+48}" y="{115 + j*15}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{INK}">{ln}</text>')
        if i < 3:
            b.append(f'<line x1="{sx+98}" y1="109" x2="{sx+113}" y2="109" stroke="{NAVY}" stroke-width="1.3" marker-end="url(#aNavy)"/>')

    # Compression bar under steps
    b.append(f'<text x="28" y="168" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">Before BPE:</text>')
    b.append(f'<rect x="120" y="155" width="320" height="18" rx="4" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="448" y="168" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">47.0 tok</text>')

    b.append(f'<text x="28" y="198" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">After 25 BPE:</text>')
    b.append(f'<rect x="120" y="185" width="166" height="18" rx="4" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="294" y="198" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">24.4 tok (−48.1%)</text>')
    b.append(f'<text x="28" y="224" font-size="11" fill="{MUTED}">Quadratic Transformer attention cost O(T²): (47/24.4)² ≈ 3.7× memory reduction!</text>')

    # Sample CEP molecule on top right
    b.append(f'<rect x="502" y="72" width="190" height="154" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="597" y="90" text-anchor="middle" font-size="11" fill="{NAVY}">CEP Donor-Acceptor Sample</text>')
    b.append(rdkit_svg_group("c1cc2c3cocc3c3c4[SiH2]C(=Cc4ncc3c2[se]1)c1scc2C=CCc12",
                             tx=508, ty=95, w=178, h=124, bond_len=14, stroke_color=NAVY))

    # Bottom Card: Top 8 Learned Subwords
    b.append(svg_card(12, 256, 696, 200, "Top 8 Automatically Discovered Chemical Subwords (cep.csv[:800])",
                      "Pure frequency counting rediscovers conjugated aromatic rings without chemistry rules", CORAL))
    merges = [
        ("cc", "Aromatic C–C bond"),
        ("c1", "Ring 1 junction"),
        ("c2", "Ring 2 junction"),
        ("c3", "Ring 3 junction"),
        ("c(", "Substituted aryl branch"),
        ("c4", "Ring 4 junction"),
        ("c12", "Fused bicyclic core"),
        ("c1cc", "Benzene / thiophene arc"),
    ]
    for idx, (tok, meaning) in enumerate(merges):
        row = idx // 4
        col_i = idx % 4
        mx = 28 + col_i * 169
        my = 322 + row * 62
        border_c = CORAL if idx >= 6 else NAVY
        b.append(f'<rect x="{mx}" y="{my}" width="156" height="50" rx="7" fill="{WHITE}" stroke="{border_c}" stroke-width="1.1"/>')
        b.append(f'<text x="{mx+78}" y="{my+21}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{border_c}">{tok}</text>')
        b.append(f'<text x="{mx+78}" y="{my+39}" text-anchor="middle" font-size="10" fill="{MUTED}">{meaning}</text>')
    return svg_wrap("\n".join(b))


def fig_07_onehot_vs_dense() -> str:
    b = []
    # Left Card: One-Hot Orthogonal Blind Spot
    b.append(svg_card(12, 8, 336, 448, "One-Hot Encoding (Orthogonal)", "Zero chemical similarity between elements", CORAL))
    rows_oh = [
        ("Li", "[1, 0, 0, 0, ...]", CORAL),
        ("Na", "[0, 1, 0, 0, ...]", CORAL),
        ("Pb", "[0, 0, 1, 0, ...]", NAVY),
        ("Sn", "[0, 0, 0, 1, ...]", NAVY),
    ]
    for i, (sym, vec, col) in enumerate(rows_oh):
        y = 80 + i * 48
        b.append(f'<rect x="30" y="{y}" width="52" height="32" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="56" y="{y+20}" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{col}">{sym}</text>')
        b.append(f'<line x1="84" y1="{y+16}" x2="112" y2="{y+16}" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
        b.append(f'<rect x="118" y="{y}" width="208" height="32" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="222" y="{y+20}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">{vec}</text>')

    b.append(f'<rect x="30" y="290" width="298" height="142" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="179" y="320" text-anchor="middle" font-size="13" fill="{CORAL}">Orthogonal Blind Spot</text>')
    b.append(f'<text x="179" y="352" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">cos(Li, Na) = 0.000</text>')
    b.append(f'<text x="179" y="376" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">cos(Li, Pb) = 0.000</text>')
    b.append(f'<text x="179" y="410" text-anchor="middle" font-size="11.5" fill="{MUTED}">Every element is equidistant (90°)!</text>')

    # Right Card: Dense Learned Embeddings & Mat2Vec
    b.append(svg_card(364, 8, 344, 448, "Dense Embedding Table E ∈ ℝ^{|V|×d}", "Learned from context co-occurrence (Mat2Vec)", NAVY))
    b.append(f'<rect x="384" y="74" width="304" height="72" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="536" y="98" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">nn.Embedding(vocab, d)  lookup:</text>')
    b.append(f'<text x="536" y="120" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">id("Li") → row E[id] ∈ ℝ^d</text>')
    b.append(f'<text x="536" y="138" text-anchor="middle" font-size="10.5" fill="{MUTED}">O(1) array indexing, not matrix multiply</text>')

    # Mini 2D periodic cluster plot
    b.append(f'<rect x="384" y="162" width="304" height="174" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="536" y="182" text-anchor="middle" font-size="11.5" fill="{NAVY}">Emergent Periodic Clusters in Embedding Space</text>')
    # Alkali cluster
    b.append(f'<ellipse cx="458" cy="235" rx="48" ry="30" fill="{NAVY_TINT}" fill-opacity="0.4" stroke="{NAVY}" stroke-width="1" stroke-dasharray="4 3"/>')
    for cx, cy, lbl in [(434, 232, "Li"), (466, 224, "Na"), (480, 246, "K")]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{NAVY}"/>')
        b.append(f'<text x="{cx+8}" y="{cy+4}" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">{lbl}</text>')
    b.append(f'<text x="458" y="278" text-anchor="middle" font-size="10" fill="{NAVY}">Alkali (cos 0.451)</text>')
    # Group IV / Pb-Sn cluster
    b.append(f'<ellipse cx="604" cy="285" rx="54" ry="28" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1" stroke-dasharray="4 3"/>')
    for cx, cy, lbl in [(582, 286, "Pb"), (618, 282, "Sn")]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{CORAL}"/>')
        b.append(f'<text x="{cx+8}" y="{cy+4}" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">{lbl}</text>')
    b.append(f'<text x="604" y="325" text-anchor="middle" font-size="10" fill="{CORAL}">Group 14 (Pb/Sn)</text>')

    # Literature Spotlight
    b.append(f'<rect x="384" y="348" width="304" height="90" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="536" y="370" text-anchor="middle" font-size="12" fill="{NAVY}">Mat2Vec (Tshitoyan et al., Nature 2019)</text>')
    b.append(f'<text x="536" y="392" text-anchor="middle" font-size="11" fill="{INK}">3.3M abstracts → periodic table emerges</text>')
    b.append(f'<text x="536" y="410" text-anchor="middle" font-size="11" fill="{INK}">Predicted functional thermoelectrics</text>')
    b.append(f'<text x="536" y="427" text-anchor="middle" font-size="10.5" fill="{CORAL}">years before experimental discovery</text>')
    return svg_wrap("\n".join(b))


def fig_08_mat2vec_analogy() -> str:
    b = []
    # Top Card: 2D Analogy Parallelogram
    b.append(svg_card(12, 8, 696, 274, "Materials Analogy Algebra: v(CsPbI₃) − v(Pb) + v(Sn) ≈ v(CsSnI₃)",
                      "Substitution vectors behave as linear translations in semantic embedding space", NAVY))

    # Axes
    b.append(f'<line x1="76" y1="252" x2="660" y2="252" stroke="{BORDER}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
    b.append(f'<line x1="76" y1="252" x2="76" y2="78" stroke="{BORDER}" stroke-width="1.2" marker-end="url(#aSlate)"/>')
    b.append(f'<text x="646" y="268" text-anchor="end" font-size="10.5" fill="{MUTED}">Sn / Group-14 substitution axis</text>')
    b.append(f'<text x="86" y="90" font-size="10.5" fill="{MUTED}">Perovskite crystal axis</text>')

    # Parallelogram nodes: Pb=(160, 215), Sn=(420, 215), CsPbI3=(210, 112), CsSnI3=(470, 112)
    b.append(f'<line x1="160" y1="215" x2="412" y2="215" stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="5 3" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="290" y="233" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Δ = +v(Sn) − v(Pb)</text>')

    b.append(f'<line x1="210" y1="112" x2="462" y2="112" stroke="{CORAL}" stroke-width="2" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="340" y="102" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">apply same shift Δ</text>')

    b.append(f'<line x1="160" y1="215" x2="207" y2="120" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="420" y1="215" x2="467" y2="120" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    pts = [
        (160, 215, "Pb", -24, 5, NAVY),
        (420, 215, "Sn", 12, 5, NAVY),
        (210, 112, "CsPbI₃", -58, -4, NAVY),
        (470, 112, "CsSnI₃ (cos = 1.000)", 12, -4, CORAL),
    ]
    for px, py, lbl, dx, dy, col in pts:
        b.append(f'<circle cx="{px}" cy="{py}" r="6" fill="{col}"/>')
        b.append(f'<text x="{px+dx}" y="{py+dy}" font-size="12" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')

    # Bottom Card: Ranked Cosine Scores
    b.append(svg_card(12, 298, 696, 158, "Cosine Analogy Queries (cos = u·v / (||u|| ||v||), Scale-Invariant)", None, CORAL))
    # Left query
    b.append(f'<rect x="28" y="352" width="322" height="88" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="42" y="373" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">v(CsPbI3) - v(Pb) + v(Sn):</text>')
    b.append(f'<text x="42" y="395" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">1. CsSnI3   cos = 1.000  ✓</text>')
    b.append(f'<text x="42" y="414" font-size="11" font-family="Consolas, monospace" fill="{INK}">2. SiO2     cos = 0.791</text>')
    b.append(f'<text x="42" y="431" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">3. Li       cos = 0.141</text>')

    # Right query
    b.append(f'<rect x="370" y="352" width="322" height="88" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="384" y="373" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">v(LiCoO2) - v(Li) + v(Na):</text>')
    b.append(f'<text x="384" y="395" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">1. NaCoO2   cos = 1.000  ✓</text>')
    b.append(f'<text x="384" y="414" font-size="11" font-family="Consolas, monospace" fill="{INK}">2. Sn       cos = 0.128</text>')
    b.append(f'<text x="384" y="431" font-size="11" font-family="Consolas, monospace" fill="{MUTED}">3. Pb       cos = 0.128</text>')
    return svg_wrap("\n".join(b))


def fig_10_teacher_forcing() -> str:
    b = []
    # Top Card: Autoregressive Unrolling + Teacher Forcing Shift
    b.append(svg_card(12, 8, 696, 266, "Autoregressive Chain Rule & Shifted Teacher Forcing",
                      "P(x₁…x_L) = ∏ P(x_t | x_&lt;t) — feed ground-truth prefixes in parallel", NAVY))

    inp = ["&lt;BOS&gt;", "c", "1", "c", "c", "s", "c", "1"]
    tgt = ["c", "1", "c", "c", "s", "c", "1", "&lt;EOS&gt;"]

    b.append(f'<text x="26" y="96" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Target y[:, 1:]</text>')
    b.append(f'<text x="26" y="166" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">GRU Hidden h_t</text>')
    b.append(f'<text x="26" y="236" font-size="11" font-family="Consolas, monospace" fill="{INK}">Input x[:, :-1]</text>')

    for i in range(8):
        cx = 148 + i * 54
        # Target box (top)
        b.append(f'<rect x="{cx-21}" y="76" width="42" height="28" rx="5" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.1"/>')
        b.append(f'<text x="{cx}" y="94" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{tgt[i]}</text>')
        # Hidden box (middle)
        b.append(f'<rect x="{cx-18}" y="146" width="36" height="28" rx="6" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx}" y="164" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">h{i}</text>')
        # Input box (bottom)
        b.append(f'<rect x="{cx-21}" y="216" width="42" height="28" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
        b.append(f'<text x="{cx}" y="234" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{inp[i]}</text>')
        # Arrows: input -> h -> target
        b.append(f'<line x1="{cx}" y1="214" x2="{cx}" y2="178" stroke="{NAVY}" stroke-width="1.2" marker-end="url(#aNavy)"/>')
        b.append(f'<line x1="{cx}" y1="144" x2="{cx}" y2="108" stroke="{CORAL}" stroke-width="1.2" marker-end="url(#aCoral)"/>')
        if i < 7:
            b.append(f'<line x1="{cx+19}" y1="160" x2="{cx+33}" y2="160" stroke="{NAVY}" stroke-width="1.2" marker-end="url(#aNavy)"/>')

    # RDKit Thiophene on right
    b.append(f'<rect x="570" y="76" width="122" height="168" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(f'<text x="631" y="94" text-anchor="middle" font-size="11" fill="{NAVY}">Thiophene</text>')
    b.append(f'<text x="631" y="109" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">c1ccsc1</text>')
    b.append(rdkit_svg_group("c1ccsc1", tx=578, ty=114, w=106, h=118, bond_len=19, stroke_color=NAVY))

    # Bottom Card: SMILES Enumeration (Cell 17) + Padding Masking
    b.append(svg_card(12, 290, 696, 166, "SMILES Enumeration (Cell 17) &amp; Masked Loss (ignore_index = 0)", None, CORAL))
    specs = [
        ("5x Random SMILES", "MolToRandomSmilesVect:\n5 distinct strings → 1 canon", NAVY),
        ("&lt;PAD&gt; = 0 Mask", "ignore_index=0 skips\nvariable-len pad tokens", CORAL),
        ("&lt;BOS&gt;=1 / &lt;EOS&gt;=2", "|V|=54, train (480,64)\nloss0=4.089 vs ln54=3.989", NAVY),
    ]
    for i, (tag, desc, col) in enumerate(specs):
        sx = 28 + i * 226
        b.append(f'<rect x="{sx}" y="350" width="212" height="88" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{sx+106}" y="376" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{col}">{tag}</text>')
        for j, ln in enumerate(desc.split("\n")):
            b.append(f'<text x="{sx+106}" y="{399 + j*18}" text-anchor="middle" font-size="10.5" fill="{INK}">{ln}</text>')
    return svg_wrap("\n".join(b))


def fig_11_nll_ood() -> str:
    b = []
    # Top Card: Quantitative NLL/tok Bars (exact Cell 23 dry-run values)
    b.append(svg_card(12, 8, 696, 250, "Pretrained CEP LM as Zero-Label OOD Probe (Cell 23)",
                      "NLL/tok = −(1/L) Σ log P_θ(x_t | x_&lt;t)   |   Perplexity PPL = exp(NLL/tok)", CORAL))
    bars = [
        ("CEP Test (In-Domain)", 1.519, 4.57, NAVY, "Masked PAD | familiar donor-acceptor syntax"),
        ("OSC (Zero-Shot)", 1.829, 6.23, NAVY_MID, "Masked PAD | near-domain acenes / BTBT"),
        ("Solubility OOD (Masked)", 3.963, 52.62, CORAL, "Masked PAD | unfamiliar ionic salts (PPL=52.6)"),
    ]
    for i, (lbl, nll, ppl, col, note) in enumerate(bars):
        y = 84 + i * 54
        bw = (nll / 4.2) * 300
        b.append(f'<text x="200" y="{y+18}" text-anchor="end" font-size="11" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="210" y="{y+2}" width="{bw:.1f}" height="24" rx="4" fill="{col}" opacity="0.85"/>')
        b.append(f'<text x="{220+bw:.1f}" y="{y+19}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{nll:.3f} (PPL={ppl:.1f})</text>')
        b.append(f'<text x="210" y="{y+40}" font-size="10.5" fill="{MUTED}">{note}</text>')

    # Bottom Card: Unmasked <PAD> Trap + RDKit Comparison
    b.append(svg_card(12, 274, 696, 182, "The Unmasked &lt;PAD&gt; Trap: 3.963 Distorted to 7.377!", None, NAVY))
    b.append(f'<rect x="28" y="330" width="330" height="110" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="42" y="352" font-size="12" fill="{NAVY}">Why Mask &amp; Normalize by L?</text>')
    b.append(f'<text x="42" y="373" font-size="10.8" fill="{INK}">1. Length bias: raw Π P decays over 60 toks.</text>')
    b.append(f'<text x="42" y="392" font-size="10.8" fill="{CORAL}">2. mask_pad=False counts &lt;PAD&gt; targets:</text>')
    b.append(f'<text x="42" y="412" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">   Sol OOD jumps 3.963 → 7.377 (trap!)</text>')
    b.append(f'<text x="42" y="430" font-size="10.5" fill="{MUTED}">Always mask (targets != 0) in numerator &amp; L.</text>')

    b.append(f'<rect x="374" y="330" width="150" height="110" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="449" y="348" text-anchor="middle" font-size="10.5" fill="{NAVY}">In-Domain (1.519)</text>')
    b.append(rdkit_svg_group("c1ccc(-c2cccs2)cc1", tx=384, ty=354, w=130, h=80, bond_len=16, stroke_color=NAVY))

    b.append(f'<rect x="538" y="330" width="154" height="110" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="615" y="348" text-anchor="middle" font-size="10.5" fill="{CORAL}">OOD Salt (3.963)</text>')
    b.append(rdkit_svg_group("[Br-].CCCC[N+](C)(C)C", tx=546, ty=354, w=138, h=80, bond_len=16, stroke_color=CORAL))
    return svg_wrap("\n".join(b))


def fig_13_finetune_forgetting() -> str:
    b = []
    # Top Card: Replay FT Mechanism (Cell 26) + Pretrained SmilesLSTM (Cell 28)
    b.append(svg_card(12, 8, 696, 238, "Replay Fine-Tuning (§4.1 Cell 26) &amp; Pretrained SmilesLSTM (Cell 28)",
                      "Balance target OSC adaptation vs. source CEP forgetting; anchor on 867,941-param LSTM", NAVY))

    # Left box: Cell 26 Replay FT mechanism
    b.append(f'<rect x="28" y="74" width="290" height="156" rx="8" fill="{CORAL_TINT}" fill-opacity="0.35" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="173" y="96" text-anchor="middle" font-size="12" fill="{CORAL}">§4.1 Cell 26 · Replay FT Mechanism</text>')
    b.append(f'<text x="42" y="120" font-size="10.8" font-family="Consolas, monospace" fill="{INK}">Pure FT : lr=3e-3, replay=0.0</text>')
    b.append(f'<text x="42" y="138" font-size="10.5" fill="{CORAL}">→ Rapid shift, risks CEP forgetting</text>')
    b.append(f'<text x="42" y="162" font-size="10.8" font-family="Consolas, monospace" fill="{NAVY}">Replay  : lr=8e-4, 30% CEP buffer</text>')
    b.append(f'<text x="42" y="182" font-size="10.5" fill="{INK}">Pad OSC &amp; CEP to max_len=64</text>')
    b.append(f'<text x="42" y="200" font-size="10.5" fill="{INK}">together so torch.cat matches!</text>')
    b.append(f'<text x="42" y="218" font-size="10" fill="{MUTED}">16 steps on 60 osc_df[60:120] mols</text>')

    # Center box: Cell 28 Pretrained SmilesLSTM
    b.append(f'<rect x="332" y="74" width="166" height="156" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="415" y="96" text-anchor="middle" font-size="11.5" fill="{NAVY}">Cell 28 · Pretrained</text>')
    b.append(f'<text x="415" y="118" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">smiles_lstm_pt</text>')
    b.append(f'<text x="415" y="138" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">867,941 params</text>')
    b.append(f'<text x="415" y="156" text-anchor="middle" font-size="10" fill="{MUTED}">vocab=37, 7,314 mols</text>')
    b.append(f'<line x1="346" y1="168" x2="484" y2="168" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="415" y="188" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">AqSolDB: 1.015</text>')
    b.append(f'<text x="415" y="208" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">OSC 0-shot: 0.978</text>')

    # BTBT OSC core on right
    b.append(f'<rect x="510" y="74" width="182" height="156" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="601" y="94" text-anchor="middle" font-size="11" fill="{CORAL}">BTBT OSC Core</text>')
    b.append(rdkit_svg_group("c1ccc2c(c1)sc1c3ccccc3sc21", tx=518, ty=100, w=166, h=122, bond_len=18, stroke_color=CORAL))

    # Bottom Card: Practical Guardrails & Exercise 08a-3
    b.append(svg_card(12, 262, 696, 194, "Engineering Guardrails &amp; Exercise 08a-3 Workflow", None, CORAL))
    cards = [
        ("1. Tame Forgetting", "Lower LR (8e-4 vs 3e-3)\n+ 30% CEP Replay buffer\n(with shared L=64 pad).", NAVY),
        ("2. Exercise 08a-3", "Fine-tune SmilesLSTM on\n135 OSC train (5x SMILES\naug) / 24 val (lr=6e-4).", CORAL),
        ("3. Pretrain → Focus", "Segler et al. (2018):\nPretrain broad chemistry,\nthen steer narrow targets.", NAVY),
    ]
    for i, (hd, body, col) in enumerate(cards):
        cx = 28 + i * 226
        b.append(f'<rect x="{cx}" y="318" width="212" height="122" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx+106}" y="341" text-anchor="middle" font-size="12" fill="{col}">{hd}</text>')
        for j, ln in enumerate(body.split("\n")):
            b.append(f'<text x="{cx+106}" y="{366 + j*20}" text-anchor="middle" font-size="11" fill="{INK}">{ln}</text>')
    return svg_wrap("\n".join(b))


# ── BUILD DECK ───────────────────────────────────────────────────────────────

def main() -> None:
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 08A",
            "Chemical Tokenization, Embeddings & Sequence Probes",
            "Regex & BPE Compression · Mat2Vec Analogy Algebra · Autoregressive NLL OOD Detection",
            "Companion Notebook: 08a_tokenization_embeddings_and_seq_probe.ipynb",
            "欢迎来到第八讲第一小节 08a。前七讲我们都在和固定长度的特征向量或图像打交道，从今天起，我们进入面向化学语言与科学文本的离散序列建模。这节课围绕三大核心支柱展开：化学感知分词与 BPE 压缩、Mat2Vec 材料嵌入几何，以及用自回归语言模型做无标签分布外探针和领域微调。",
            total,
        ),
        roadmap_slide(
            "Lecture 08a Roadmap: Strings to Chemical Language Models",
            [
                ("PART 01", "Tokenization & BPE", ["Character splitting trap", "CHEM_REGEX atomicity", "25-step BPE on 800 CEP", "48.1% length compression"], NAVY),
                ("PART 02", "Embedding Geometry", ["One-Hot orthogonal blind spot", "Lookup table E ∈ ℝ^{|V|×d}", "Mat2Vec (Nature 2019)", "Perovskite vector analogies"], CORAL),
                ("PART 03", "SMILES LM & NLL", ["Chain rule factorization", "GRU + Teacher Forcing", "ignore_index=0 masking", "NLL/tok zero-label OOD"], NAVY),
                ("PART 04", "Replay FT & Pretrained", ["60-sample OSC adaptation", "LR=8e-4 + 30% CEP Replay", "SmilesLSTM (867,941 params)", "5x SMILES aug (Ex 08a-3)"], CORAL),
            ],
            "GOAL",
            "Convert variable-length SMILES & formulas into dense vectors and calibrated likelihood probes without labels.",
            "来看今天 08a 的四步路线图：第一步先教模型正确切分分子字符串，绝不把氯拆成碳和 l；第二步把离散编号映射到有化学语义的稠密向量空间；第三步构建自回归 SMILES 语言模型，利用长度归一化的负对数似然做分布外预警；第四步则聚焦极小样本有机半导体微调，同时防范灾难性遗忘。",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01",
            "Chemical Tokenization & BPE",
            "Turning SMILES strings into chemically valid integer IDs",
            "Character splitting trap · CHEM_REGEX · Byte Pair Encoding (BPE) greedy merges",
            PARTS,
            "我们进入第一部分：化学分词与 BPE 子词压缩。一切序列模型的第一步都是 Tokenizer，如果在这一步犯了低级错误，后面的神经网络再强大也会学偏。",
            3, total,
        ),
        split_slide(
            "Character Trap vs. Chemistry-Aware Regex",
            fig_04_char_vs_regex(),
            code_panel(
                "08a · Chemistry-Aware Regex Tokenizer",
                '''import re

CHEM_REGEX = re.compile(
    r"(\\[[^\\]]+\\]|Br|Cl|Si|Se|%\\d{2}|.)"
)
smi = "Clc1ccc([SiH2]Br)cc1"

naive = list(smi)
tokens = CHEM_REGEX.findall(smi)
print(f"Naive ({len(naive)}):", naive[:8], "...")
print(f"Regex ({len(tokens)}):", tokens)
assert "".join(tokens) == smi''',
                '''Naive (20): ['C', 'l', 'c', '1', 'c', 'c', 'c', '('] ...
Regex (13): ['Cl', 'c', '1', 'c', 'c', 'c', '(', '[SiH2]', 'Br', ')', 'c', 'c', '1']''',
                badge="§1.1 CELL 07", accent=NAVY, font_size=12.0,
            ),
            "CHEMICAL ATOMICITY",
            "Always tokenize multi-letter elements (Cl, Br, Si) and bracket atoms ([SiH2]) as single units—never split by raw characters.",
            "看一个经典反例：对含氯、硅、溴的苯环 SMILES 如果直接调用 list() 按单字符切分，20 个字符会把 Cl 撕成碳原子 C 和无效字符 l，把 Br 撕成硼原子 B 和 r！用右侧这条化学正则表达式按从左到右优先级匹配，就能把方括号原子 [SiH2] 和双字母元素完整保住，压缩成 13 个合法词元，而且拼接后百分之百无损还原。",
            4, total,
        ),
        split_slide(
            "BPE Subword Compression on 800 CEP Molecules",
            fig_05_bpe_cep(),
            code_panel(
                "08a · 20-Line Pure-Python BPE",
                '''from collections import Counter

# Merge the most frequent adjacent pair 25 times
for _ in range(25):
    pair_counts = Counter()
    for seq in corpus:
        for i in range(len(seq) - 1):
            pair_counts[(seq[i], seq[i+1])] += 1
    best_pair, _ = pair_counts.most_common(1)[0]
    merged = "".join(best_pair)
    # Replace best_pair across corpus ...''',
                '''Mean length: 47.0 -> 24.4 tokens (48.1% compression)
Top 8 merges: ['cc', 'c1', 'c2', 'c3', 'c(', 'c4', 'c12', 'c1cc']''',
                badge="§1.2 CELL 09–10", accent=CORAL, font_size=12.5,
            ),
            "SUBWORD EFFICIENCY",
            "BPE automatically discovers frequent aromatic motifs (c1cc, c12), halving sequence length and cutting Transformer attention memory ~4×.",
            "在真正的大分子如 CEP 光伏给受体材料上，平均每条正则分词还要 47 个词元。通过 20 行纯 Python 实现的 25 轮贪心 BPE 合并，模型无需任何人工化学规则，自己就从统计频率里学出了 cc、c12、c1cc 等芳环骨架子词，把平均长度直接压到 24.4 个词元，为后续平方级复杂度的注意力机制省下了近 4 倍显存。",
            5, total,
        ),
        section_divider_slide(
            2, "PART 02",
            "Embedding Geometry & Mat2Vec",
            "From orthogonal One-Hot blind spots to periodic-table vector spaces",
            "Lookup matrix E ∈ ℝ^{|V|×d} · Cosine similarity · Mat2Vec (Nature 2019)",
            PARTS,
            "拿到了离散的整数 ID 后，第二部分我们来回答：神经网络是如何仅凭阅读文献或分子上下文，自发理解不同元素和化学体系之间的相似性的？",
            6, total,
        ),
        split_slide(
            "One-Hot Blind Spots vs. Dense Learned Embeddings",
            fig_07_onehot_vs_dense(),
            code_panel(
                "08a · Orthogonal vs. Dense Cosine",
                '''import numpy as np

def cos_sim(u, v):
    denom = np.linalg.norm(u) * np.linalg.norm(v)
    return float(np.dot(u, v) / denom)

# One-Hot: every pair is strictly orthogonal
print("One-Hot cos(Li, Na):", cos_sim([1,0,0], [0,1,0]))

# Dense 6D Mat2Vec-style vectors (§2.1 Cell 14)
li = np.array([1.0, 0.0, 0.0, 0.0, 0.1, 0.9])
na = np.array([0.0, 0.0, 0.0, 1.0, 0.1, 0.9])
pb = np.array([0.1, 1.0, 0.0, 0.0, 0.8, 0.1])
print("Dense   cos(Li, Na):", round(cos_sim(li, na), 3))
print("Dense   cos(Li, Pb):", round(cos_sim(li, pb), 3))''',
                '''One-Hot cos(Li, Na): 0.0
Dense   cos(Li, Na): 0.451
Dense   cos(Li, Pb): 0.155''',
                badge="§2.1 CELL 13–14", accent=NAVY, font_size=11.5,
            ),
            "SEMANTIC GEOMETRY",
            "One-Hot vectors treat every token as equidistant; dense embeddings organize elements by chemical family via co-occurrence alone.",
            "One-Hot 编码最大的缺陷是所有元素向量两两正交，余弦相似度永远是 0——在它眼里锂和钠的相似度，跟锂和铅没有任何区别。而 PyTorch 的 nn.Embedding 本质上是一张可学习的查找表 E：2019 年 Nature 发表的 Mat2Vec 仅靠阅读 330 万篇摘要的共现上下文，就在高维空间里自发还原了元素周期表族性聚类。",
            7, total,
        ),
        split_slide(
            "Mat2Vec Analogy Algebra: Lead-Free Perovskites",
            fig_08_mat2vec_analogy(),
            code_panel(
                "08a · Materials Vector Analogy",
                '''def analogy(a, minus_b, plus_c):
    q = vecs[a] - vecs[minus_b] + vecs[plus_c]
    scores = []
    for k, v in vecs.items():
        if k in {a, minus_b, plus_c}:
            continue
        nv = np.linalg.norm(q) * np.linalg.norm(v)
        cos = float(np.dot(q, v) / nv)
        scores.append((cos, k))
    return sorted(scores, reverse=True)[:3]

p1 = [(k, round(s, 3))
      for s, k in analogy("CsPbI3", "Pb", "Sn")]
p2 = [(k, round(s, 3))
      for s, k in analogy("LiCoO2", "Li", "Na")]
print("Perovskite:", p1)''',
                '''Perovskite: [('CsSnI3', 1.0), ('SiO2', 0.791), ('Li', 0.141)]
Cathode: [('NaCoO2', 1.0), ('Sn', 0.128), ('Pb', 0.128)]''',
                badge="§2.1 CELL 14", accent=CORAL, font_size=11.5,
            ),
            "ANALOGY ARITHMETIC",
            "Chemical substitutions behave as linear translations in embedding space, enabling literature-driven candidate retrieval.",
            "一旦化学概念落进稠密向量空间，就能做惊艳的“材料类比代数”。比如把碘化铅铯减去铅再加上锡，查询向量与无铅钙钛矿碘化锡铯的余弦相似度高达 1.0；同理把钴酸锂减去锂加上钠，立刻锁定钠电正极材料钴酸钠。注意余弦相似度只衡量方向夹角、不受模长干扰，是跨文献检索的黄金指标。",
            8, total,
        ),
        section_divider_slide(
            3, "PART 03",
            "Autoregressive SMILES LM & NLL Probe",
            "Next-token chain rule, Teacher Forcing, and zero-label OOD detection",
            "P(x₁…x_L) = ∏ P(x_t | x_<t) · SmilesLM (GRU) · NLL/tok & Perplexity",
            PARTS,
            "第三部分，我们把序列化嵌入送进循环神经网络 GRU，训练一个自回归 SMILES 语言模型，并展示一个常被忽视的科研绝技：不用任何性质标签，也能用似然值精准抓出分布外异常分子。",
            9, total,
        ),
        split_slide(
            "SMILES Enumeration & Teacher Forcing",
            fig_10_teacher_forcing(),
            code_panel(
                "08a · Enumeration + SmilesLM Training",
                '''# Cell 17: 5x random SMILES -> identical canonical
rand = Chem.MolToRandomSmilesVect(mol, 5, randomSeed=42)

class SmilesLM(nn.Module):
    def __init__(self, vocab_size, d_emb=48, d_hid=96):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, d_emb, padding_idx=0)
        self.rnn = nn.GRU(d_emb, d_hid, batch_first=True)
        self.head = nn.Linear(d_hid, vocab_size)
    def forward(self, x):
        return self.head(self.rnn(self.emb(x))[0])

logits = lm(train_ids[:, :-1])  # (480, 63, 54)
loss = F.cross_entropy(
    logits.reshape(-1, V), train_ids[:, 1:].reshape(-1),
    ignore_index=0,             # mask <PAD>=0
)''',
                '''Cell 17: 5 random SMILES -> 100% same canonical SMILES
Cell 20: logits0=(8,63,54) | loss0=4.089 vs ln(54)=3.989
Cell 21: 28 epochs (480 CEP mols) -> Loss 4.096 -> 1.511''',
                badge="§3.1–3.2 CELL 17/19–21", accent=NAVY, font_size=11.2,
            ),
            "TEACHER FORCING & AUGMENTATION",
            "SMILES enumeration multiplies small datasets symmetrically, while shifted Teacher Forcing ([:, :-1] → [:, 1:]) with ignore_index=0 prevents <PAD> loss distortion.",
            "第三部分先用 Cell 17 演示 SMILES 随机枚举对称增强：对同一个分子调用 MolToRandomSmilesVect 生成 5 种随机写法，规范化还原后全部严格一致。接着用 Teacher Forcing 训练 SmilesLM（词表 54，输入与右移目标维度 (480, 63)）：把真实前缀并行喂给 GRU，并设 ignore_index=0 跳过 PAD 填充位，28 轮后损失从初始随机熵 4.089 附近（理论 ln 54=3.989）收敛到 1.511。",
            10, total,
        ),
        split_slide(
            "Length-Normalized NLL/tok & <PAD> Masking Trap",
            fig_11_nll_ood(),
            code_panel(
                "08a · Masked vs. Unmasked NLL/tok",
                '''@torch.no_grad()
def nll_per_tok(model, smiles_list, mask_pad=True):
    ids = encode_batch(smiles_list)
    logits = model(ids[:, :-1])
    tgt = ids[:, 1:]
    tok = F.cross_entropy(
        logits.reshape(-1, V), tgt.reshape(-1),
        reduction="none"
    ).view(ids.size(0), -1)
    if mask_pad:
        m = (tgt != 0).float()
        return ((tok * m).sum(1) / m.sum(1)).mean()
    return tok.mean(1).mean()  # <PAD> distortion trap!

print("CEP / OSC:", nll_per_tok(lm, cep_test), ...)''',
                '''[Masked]   CEP test = 1.519 | OSC zero-shot = 1.829
[Masked]   Solubility OOD = 3.963 (PPL = 52.6, OOD alarm!)
[Unmasked] Solubility <PAD> trap = 7.377 (distorted!)''',
                badge="§3.3 CELL 23", accent=CORAL, font_size=11.3,
            ),
            "LENGTH NORMALIZATION",
            "Dividing masked NLL by non-pad token count L isolates per-token surprise (3.963 OOD vs. 1.519 CEP)—whereas forgetting mask_pad=True distorts Solubility to 7.377.",
            "为什么不能直接比整条分子的概率、也不能在分母里算进 PAD？因为长分子概率连乘天然更低；必须用有效非填充掩码算出每词元平均负对数似然 NLL/tok（其指数就是困惑度 PPL）。Cell 23 实测：加掩码后同源 CEP 测试集为 1.519、有机半导体 OSC 为 1.829，而完全陌生的 AqSolDB 水溶性盐飙升到 3.963（PPL 约 52.6），无需标签即触发 OOD 警报；反例若不屏蔽 PAD，短分子填充位会把结果扭曲到 7.377！",
            11, total,
        ),
        section_divider_slide(
            4, "PART 04",
            "Replay Fine-Tuning & Pretrained LSTM",
            "Adapting pretrained chemical syntax to small OSC sets without catastrophic forgetting",
            "§4.1 Replay FT (max_len=64) · Cell 28 SmilesLSTM (867,941 params) · Exercise 08a-3",
            PARTS,
            "第四部分我们进入真实科研迁移场景：当课题组只有几十到一百多条有机半导体实验数据时，如何利用经验回放机制微调语言模型、防住灾难性遗忘，并衔接预训练 SmilesLSTM 底座？",
            12, total,
        ),
        split_slide(
            "Replay Fine-Tuning & Pretrained SmilesLSTM (Cell 28)",
            fig_13_finetune_forgetting(),
            code_panel(
                "08a · Replay Buffer & Pretrained LSTM",
                '''# Cell 26: Shared encode_batch(..., max_len=64)
# aligns OSC & CEP shapes before torch.cat!
all_ft = encode_batch(osc_60 + cep_smiles[:60])
osc_tr, cep_pool = all_ft[:60], all_ft[60:]

def run_ft(base, lr=8e-4, replay_frac=0.30):
    # Mix 30% CEP replay to tame forgetting
    batch = torch.cat([osc_tr, cep_pool[idx]], dim=0)
    ...

# Cell 28: smiles_lstm_pretrained.pt (867,941 params)
pre = SmilesLSTM(len(pt_vocab), **ckpt["config"])
pre.load_state_dict(ckpt["state_dict"])''',
                '''Cell 26: Pure FT (lr=3e-3) vs Replay (lr=8e-4, 30%)
Cell 28: 867,941 params | vocab=37 (7,314 AqSolDB mols)
Zero-shot NLL/tok -> AqSolDB: 1.015 | OSC: 0.978''',
                badge="§4.1–4.2 CELL 26/28", accent=CORAL, font_size=11.3,
            ),
            "TRANSFER & REPLAY",
            "Pad OSC & CEP sequences to a shared max_len=64 before torch.cat replay; then leverage the 867,941-param pretrained SmilesLSTM with 5× SMILES augmentation (08a-3).",
            "看第四节两个关键实操：首先在 Cell 26 对比纯高学习率微调（lr=3e-3）与温和经验回放（lr=8e-4 并混入 30% CEP 回放池）——注意工程上必须把 OSC 与 CEP 一起按 max_len=64 统一填充对齐长度，torch.cat 才不会张量维度报错！其次看 Cell 28 加载的工业级预训练 SmilesLSTM（867,941 参数、词表 37、在 7,314 个 AqSolDB 分子上用随机 SMILES 增强训了 40 轮），零样本评估 AqSolDB 为 1.015、OSC 为 0.978。课后练习 08a-3 正是基于它用 135 条训练集做 5 倍 SMILES 枚举微调。",
            13, total,
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 08a",
            [
                ("01 · TOKENIZATION", "Regex & BPE", ["CHEM_REGEX keeps Cl, Br, [SiH2]", "100% lossless round-trip check", "25-step BPE cuts len −48.1%"], NAVY),
                ("02 · EMBEDDINGS", "Dense Geometry", ["One-Hot cos = 0.0 blind spot", "Lookup E ∈ ℝ^{|V|×d}", "Mat2Vec perovskite analogies"], CORAL),
                ("03 · NLL PROBE", "Likelihood & OOD", ["5x SMILES enum + Teacher Forcing", "Masked NLL/tok flags OOD (3.963)", "Unmasked <PAD> distorts to 7.377"], NAVY),
                ("04 · FINE-TUNING", "Replay & LSTM", ["Replay FT: lr=8e-4 + 30% buffer", "Shared max_len=64 pad for torch.cat", "SmilesLSTM (867k) -> Ex 08a-3"], CORAL),
            ],
            "NEXT LECTURE · 08B",
            "08b_attention_and_transformers.ipynb — Scaled Dot-Product Attention, Multi-Head Blocks, KV-Cache & Reaction Translation",
            "PRACTICE",
            "Complete 08a-1 (CHEM_TOKEN_RE round-trip), 08a-2 (perovskite/TCO Mat2Vec analogies), and 08a-3 (135 OSC, 5x SMILES aug on SmilesLSTM) before 08b.",
            "总结 08a 全节：我们从化学正则分词和 BPE 压缩出发，跨过 One-Hot 盲区走进 Mat2Vec 语义空间，利用 Teacher Forcing 与掩码 NLL/tok 实现无标签 OOD 探测（3.963 vs 未掩码陷阱 7.377），并用统一长度填充的经验回放与预训练 SmilesLSTM 完成小样本迁移。请依次完成练习 08a-1（化学正则往返）、08a-2（钙钛矿/TCO 向量类比）与 08a-3（135 条 OSC 5 倍枚举微调）后，进入 08b 的 Transformer 世界！",
            14, total,
        ),
    ]

    html_text = render_deck_html(
        "08a · Chemical Tokenization, Embeddings & Sequence Probes — AI for Materials Science",
        "Slide Overview · 08a Tokenization, Embeddings & Sequence Probes",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
