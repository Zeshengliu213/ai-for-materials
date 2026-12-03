#!/usr/bin/env python3
"""Build 10a · Graph Neural Networks for Molecules HTML Slide Deck (oe-course-slides style)."""
import sys
import numpy as np
from pathlib import Path
from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Molecular Graphs"),
    (2, "02 · Message Passing"),
    (3, "03 · GCN / MPNN / GAT"),
    (4, "04 · Extrap & Depth"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 10A ───────────────────────────────────────────

def fig_04_inductive_bias() -> str:
    b = []
    # Top Card: Inductive Bias Table
    b.append(svg_card(12, 8, 696, 204, "Inductive Bias: Matching Architecture to Data Symmetry",
                      "Different physical domains demand different structural assumptions", NAVY))

    headers = ["Domain", "Input Structure", "Natural Symmetry", "Architecture"]
    hx = [38, 185, 375, 575]
    for x, hd in zip(hx, headers):
        b.append(f'<text x="{x}" y="82" font-size="11.5" fill="{MUTED}">{hd}</text>')
    b.append(f'<line x1="28" y1="90" x2="692" y2="90" stroke="{BORDER}" stroke-width="1"/>')

    rows = [
        ("Tabular", "Fixed feature vector", "None (column order fixed)", "MLP / RF", False),
        ("Image", "2D regular pixel grid", "2D translation", "CNN", False),
        ("Text / Seq", "1D ordered token list", "Order + long-range attention", "Transformer", False),
        ("Molecule", "Arbitrary graph G = (V, E)", "Atom permutation invariance", "GNN", True),
    ]
    for i, (dom, inp, sym, arch, hi) in enumerate(rows):
        y = 114 + i * 24
        if hi:
            b.append(f'<rect x="26" y="{y-16}" width="668" height="23" rx="5" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY}" stroke-width="1"/>')
        col = NAVY if hi else INK
        acol = CORAL if hi else MUTED
        b.append(f'<text x="38" y="{y}" font-size="11.5" fill="{col}">{dom}</text>')
        b.append(f'<text x="185" y="{y}" font-size="11.5" fill="{col}">{inp}</text>')
        b.append(f'<text x="375" y="{y}" font-size="11.5" fill="{col}">{sym}</text>')
        b.append(f'<text x="575" y="{y}" font-size="11.5" font-family="Consolas, monospace" fill="{acol}">{arch}</text>')

    # Bottom Card: SMILES Non-Uniqueness vs Unique Graph
    b.append(svg_card(12, 224, 696, 232, "3-Methylthiophene: 4 Valid SMILES Strings → 1 Unique Graph",
                      "SMILES depends on traversal order; molecular graph G = (V, E) does not", CORAL))

    # Left: RDKit 3-methylthiophene
    b.append(f'<rect x="28" y="290" width="164" height="148" rx="8" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.1"/>')
    b.append(rdkit_svg_group("Cc1ccsc1", 34, 294, 152, 118, bond_len=20, stroke_color=NAVY))
    b.append(f'<text x="110" y="428" text-anchor="middle" font-size="11" fill="{MUTED}">6 heavy atoms</text>')

    # Middle: 4 SMILES strings (coral warning)
    smiles_list = ["Cc1ccsc1", "c1cscc1C", "c1scc(C)c1", "Cc1sccc1"]
    for i, sm in enumerate(smiles_list):
        sy = 294 + i * 36
        b.append(f'<line x1="194" y1="364" x2="238" y2="{sy+14}" stroke="{CORAL}" stroke-width="1.2" marker-end="url(#aCoral)"/>')
        b.append(f'<rect x="244" y="{sy}" width="150" height="28" rx="5" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1.1"/>')
        b.append(f'<text x="319" y="{sy+18}" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">{sm}</text>')

    # Right: 1 Unique Graph box
    b.append(f'<line x1="398" y1="364" x2="444" y2="364" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="450" y="296" width="240" height="136" rx="9" fill="{NAVY_TINT}" fill-opacity="0.28" stroke="{NAVY}" stroke-width="1.4"/>')
    b.append(f'<text x="570" y="328" text-anchor="middle" font-size="13.5" fill="{NAVY}">1 Unique Graph G = (V, E)</text>')
    b.append(f'<text x="570" y="354" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">V: 6 atom feature vectors</text>')
    b.append(f'<text x="570" y="376" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">E: 12 directed bond edges</text>')
    b.append(f'<text x="570" y="406" text-anchor="middle" font-size="11" fill="{MUTED}">No canonical numbering needed!</text>')
    return svg_wrap("\n".join(b))


def fig_05_graph_tensors() -> str:
    b = []
    # Left Card: Thiophene + alpha vs beta symmetry
    b.append(svg_card(12, 8, 326, 448, "Thiophene (c1ccsc1)",
                      "α-C and β-C have identical 31-dim x[i]!", NAVY))
    b.append(rdkit_svg_group("c1ccsc1", 56, 72, 238, 175, bond_len=28, stroke_color=NAVY))

    # Alpha vs Beta symmetry box
    b.append(f'<rect x="28" y="256" width="294" height="184" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="175" y="280" text-anchor="middle" font-size="12.5" fill="{CORAL}">Identical Local Node Features</text>')
    b.append(f'<line x1="44" y1="290" x2="306" y2="290" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="44" y="314" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">atom 0 (α-C): [1,0,..., sp2, deg=2]</text>')
    b.append(f'<text x="44" y="336" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">atom 1 (β-C): [1,0,..., sp2, deg=2]</text>')
    b.append(f'<rect x="44" y="352" width="262" height="28" rx="5" fill="{CORAL_TINT}" fill-opacity="0.6" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="175" y="370" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">x[0] == x[1]  →  100% True!</text>')
    b.append(f'<text x="175" y="402" text-anchor="middle" font-size="11" fill="{INK}">α-C bonds to Sulfur (S); β-C does not.</text>')
    b.append(f'<text x="175" y="420" text-anchor="middle" font-size="11" fill="{MUTED}">Only message passing breaks symmetry!</text>')

    # Right Card: Three PyTorch Graph Tensors
    b.append(svg_card(352, 8, 356, 448, "PyTorch Graph Dictionary",
                      "3 sparse tensors represent any molecule", CORAL))

    tensors = [
        ("x", "(5, 31)  float32", NAVY,
         ["9 elem + 1 other = 10", "3 hyb + 1 other = 4", "deg (6) + H (5) + chg (4)", "+ is_aromatic + is_in_ring"]),
        ("edge_index", "(2, 10)  int64", CORAL,
         ["COO sparse format [src; dst]", "5 bonds × 2 directions = 10", "Allows asymmetric messages i→j"]),
        ("edge_attr", "(10, 6)  float32", NAVY,
         ["4 bond types (single/2/3/arom)", "+ is_conjugated (1)", "+ is_in_ring (1)"]),
    ]
    for i, (name, shp, col, lines) in enumerate(tensors):
        y = 76 + i * 126
        b.append(f'<rect x="370" y="{y}" width="320" height="112" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="386" y="{y+24}" font-size="13.5" font-family="Consolas, monospace" fill="{col}">{name}</text>')
        b.append(f'<rect x="526" y="{y+8}" width="148" height="22" rx="5" fill="{NAVY_TINT if col==NAVY else CORAL_TINT}" fill-opacity="0.55"/>')
        b.append(f'<text x="600" y="{y+23}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{shp}</text>')
        b.append(f'<line x1="386" y1="{y+34}" x2="674" y2="{y+34}" stroke="{BORDER}" stroke-width="0.9"/>')
        for j, ln in enumerate(lines):
            b.append(f'<text x="386" y="{y+52 + j*16}" font-size="11" fill="{INK}">· {ln}</text>')
    return svg_wrap("\n".join(b))


def fig_07_receptive_field() -> str:
    # Compute exact h = h + A @ h on 2,2'-bithiophene ("s1cccc1-c1cccs1")
    mol = Chem.MolFromSmiles("s1cccc1-c1cccs1")
    A = Chem.GetAdjacencyMatrix(mol).astype(int)
    h = np.zeros(mol.GetNumAtoms(), dtype=int)
    h[0] = 1
    rounds = [h.copy()]
    for _ in range(3):
        h = h + A @ h
        rounds.append(h.copy())

    b = []
    panels = [
        (12, 8, "Round 0 · Seed at S0", "Only Sulfur (atom 0) has h = 1", NAVY, rounds[0], "0-hop: S0=1, all others=0"),
        (368, 8, "Round 1 · 1-Hop Neighbors", "α-carbons receive message from S0", NAVY, rounds[1], "α-C (1,4) = 1; β-C (2,3) = 0"),
        (12, 238, "Round 2 · 2-Hop Expansion", "β-carbons & bridge C4 see S0", CORAL, rounds[2], "S0=3, α-C1=2, α-C4=2, β-C=1, C5=1"),
        (368, 238, "Round 3 · Crosses Ring Bridge", "Signal reaches 2nd ring α-C & S9", CORAL, rounds[3], "S0=7, C4=7, C5=3, Ring-2 C6/S9=1"),
    ]
    for idx, (x, y, title, sub, col, vals, note) in enumerate(panels):
        b.append(svg_card(x, y, 340, 218, title, sub, col))
        b.append(rdkit_svg_group("s1cccc1-c1cccs1", x + 16, y + 58, 172, 92, bond_len=16, stroke_color=col))
        # Bar-strip of atom values 0..9 on right side of card
        bx0 = x + 194
        max_v = max(int(vals.max()), 1)
        b.append(f'<text x="{bx0}" y="{y+70}" font-size="10" fill="{MUTED}">h[0..9] values:</text>')
        for a_i in range(10):
            ay = y + 78 + a_i * 11
            v = int(vals[a_i])
            bw = (v / max_v) * 86
            vcol = col if v > 0 else BORDER
            b.append(f'<text x="{bx0}" y="{ay+8}" font-size="9" font-family="Consolas, monospace" fill="{MUTED}">{a_i}</text>')
            b.append(f'<rect x="{bx0+14}" y="{ay+1}" width="{max(bw, 2.0):.1f}" height="7" rx="2" fill="{vcol}" fill-opacity="0.75"/>')
            b.append(f'<text x="{bx0+106}" y="{ay+8}" font-size="9" font-family="Consolas, monospace" fill="{INK if v>0 else MUTED}">{v}</text>')
        b.append(f'<rect x="{x+14}" y="{y+188}" width="312" height="22" rx="4" fill="{NAVY_TINT if col==NAVY else CORAL_TINT}" fill-opacity="0.45"/>')
        b.append(f'<text x="{x+170}" y="{y+203}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{note}</text>')
    return svg_wrap("\n".join(b))


def fig_08_mpnn_batching() -> str:
    b = []
    # Top Card: 3-Step MPNN Layer
    b.append(svg_card(12, 8, 696, 214, "Inside MessagePassingLayer: 3-Step Vectorized Flow",
                      "Pure PyTorch with index_add_ — zero external graph libraries required", NAVY))

    steps = [
        ("1 · MESSAGE", "[h[src] || edge_attr]", "msg = M_mlp(cat)", "shape: (2E, 64)", NAVY),
        ("2 · AGGREGATE", "index_add_(0, dst, msg)", "m[i] = Σ_{j→i} msg", "shape: (N, 64)", CORAL),
        ("3 · UPDATE", "[h[i] || m[i]] → U_mlp", "h_new = ReLU(U(...))", "shape: (N, 64)", NAVY),
    ]
    for i, (st, l1, l2, shp, col) in enumerate(steps):
        sx = 30 + i * 226
        b.append(f'<rect x="{sx}" y="76" width="202" height="128" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{sx+101}" y="98" text-anchor="middle" font-size="12" fill="{col}">{st}</text>')
        b.append(f'<line x1="{sx+14}" y1="106" x2="{sx+188}" y2="106" stroke="{BORDER}" stroke-width="0.9"/>')
        b.append(f'<text x="{sx+101}" y="128" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{l1}</text>')
        b.append(f'<text x="{sx+101}" y="152" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{l2}</text>')
        b.append(f'<rect x="{sx+28}" y="170" width="146" height="22" rx="4" fill="{NAVY_TINT if col==NAVY else CORAL_TINT}" fill-opacity="0.5"/>')
        b.append(f'<text x="{sx+101}" y="185" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{shp}</text>')
        if i < 2:
            mid = "aCoral" if col == CORAL else "aNavy"
            b.append(f'<line x1="{sx+204}" y1="140" x2="{sx+224}" y2="140" stroke="{col}" stroke-width="1.6" marker-end="url(#{mid})"/>')

    # Bottom Card: Disjoint Block-Diagonal Batching
    b.append(svg_card(12, 236, 696, 220, "Disjoint Super-Graph Batching (collate)",
                      "Variable-size molecules pack into 1 disconnected graph via index offset + batch vector", CORAL))

    # Left: Mol 0 + Mol 1
    b.append(f'<rect x="30" y="302" width="196" height="62" rx="7" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="128" y="324" text-anchor="middle" font-size="12" fill="{NAVY}">Mol 0: Thiophene</text>')
    b.append(f'<text x="128" y="346" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">nodes 0..4 | offset +0</text>')

    b.append(f'<rect x="30" y="376" width="196" height="62" rx="7" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="128" y="398" text-anchor="middle" font-size="12" fill="{CORAL}">Mol 1: Bithiophene</text>')
    b.append(f'<text x="128" y="420" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{INK}">nodes 0..9 → 5..14 (+5)</text>')

    b.append(f'<line x1="230" y1="333" x2="278" y2="358" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="230" y1="407" x2="278" y2="382" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    # Right: Super-graph block diagonal + batch vector
    b.append(f'<rect x="286" y="302" width="402" height="136" rx="8" fill="{WHITE}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<text x="487" y="324" text-anchor="middle" font-size="12" fill="{INK}">1 Super-Graph (15 atoms, 0 cross-edges)</text>')
    # Block diagonal schematic
    b.append(f'<rect x="306" y="336" width="48" height="40" rx="4" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="330" y="360" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">A₀</text>')
    b.append(f'<rect x="356" y="378" width="66" height="46" rx="4" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="389" y="405" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">A₁</text>')
    b.append(f'<text x="389" y="360" text-anchor="middle" font-size="11" fill="{MUTED}">0</text>')
    b.append(f'<text x="330" y="405" text-anchor="middle" font-size="11" fill="{MUTED}">0</text>')

    # Batch tracking vector
    b.append(f'<text x="444" y="354" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">batch = [0,0,0,0,0,</text>')
    b.append(f'<text x="444" y="374" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">         1,1,1,1,1,1,1,1,1,1]</text>')
    b.append(f'<text x="444" y="402" font-size="11" fill="{INK}">Readout sums per batch ID:</text>')
    b.append(f'<text x="444" y="420" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">out.index_add_(0, batch, h)</text>')
    return svg_wrap("\n".join(b))


def fig_09_permutation() -> str:
    b = []
    # Top Card: Original G vs Permuted P*G
    b.append(svg_card(12, 8, 696, 218, "Permuting Atom Numbering on 3-Methylthiophene",
                      "order = [3, 5, 0, 2, 4, 1] reorders rows/cols of A (P · A · Pᵀ)", NAVY))

    b.append(f'<rect x="30" y="76" width="276" height="134" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="168" y="96" text-anchor="middle" font-size="12" fill="{NAVY}">Original G (0..5)</text>')
    b.append(rdkit_svg_group("Cc1ccsc1", 40, 102, 120, 96, bond_len=17, stroke_color=NAVY))
    b.append(f'<text x="172" y="128" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">A[0] = [0,1,0,0,0,0]</text>')
    b.append(f'<text x="172" y="146" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">A[1] = [1,0,1,0,0,1]</text>')
    b.append(f'<text x="172" y="164" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">... (6×6 adj)</text>')

    b.append(f'<line x1="312" y1="143" x2="394" y2="143" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="353" y="132" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Permute P</text>')

    b.append(f'<rect x="402" y="76" width="286" height="134" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="545" y="96" text-anchor="middle" font-size="12" fill="{CORAL}">Permuted P·G (Renumbered)</text>')
    b.append(rdkit_svg_group("Cc1ccsc1", 412, 102, 120, 96, bond_len=17, stroke_color=CORAL))
    b.append(f'<text x="540" y="128" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">A&apos;[0] = [0,0,0,1,1,0]</text>')
    b.append(f'<text x="540" y="146" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">A&apos;[1] = [0,0,0,0,1,1]</text>')
    b.append(f'<text x="540" y="164" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">Same bond topology!</text>')

    # Bottom Card: Equivariance vs Invariance
    b.append(svg_card(12, 240, 696, 216, "Two Distinct Symmetries Verified to Machine Precision",
                      "Equivariance at the atom level · Invariance at the molecule level", CORAL))

    b.append(f'<rect x="30" y="308" width="318" height="130" rx="8" fill="{NAVY_TINT}" fill-opacity="0.28" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="189" y="334" text-anchor="middle" font-size="13" fill="{NAVY}">1 · Node Permutation Equivariance</text>')
    b.append(f'<text x="189" y="360" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">h(P · G) == P · h(G)</text>')
    b.append(f'<text x="189" y="384" text-anchor="middle" font-size="11" fill="{MUTED}">Atom embeddings permute identically</text>')
    b.append(f'<text x="189" y="416" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">||Δh||_max = 0.00e+00</text>')

    b.append(f'<rect x="372" y="308" width="316" height="130" rx="8" fill="{CORAL_TINT}" fill-opacity="0.38" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="530" y="334" text-anchor="middle" font-size="13" fill="{CORAL}">2 · Graph Readout Invariance</text>')
    b.append(f'<text x="530" y="360" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">y(P · G) == y(G)  (Sum Readout)</text>')
    b.append(f'<text x="530" y="384" text-anchor="middle" font-size="11" fill="{MUTED}">Predicted logS is 100% order-free</text>')
    b.append(f'<text x="530" y="416" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">0.027382 vs 0.027382 (1.12e-08)</text>')
    return svg_wrap("\n".join(b))


def fig_11_arch_comparison() -> str:
    b = []
    # Top Card: 3 Architectures
    b.append(svg_card(12, 8, 696, 214, "Three Classic GNN Aggregation Rules",
                      "How each layer weights incoming neighbor messages on the same AqSolDB split", NAVY))

    cols = [
        ("GCN (Kipf &amp; Welling)", "NO BOND FEATURES", "m_i = Σ  h_j / √(d_i · d_j)", "Fixed degree normalization", "18,753 params", CORAL),
        ("MPNN (Gilmer et al.)", "BOND FEATURES YES", "m_i = Σ  M([h_j || e_ij])", "Edge-conditioned MLP", "44,673 params", NAVY),
        ("GAT (Attention)", "BOND FEATURES YES", "m_i = Σ  α_ij · W h_j", "α_ij = Softmax(a([Wh_i||Wh_j||We_ij]))", "32,769 params", NAVY),
    ]
    for i, (hd, bdg, eq, desc, prm, col) in enumerate(cols):
        cx = 28 + i * 228
        b.append(f'<rect x="{cx}" y="76" width="212" height="130" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx+106}" y="98" text-anchor="middle" font-size="12" fill="{col}">{hd}</text>')
        b.append(f'<rect x="{cx+34}" y="106" width="144" height="18" rx="4" fill="{NAVY_TINT if col==NAVY else CORAL_TINT}" fill-opacity="0.55"/>')
        b.append(f'<text x="{cx+106}" y="119" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{col}">{bdg}</text>')
        b.append(f'<text x="{cx+106}" y="144" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{INK}">{eq}</text>')
        b.append(f'<text x="{cx+106}" y="166" text-anchor="middle" font-size="10.5" fill="{MUTED}">{desc}</text>')
        b.append(f'<text x="{cx+106}" y="190" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{prm}</text>')

    # Bottom Card: Controlled 40-Epoch Test RMSE Bar Chart
    b.append(svg_card(12, 236, 696, 220, "Controlled 40-Epoch Benchmark on AqSolDB (1,896 Test Molecules)",
                      "Lower Test RMSE (logS) is better · Explicit bond features drive the accuracy gain", CORAL))

    bars = [
        ("GCN  (No Bond Feat)", 1.089, CORAL),
        ("MPNN (Bond MLP)",     1.048, NAVY_MID),
        ("GAT  (Bond Attn)",    1.042, NAVY),
    ]
    ox, pw = 216, 408
    def bx(v): return ((v - 0.98) / 0.14) * pw  # zoom 0.98..1.12 to highlight gap cleanly
    for i, (lbl, val, col) in enumerate(bars):
        y = 306 + i * 44
        w = bx(val)
        b.append(f'<text x="{ox-12}" y="{y+18}" text-anchor="end" font-size="12" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="{ox}" y="{y+2}" width="{w:.1f}" height="24" rx="5" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{ox+w+10:.1f}" y="{y+19}" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{val:.3f} logS</text>')

    b.append(f'<text x="360" y="442" text-anchor="middle" font-size="11" fill="{MUTED}">Axis zoomed to [0.98, 1.12] · 60-epoch MPNN reaches 1.06 (or 1.04 tuned)</text>')
    return svg_wrap("\n".join(b))


def fig_12_gat_attention() -> str:
    b = []
    # Left Card: D-A Chromophore structure
    b.append(svg_card(12, 8, 340, 448, "Donor–Acceptor Chromophore",
                      "O=Cc1cc(-c2ccc3nsnc3c2)sc1 (15 heavy atoms)", NAVY))
    b.append(rdkit_svg_group("O=Cc1cc(-c2ccc3nsnc3c2)sc1", 22, 82, 316, 195, bond_len=19, stroke_color=NAVY))

    b.append(f'<rect x="28" y="290" width="308" height="148" rx="8" fill="{CORAL_TINT}" fill-opacity="0.4" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="182" y="316" text-anchor="middle" font-size="12.5" fill="{CORAL}">Where Does GAT Focus Attention?</text>')
    b.append(f'<line x1="44" y1="326" x2="320" y2="326" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="44" y="350" font-size="11.5" fill="{INK}">· Polar aldehyde C=O &amp; thiophene C2–C3 (1.40×)</text>')
    b.append(f'<text x="44" y="374" font-size="11.5" fill="{INK}">· Benzothiadiazole acceptor C12–C8 (1.34×)</text>')
    b.append(f'<text x="44" y="398" font-size="11.5" fill="{INK}">· Inter-ring conjugated bridge C7–C8 (1.20×)</text>')
    b.append(f'<text x="44" y="422" font-size="11" fill="{MUTED}">Sparse softmax amplifies polar/solvation sites</text>')

    # Right Card: Top Attention Gain Bars
    b.append(svg_card(368, 8, 340, 448, "Learned Bond Attention Gain",
                      "Ratio: GAT α_ij / Uniform (1 / deg)", CORAL))

    gains = [
        ("C2–C3   (AROM)", 0.585, 1.40, CORAL),
        ("C12–C8  (AROM)", 0.447, 1.34, CORAL),
        ("C15–C2  (AROM)", 0.501, 1.20, NAVY),
        ("C7–C8   (AROM)", 0.500, 1.20, NAVY),
        ("C1–C2   (SING)", 0.488, 1.17, NAVY_MID),
        ("C12–C13 (AROM)", 0.485, 1.16, NAVY_MID),
    ]
    ox, pw = 492, 184
    def gx(g): return (g / 1.60) * pw
    # 1.00x uniform baseline
    x_base = ox + gx(1.0)
    b.append(f'<line x1="{x_base:.1f}" y1="84" x2="{x_base:.1f}" y2="394" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{x_base:.1f}" y="410" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">1.00× uniform</text>')

    for i, (lbl, alpha, gain, col) in enumerate(gains):
        y = 98 + i * 48
        w = gx(gain)
        b.append(f'<text x="{ox-8}" y="{y+16}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="{ox}" y="{y+2}" width="{w:.1f}" height="20" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{ox+w+6:.1f}" y="{y+16}" font-size="11" font-family="Consolas, monospace" fill="{col}">{gain:.2f}×</text>')
        b.append(f'<text x="{ox+6}" y="{y+16}" font-size="9.5" font-family="Consolas, monospace" fill="{WHITE}">α={alpha:.3f}</text>')

    b.append(f'<text x="538" y="438" text-anchor="middle" font-size="11" fill="{MUTED}">GCN forces 1.00× on every bond; GAT adapts</text>')
    return svg_wrap("\n".join(b))


def fig_14_extrap_oversmooth() -> str:
    b = []
    # Left Card: Acene Series Extrapolation
    b.append(svg_card(12, 8, 340, 448, "Acene Extrapolation (N = 1..5)",
                      "Sum-GNN tracks ring scaling; RF saturates", NAVY))

    ox, oy, pw, ph = 58, 306, 268, 200
    def px(n): return ox + ((n - 0.7) / 4.6) * pw
    def py(ls): return oy - ((ls + 9.5) / 9.0) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for tick in [-2, -4, -6, -8]:
        yt = py(tick)
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-8}" y="{yt+4:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{tick}</text>')
    for n in [1, 2, 3, 4, 5]:
        b.append(f'<text x="{px(n):.1f}" y="{oy+16}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{n}</text>')

    # Unseen pentacene shade
    x_p = px(4.5)
    b.append(f'<rect x="{x_p:.1f}" y="{oy-ph}" width="{ox+pw-x_p:.1f}" height="{ph}" fill="{CORAL_TINT}" fill-opacity="0.55"/>')
    b.append(f'<text x="{(x_p+ox+pw)/2:.1f}" y="{oy-ph+16}" text-anchor="middle" font-size="9.5" fill="{CORAL}">Unseen</text>')

    ns_m = [1, 2, 3, 4]
    meas = [-1.64, -4.31, -6.44, -8.60]
    ns = [1, 2, 3, 4, 5]
    rf = [-1.69, -4.14, -5.96, -8.27, -8.38]
    gnn = [-1.22, -3.71, -5.86, -7.34, -8.11]

    b.append(f'<path d="{pts_to_path([px(n) for n in ns_m], [py(v) for v in meas])}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-dasharray="4 3"/>')
    b.append(f'<path d="{pts_to_path([px(n) for n in ns], [py(v) for v in rf])}" fill="none" stroke="{CORAL}" stroke-width="2.0"/>')
    b.append(f'<path d="{pts_to_path([px(n) for n in ns], [py(v) for v in gnn])}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    for n, v in zip(ns, rf):
        b.append(f'<circle cx="{px(n):.1f}" cy="{py(v):.1f}" r="3.5" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.8"/>')
    for n, v in zip(ns, gnn):
        b.append(f'<circle cx="{px(n):.1f}" cy="{py(v):.1f}" r="3.8" fill="{NAVY}"/>')

    b.append(f'<text x="192" y="338" text-anchor="middle" font-size="11" fill="{INK}">Rings N (Pentacene = 5)</text>')
    b.append(f'<text x="192" y="356" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">Sum-GNN: -7.34 → -8.11 (monotonic)</text>')
    b.append(f'<text x="192" y="372" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">RF (02a): -8.27 → -8.38 (saturates)</text>')
    b.append(rdkit_svg_group("c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", 34, 376, 294, 72, bond_len=15, stroke_color=NAVY))

    # Right Card: Deep GNN Oversmoothing
    b.append(svg_card(368, 8, 340, 448, "Deep GNN Oversmoothing (L = 0..24)",
                      "Too many layers collapse all atom embeddings", CORAL))

    sx, sy, sw, sh = 420, 344, 266, 232
    def qx(l): return sx + (l / 24.0) * sw
    def qy(c): return sy - ((c - 0.15) / 0.90) * sh

    # Sweet spot L=3..5
    x3, x5 = qx(3), qx(5)
    b.append(f'<rect x="{x3:.1f}" y="{sy-sh}" width="{x5-x3+10:.1f}" height="{sh}" fill="{NAVY_TINT}" fill-opacity="0.55"/>')
    b.append(f'<text x="{(x3+x5)/2+5:.1f}" y="{sy-sh+16}" text-anchor="middle" font-size="10" fill="{NAVY}">L=3–5</text>')

    b.append(f'<line x1="{sx}" y1="{sy}" x2="{sx+sw}" y2="{sy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy-sh}" stroke="{INK}" stroke-width="1.2"/>')
    for cv in [0.2, 0.4, 0.6, 0.8, 1.0]:
        yt = qy(cv)
        b.append(f'<line x1="{sx}" y1="{yt:.1f}" x2="{sx+sw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{sx-8}" y="{yt+4:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{cv:.1f}</text>')
    for lv in [0, 4, 8, 12, 16, 20, 24]:
        b.append(f'<text x="{qx(lv):.1f}" y="{sy+16}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{INK}">{lv}</text>')

    # Analytical smoothing progression (Vanilla rapidly approaches 1.0; Residual retains identity longer)
    ls_arr = np.linspace(0, 24, 49)
    cos_van = 1.0 - 0.78 * np.exp(-0.42 * ls_arr)
    cos_res = 1.0 - 0.78 * np.exp(-0.11 * ls_arr)
    b.append(f'<path d="{pts_to_path([qx(v) for v in ls_arr], [qy(v) for v in cos_van])}" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')
    b.append(f'<path d="{pts_to_path([qx(v) for v in ls_arr], [qy(v) for v in cos_res])}" fill="none" stroke="{NAVY}" stroke-width="2.2" stroke-dasharray="5 3"/>')

    b.append(f'<rect x="468" y="274" width="218" height="54" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<line x1="478" y1="292" x2="500" y2="292" stroke="{CORAL}" stroke-width="2.2"/>')
    b.append(f'<text x="506" y="296" font-size="10" fill="{CORAL}">Vanilla MPNN → ~1.0 collapse</text>')
    b.append(f'<line x1="478" y1="314" x2="500" y2="314" stroke="{NAVY}" stroke-width="2.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="506" y="318" font-size="10" fill="{NAVY}">Residual: h ← h + α·MPNN(h)</text>')

    b.append(f'<text x="{sx+sw/2}" y="{sy+36}" text-anchor="middle" font-size="11" fill="{INK}">Network Depth L (Message Passing Layers)</text>')
    b.append(f'<text x="538" y="416" text-anchor="middle" font-size="11" fill="{MUTED}">Cell 54: L=16 Vanilla hits 0.993 cosine sim!</text>')
    b.append(f'<text x="538" y="436" text-anchor="middle" font-size="11" fill="{NAVY}">Rule: use L = 3–5 + residual skip connections</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 10A",
            "Graph Neural Networks for Molecules",
            "From Hand-Calculated Message Passing to GCN, MPNN & GAT",
            "Companion Notebook: 10a_graph_neural_networks.ipynb",
            "欢迎来到第 10 章第一节 10a《分子图神经网络基础》。在这一节里，我们不调用任何黑箱图神经网络库，而是直接用纯 PyTorch 从零手写消息传递、图批处理与注意力机制，把化学结构端到端映射为溶解度预测。",
            total
        ),
        roadmap_slide(
            "Lecture 10a Roadmap: Graphs to Learned Representations",
            [
                ("PART 01", "Molecular Graphs", ["SMILES non-uniqueness", "31-dim atom tensor x", "6-dim bond edge_attr", "α-C vs β-C symmetry"], NAVY),
                ("PART 02", "Message Passing", ["Hand-calc bithiophene", "50-line PyTorch MPNN", "Disjoint collate batch", "Equivariance vs invariance"], CORAL),
                ("PART 03", "GCN / MPNN / GAT", ["Controlled 40-ep test", "GCN drops bond feats", "GAT sparse softmax", "D-A bond attention"], NAVY),
                ("PART 04", "Extrap & Depth", ["Sum vs mean readout", "Acene extrapolation", "Deep oversmoothing", "L = 3–5 + residual"], CORAL),
            ],
            "GOAL",
            "Replace handcrafted descriptors with end-to-end graph neural networks obeying permutation symmetry.",
            "10a 节共分四大板块：先认识为什么分子图比 SMILES 更适合做归纳偏置，并拆解 x、edge_index、edge_attr 三张张量；再手算联噻吩消息传播，手写 PyTorch MPNN 与置换测试；接着在 AqSolDB 上对比 GCN、MPNN 和 GAT；最后揭示尺寸外推与深层过平滑规律。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Inductive Bias & Molecular Graphs",
            "Encoding atoms, bonds, and sparse topology without SMILES ambiguity",
            "Inductive bias · SMILES non-uniqueness · x (N, 31) · edge_index (2, 2E) · edge_attr (2E, 6)",
            PARTS,
            "第一部分解答一个根本问题：既然第 8 讲已经学过处理字符串的 Transformer，为什么分子还要专门发明图神经网络？答案在于归纳偏置与分子图三要素。",
            3, total
        ),
        split_slide(
            "Inductive Bias: Why Graphs Beat Raw SMILES",
            fig_04_inductive_bias(),
            code_panel(
                "10a · SMILES Non-Uniqueness",
                """from rdkit import Chem

mol = Chem.MolFromSmiles("Cc1ccsc1")
for seed in range(4):
    s = Chem.MolToSmiles(
        mol, doRandom=True, canonical=False
    )
    print(s)""",
                """Cc1ccsc1
c1cscc1C
Cc1ccsc1
c1scc(C)c1""",
                badge="CELL 09", accent=NAVY
            ),
            "INDUCTIVE BIAS",
            "A molecule has no canonical atom numbering—graphs encode permutation symmetry directly in model structure.",
            "同一个 3-甲基噻吩分子，仅仅改变遍历起点就可以写出四种完全合法但字面不同的 SMILES 字符串。如果让序列模型硬背字符串，它会把大部分算力浪费在重新学习哪些字符其实连在一起；而分子图直接把无序拓扑与化学键写进网络结构。",
            4, total
        ),
        split_slide(
            "Molecular Graph Tensors: x, edge_index & edge_attr",
            fig_05_graph_tensors(),
            code_panel(
                "10a · Building Sparse Graph Tensors",
                """def mol_to_graph(mol):
    feats = [atom_features(a)
             for a in mol.GetAtoms()]
    x = torch.tensor(feats, dtype=torch.float32)
    src, dst, attr = [], [], []
    for b in mol.GetBonds():
        i = b.GetBeginAtomIdx()
        j = b.GetEndAtomIdx()
        bf = bond_features(b)
        src += [i, j]; dst += [j, i]
        attr += [bf, bf]
    ei = torch.tensor([src, dst])
    return {"x": x, "edge_index": ei,
            "edge_attr": torch.tensor(attr)}""",
                """thiophene (5 atoms, 5 bonds):
  x: (5, 31) | edge_index: (2, 10) | edge_attr: (10, 6)
  atom 0 (a-C) == atom 1 (b-C) in x[i] -> True!""",
                badge="CELL 13–19", accent=NAVY, font_size=12.0
            ),
            "SYMMETRY BREAKING",
            "Isolated atom features cannot distinguish α-C from β-C on thiophene—neighbor context is essential.",
            "一张分子图由三个稀疏张量定义：31 维原子特征矩阵 x、记录双向有向边的 2×2E 索引矩阵 edge_index，以及 6 维化学键特征 edge_attr。有趣的是，仅看孤立的 31 维特征，噻吩上的 α 碳和 β 碳完全一模一样，必须靠邻居传消息才能打破对称性。",
            5, total
        ),
        section_divider_slide(
            2, "PART 02", "Message Passing, Batching & Symmetry",
            "Receptive-field expansion, index_add_ layers, and exact permutation tests",
            "A @ h propagation · MessagePassingLayer · collate offset · P·h(G) vs y(G)",
            PARTS,
            "第二部分亲手打造消息传递引擎：先用邻接矩阵在联噻吩上手算感受野如何逐层扩张，再用 50 行纯 PyTorch 实现批处理并严格检验置换对称性。",
            6, total
        ),
        split_slide(
            "Hand-Calculated Receptive Field on 2,2'-Bithiophene",
            fig_07_receptive_field(),
            code_panel(
                "10a · Adjacency Propagation (3 Rounds)",
                """mol = Chem.MolFromSmiles("s1cccc1-c1cccs1")
A = Chem.GetAdjacencyMatrix(mol)

h = np.zeros(mol.GetNumAtoms())
h[0] = 1.0   # seed only at first Sulfur (S0)

for step in range(1, 4):
    h = h + A @ h
    print(f"Round {step}:", h.astype(int))""",
                """Round 1: [1 1 0 0 1 0 0 0 0 0]  (reaches a-C)
Round 2: [3 2 1 1 2 1 0 0 0 0]  (reaches b-C & C5)
Round 3: [7 6 4 4 7 3 1 0 0 1]  (enters ring 2!)""",
                badge="CELL 23", accent=CORAL, font_size=12.5
            ),
            "RECEPTIVE FIELD",
            "L rounds of message passing let each atom see L bonds away—acting as a learnable Morgan fingerprint.",
            "把最初的消息只放在第一个硫原子 S0 上，反复执行 h = h + A @ h：第 1 轮传到邻近的两个 α 碳，第 2 轮穿过桥键到达 β 碳和第二个环，第 3 轮已经进入第二个噻吩环！原本特征完全相同的 α 碳和 β 碳，此刻在数值上拉开了明显差距。",
            7, total
        ),
        split_slide(
            "50-Line PyTorch MPNN & Disjoint-Graph Batching",
            fig_08_mpnn_batching(),
            code_panel(
                "10a · MPNN Layer & collate Batching",
                """class MessagePassingLayer(nn.Module):
    def forward(self, h, ei, edge_attr):
        src, dst = ei
        cat = torch.cat([h[src], edge_attr], -1)
        msg = self.msg_mlp(cat)
        agg = torch.zeros_like(h)
        agg.index_add_(0, dst, msg)
        return torch.relu(self.upd_mlp(
            torch.cat([h, agg], dim=-1)))

def collate(graphs):  # offset + track batch
    edge_indices.append(g["edge_index"] + offset)""",
                """Batch [thiophene (5), bithiophene (10)]:
  Total atoms: 15
  batch = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  SolubilityGNN(hidden=64, L=3): 44,673 params""",
                badge="CELL 25–29", accent=NAVY, font_size=12.0
            ),
            "SPARSE BATCHING",
            "Because molecules vary in size, collate packs a mini-batch into one disconnected super-graph tracked by batch.",
            "不同分子原子数各不相同，无法直接堆成三维张量。工程上的标准解法是 collate 函数：把每个分子的 edge_index 加上累计原子偏移量，再拼成一张彼此不连通的超级大图，同时用 batch 向量标记每个原子属于哪张分子，再用 index_add_ 完成并行求和。",
            8, total
        ),
        split_slide(
            "Node Permutation Equivariance vs. Graph Invariance",
            fig_09_permutation(),
            code_panel(
                "10a · Permutation Symmetry Test",
                """mol = Chem.MolFromSmiles("Cc1ccsc1")
order = [3, 5, 0, 2, 4, 1]
shuffled = Chem.RenumberAtoms(mol, order)

g1, g2 = mol_to_graph(mol), mol_to_graph(shuffled)
h1, h2 = encode_nodes(g1), encode_nodes(g2)
equiv_err = (h2 - h1[order]).abs().max()

out1, out2 = gnn(g1), gnn(g2)
print(f"equiv_err: {equiv_err:.2e}")
print(f"out1={out1:.6f} vs out2={out2:.6f}")""",
                """equiv_err: 0.00e+00
out1=0.027382 vs out2=0.027382 (diff = 1.12e-08)""",
                badge="CELL 31", accent=CORAL, font_size=12.5
            ),
            "EXACT SYMMETRY",
            "Message passing is permutation-equivariant (rows reorder with atoms); sum/mean readout is permutation-invariant.",
            "打乱 3-甲基噻吩的原子编号后，消息传递层输出的特征矩阵会同步按新顺序重排，最大数值误差为 0（置换等变性）；再经过求和池化读出整分子预测值，两次输出在小数点后第八位仍完全一致（置换不变性）。这是图网络从数学结构上自带的铁律。",
            9, total
        ),
        section_divider_slide(
            3, "PART 03", "GCN vs. MPNN vs. GAT on AqSolDB",
            "Controlled comparison on 9,480 molecules and learned bond attention",
            "9,480 clean molecules (6825 / 759 / 1896) · GCN vs MPNN vs GAT · D-A chromophore α_ij",
            PARTS,
            "第三部分把纯手写图网络拉到真实的 9,480 分子 AqSolDB 数据集上，在完全相同的训练集、验证集与测试集划分下，公平对比 GCN、MPNN 和 GAT 三大架构。",
            10, total
        ),
        split_slide(
            "GCN vs. MPNN vs. GAT: Role of Bond Features",
            fig_11_arch_comparison(),
            code_panel(
                "10a · 40-Epoch Controlled Benchmark",
                """# Identical 6825 / 759 / 1896 AqSolDB split
# 1. GCN: symmetric degree norm, no edge_attr
# 2. MPNN: edge-conditioned MLP on [h_src || e]
# 3. GAT: sparse neighbor softmax attention a_ij

for name, model in models.items():
    train_40_epochs(model, train_loader)
    print(name, test_rmse(model))""",
                """Architecture (40 Epochs) | Bonds | Params | Test RMSE
GCN (Degree Norm)      |  No   | 18,753 |   1.089
MPNN (Bond-Cond)       |  Yes  | 44,673 |   1.048
GAT (Bond Attention)   |  Yes  | 32,769 |   1.042""",
                badge="CELL 44", accent=NAVY, font_size=12.0
            ),
            "BONDS MATTER",
            "Dropping bond features (GCN) hurts accuracy (1.089); explicit bond encoding (MPNN/GAT) reaches ~1.04–1.05 logS.",
            "在同一划分下公平训练 40 轮：不读取化学键特征的 GCN 测试误差停在 1.089，而显式编码单键、双键、芳香键与共轭属性的 MPNN 和 GAT 分别降到 1.048 和 1.042（60 轮 MPNN 为 1.06）。证明化学键信息对分子性质预测至关重要。",
            11, total
        ),
        split_slide(
            "GAT Bond Attention on a Donor–Acceptor Chromophore",
            fig_12_gat_attention(),
            code_panel(
                "10a · Extracting Sparse Edge Attention",
                """da_mol = Chem.MolFromSmiles(
    "O=Cc1cc(-c2ccc3nsnc3c2)sc1"
)
g_da = mol_to_graph(da_mol)
alpha = gat_model.layers[-1].last_alpha

# Compare learned alpha_ij vs uniform 1/deg
gain = mean_alpha / (1.0 / deg_dst)
print(bond_df.head(5).to_string(index=False))""",
                """Bond   Type     GAT α_ij  Uniform  Gain
C2-C3  AROMATIC   0.585    0.417   1.40
C12-C8 AROMATIC   0.447    0.333   1.34
C15-C2 AROMATIC   0.501    0.417   1.20
C7-C8  AROMATIC   0.500    0.417   1.20
C1-C2  SINGLE     0.488    0.417   1.17""",
                badge="CELL 45", accent=CORAL, font_size=12.0
            ),
            "INTERPRETABILITY",
            "Sparse neighbor softmax lets GAT dynamically amplify polar and conjugated bridge bonds over uniform 1/deg weights.",
            "把训练好的 GAT 放到极性给体-受体共轭分子上做化学诊断：模型把高于均匀基线 1.2 到 1.4 倍的注意力权重，自动集中到了极性醛基相连的噻吩位点、苯并噻二唑吸电子受体以及环间共轭桥键上——网络自己学会了寻找决定溶解与极性的关键化学键。",
            12, total
        ),
        section_divider_slide(
            4, "PART 04", "Size Extrapolation & Oversmoothing",
            "Sum vs. mean readout on acenes and curing deep-layer representation collapse",
            "Acene series (N=1..5) · sum vs mean pooling · L=0..24 oversmoothing · residual skips",
            PARTS,
            "第四部分剖析图神经网络在材料科学中的两大核心工程洞察：为什么求和读出能外推并五苯尺寸效应，以及为什么不能把 GNN 无脑堆到十几层。",
            13, total
        ),
        split_slide(
            "Acene Extrapolation & Deep GNN Oversmoothing",
            fig_14_extrap_oversmooth(),
            code_panel(
                "10a · Acenes & Residual Skip Update",
                """# Acene Test: Sum-readout GNN vs RF (02a)
# Pentacene (N=5) is NOT in AqSolDB training!

# Deep GNN oversmoothing diagnostic (L = 0..24)
for step_l in range(max_depth):
    h_mp = F.normalize(mp(h_cur, ei, ea), dim=-1)
    if residual:
        h_cur = F.normalize(h_cur + 0.35 * h_mp)
    else:
        h_cur = h_mp  # collapses toward ~1.0!""",
                """Acene     Meas   RF(02a)  Sum-GNN
Tetracene -8.60   -8.27    -7.34
Pentacene   NaN   -8.38    -8.11 (monotonic!)
Oversmoothing L=16: Vanilla cos_sim = 0.993!""",
                badge="CELL 49–54", accent=CORAL, font_size=12.0
            ),
            "DESIGN RULES",
            "Use sum readout for extensive properties; keep molecular GNNs at L = 3–5 layers with residual skips to prevent collapse.",
            "在并苯外推测试中，随机森林在未见过的五并苯处几乎饱和停滞，而求和读出 GNN 像基团贡献法一样随环数单调下降；若改用均值读出则会丢失分子尺寸。同时当层数超过分子直径时，节点特征会快速趋同坍缩，因此工程上一般取 3 到 5 层并配残差连接。",
            14, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 10a",
            [
                ("01 · GRAPH TENSORS", "3 Sparse Arrays", ["x: (N, 31) atom features", "edge_index: (2, 2E) COO", "edge_attr: (2E, 6) bond info"], NAVY),
                ("02 · SYMMETRY", "Built-in Physics", ["index_add_ + offset batch", "Node equivariance: 0.00e+00", "Readout invariance: 1.12e-08"], CORAL),
                ("03 · ARCHITECTURES", "Bonds & Attention", ["GCN (no bond): 1.089 RMSE", "MPNN/GAT: 1.048 / 1.042", "GAT highlights polar/bridge"], NAVY),
                ("04 · PITFALLS", "Readout & Depth", ["Sum readout tracks size", "Mean readout drops scale", "L = 3–5 + residual avoids collapse"], CORAL),
            ],
            "NEXT LECTURE · 10b",
            "10b_chemprop.ipynb — Directed Message Passing (D-MPNN), 10-Module Leaderboard & Halicin Discovery",
            "PRACTICE",
            "Complete Exercises 10a-1 to 10a-4 (BTBT graph, L=1 vs L=5, mean readout, GAT softmax check) before 10b.",
            "本节我们亲手从零构建了纯 PyTorch 分子图神经网络，掌握了稀疏批处理、置换对称性、边特征价值与过平滑诊断。下一节 10b 我们将学习工业界最常用的 Chemprop 有向消息传递架构，并在同一测试集上完成十讲模型总决算！",
            15, total
        ),
    ]

    html_text = render_deck_html(
        "10a · Graph Neural Networks for Molecules — AI for Materials Science",
        "Slide Overview · 10a Graph Neural Networks",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
