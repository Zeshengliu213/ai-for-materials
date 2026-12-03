#!/usr/bin/env python3
"""Build 10b · Chemprop & Directed Message Passing (D-MPNN) HTML Slide Deck (oe-course-slides style)."""
import sys
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    rdkit_svg_group, code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · D-MPNN Mechanism"),
    (2, "02 · Chemprop CLI"),
    (3, "03 · Course Leaderboard"),
    (4, "04 · OSCs & Halicin"),
]


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


# ── BESPOKE VECTOR FIGURES FOR 10B ───────────────────────────────────────────

def fig_04_dmpnn_tottering() -> str:
    b = []
    # Top Left: Undirected MPNN Tottering
    b.append(svg_card(12, 8, 340, 224, "Undirected MPNN (10a): Tottering",
                      "Atom states bounce i → j → i back and forth", CORAL))
    b.append(f'<circle cx="98" cy="128" r="22" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.5"/>')
    b.append(f'<text x="98" y="133" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{CORAL}">i</text>')
    b.append(f'<circle cx="244" cy="128" r="22" fill="{WHITE}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<text x="244" y="133" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">j</text>')
    # Curved echo loop i->j and j->i
    b.append(f'<path d="M 122 114 Q 171 86 220 114" fill="none" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<path d="M 220 142 Q 171 170 122 142" fill="none" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="171" y="82" text-anchor="middle" font-size="10.5" fill="{CORAL}">1. i → j</text>')
    b.append(f'<text x="171" y="182" text-anchor="middle" font-size="10.5" fill="{CORAL}">2. j → i (echo!)</text>')
    b.append(f'<rect x="34" y="192" width="296" height="28" rx="6" fill="{CORAL_TINT}" fill-opacity="0.55" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="182" y="210" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">Thiophene Tr(A²) = 10 echoes</text>')

    # Top Right: Directed D-MPNN (Chemprop)
    b.append(svg_card(368, 8, 340, 224, "Directed D-MPNN (Chemprop)",
                      "Hidden states live on directed bonds h_{v→w}", NAVY))
    # k -> i -> j excluding j -> i
    b.append(f'<circle cx="404" cy="128" r="17" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="404" y="132" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">k</text>')
    b.append(f'<circle cx="478" cy="128" r="17" fill="{NAVY_TINT}" stroke="{NAVY}" stroke-width="1.5"/>')
    b.append(f'<text x="478" y="132" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">i</text>')
    b.append(f'<circle cx="552" cy="128" r="17" fill="{WHITE}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<text x="552" y="132" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">j</text>')
    b.append(f'<line x1="422" y1="128" x2="457" y2="128" stroke="{NAVY}" stroke-width="1.9" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="496" y1="128" x2="531" y2="128" stroke="{NAVY}" stroke-width="1.9" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="534" y1="146" x2="496" y2="146" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    b.append(f'<text x="515" y="162" text-anchor="middle" font-size="10" fill="{CORAL}">j→i blocked ✗</text>')
    b.append(rdkit_svg_group("c1ccsc1", 576, 74, 118, 96, bond_len=17, stroke_color=NAVY))
    b.append(f'<rect x="390" y="192" width="296" height="28" rx="6" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="538" y="210" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{NAVY}">Thiophene Tr(B²) = 0 (no echo!)</text>')

    # Bottom Card: 3-Row Architectural Comparison
    b.append(svg_card(12, 246, 696, 210, "Architectural Shift: Atom-Based (10a) vs. Directed Bond-Based (10b)",
                      None, NAVY))
    b.append(f'<text x="36" y="308" font-size="11.5" fill="{MUTED}">Dimension</text>')
    b.append(f'<text x="176" y="308" font-size="11.5" fill="{CORAL}">Undirected MPNN (10a)</text>')
    b.append(f'<text x="408" y="308" font-size="11.5" fill="{NAVY}">Chemprop D-MPNN (10b)</text>')
    b.append(f'<line x1="30" y1="316" x2="688" y2="316" stroke="{BORDER}" stroke-width="1"/>')

    cmp_rows = [
        ("Hidden state", "h_v on atoms (N nodes)", "h_{v→w} on directed bonds (2E edges)"),
        ("Message update", "All neighbors j ∈ N(i)", "k ∈ N(v) \\ {w} (excludes reverse!)"),
        ("Atom readout", "Directly pool h_v", "Sum incoming h_{k→v}, then pool"),
    ]
    for i, (dim, m1, m2) in enumerate(cmp_rows):
        y = 346 + i * 38
        b.append(f'<rect x="30" y="{y-18}" width="658" height="28" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="0.9"/>')
        b.append(f'<text x="44" y="{y}" font-size="11.5" fill="{INK}">{dim}</text>')
        b.append(f'<text x="176" y="{y}" font-size="10.5" font-family="Consolas, monospace" fill="{CORAL}">{m1}</text>')
        b.append(f'<text x="408" y="{y}" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{m2}</text>')
    return svg_wrap("\n".join(b))


def fig_06_splits_lock() -> str:
    b = []
    # Top Card: Exact Split Alignment Pipeline
    b.append(svg_card(12, 8, 696, 224, "Fair Benchmarking Protocol: --splits-file Locking",
                      "Every module from 02a through 10b evaluates on the exact same 1,896 test molecules", NAVY))

    nodes = [
        (28,  "solubility.csv", "9,482 raw rows", BORDER, INK),
        (194, "RDKit Filter",   "9,480 valid SMILES", NAVY, NAVY),
        (360, "seed=42 Split",  "6825 / 759 / 1896", CORAL, CORAL),
        (526, "splits.json",    "Locked via --splits-file", NAVY, NAVY),
    ]
    for i, (nx, t1, t2, col, tcol) in enumerate(nodes):
        b.append(f'<rect x="{nx}" y="86" width="142" height="68" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{nx+71}" y="114" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{tcol}">{t1}</text>')
        b.append(f'<text x="{nx+71}" y="136" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t2}</text>')
        if i < 3:
            acol = MUTED if col == BORDER else col
            mid = "aCoral" if acol == CORAL else ("aSlate" if acol == MUTED else "aNavy")
            b.append(f'<line x1="{nx+144}" y1="120" x2="{nx+162}" y2="120" stroke="{acol}" stroke-width="1.5" marker-end="url(#{mid})"/>')

    # Module badges fed by splits.json
    mods = ["02a Ridge", "02c RF", "05a CountFP", "07a MLP", "10a MPNN/GAT", "10b D-MPNN"]
    for i, m in enumerate(mods):
        mx = 34 + i * 110
        col = CORAL if "10b" in m else NAVY
        b.append(f'<rect x="{mx}" y="182" width="98" height="28" rx="6" fill="{NAVY_TINT if col==NAVY else CORAL_TINT}" fill-opacity="0.48" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="{mx+49}" y="200" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{col}">{m}</text>')

    # Bottom Card: Why Random Re-Splitting Fails
    b.append(svg_card(12, 246, 696, 210, "Why Default Random Splitting Invalidates Comparisons",
                      None, CORAL))
    b.append(f'<rect x="30" y="304" width="318" height="134" rx="8" fill="{CORAL_TINT}" fill-opacity="0.38" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="330" text-anchor="middle" font-size="12.5" fill="{CORAL}">✗ Chemprop Default (data-seed=0)</text>')
    b.append(f'<text x="189" y="356" text-anchor="middle" font-size="11.5" fill="{INK}">Generates a brand-new 80/10/10 split</text>')
    b.append(f'<text x="189" y="378" text-anchor="middle" font-size="11.5" fill="{INK}">Different test molecules from 02a–10a</text>')
    b.append(f'<text x="189" y="410" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{CORAL}">Apples vs. oranges (uncomparable!)</text>')

    b.append(f'<rect x="372" y="304" width="316" height="134" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="530" y="330" text-anchor="middle" font-size="12.5" fill="{NAVY}">✓ Explicit --splits-file splits.json</text>')
    b.append(f'<text x="530" y="356" text-anchor="middle" font-size="11.5" fill="{INK}">Pins exact [train, val, test] indices</text>')
    b.append(f'<text x="530" y="378" text-anchor="middle" font-size="11.5" fill="{INK}">Zero data leakage across all 10 modules</text>')
    b.append(f'<text x="530" y="410" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">True apples-to-apples leaderboard</text>')
    return svg_wrap("\n".join(b))


def fig_07_cli_config() -> str:
    b = []
    # Left Card: Training LR Schedule & Artifacts
    b.append(svg_card(12, 8, 340, 448, "Chemprop v2.2 Training Schedule",
                      "2-epoch linear warmup → cosine/linear decay", NAVY))

    # Plot Noam/Linear Warmup + Decay LR curve over 30 epochs
    ox, oy, pw, ph = 64, 240, 260, 144
    def px(ep): return ox + (ep / 30.0) * pw
    def py(lr): return oy - (lr / 1.15e-3) * ph
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for ep in [0, 2, 10, 20, 30]:
        b.append(f'<text x="{px(ep):.1f}" y="{oy+16}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{ep}</text>')
    b.append(f'<text x="{ox-6}" y="{py(1e-4)+3:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">1e-4</text>')
    b.append(f'<text x="{ox-6}" y="{py(1e-3)+3:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{NAVY}">1e-3</text>')

    eps = np.linspace(0, 30, 61)
    lrs = np.where(eps <= 2.0,
                   1e-4 + (1e-3 - 1e-4) * (eps / 2.0),
                   1e-3 * (0.1 ** ((eps - 2.0) / 28.0)))
    xs = [px(e) for e in eps]
    ys = [py(v) for v in lrs]
    area = pts_to_path(xs, ys) + f" L {xs[-1]:.1f},{oy} L {xs[0]:.1f},{oy} Z"
    b.append(f'<path d="{area}" fill="url(#gNavy)"/>')
    b.append(f'<path d="{pts_to_path(xs, ys)}" fill="none" stroke="{NAVY}" stroke-width="2.2"/>')
    b.append(f'<circle cx="{px(2):.1f}" cy="{py(1e-3):.1f}" r="4" fill="{CORAL}"/>')
    b.append(f'<text x="{px(2)+10:.1f}" y="{py(1e-3)+2:.1f}" font-size="10" fill="{CORAL}">warmup peak (ep 2)</text>')
    b.append(f'<text x="{ox+pw/2}" y="{oy+34}" text-anchor="middle" font-size="11" fill="{INK}">Training Epoch (0..30)</text>')

    # Output artifacts
    arts = [
        ("best.pt", "Lowest validation RMSE checkpoint", NAVY),
        ("config.toml", "Full hyperparameter provenance", CORAL),
        ("test_predictions.csv", "Held-out test predictions", NAVY),
    ]
    for i, (fn, desc, col) in enumerate(arts):
        y = 296 + i * 48
        b.append(f'<rect x="30" y="{y}" width="304" height="38" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.1"/>')
        b.append(f'<text x="44" y="{y+23}" font-size="11.5" font-family="Consolas, monospace" fill="{col}">{fn}</text>')
        b.append(f'<text x="320" y="{y+23}" text-anchor="end" font-size="10.5" fill="{MUTED}">{desc}</text>')

    # Right Card: Key Defaults & Test Metrics
    b.append(svg_card(368, 8, 340, 448, "config.toml Defaults & Metrics",
                      "Logged automatically by Chemprop v2.2.3", CORAL))
    kv = [
        ("depth", "[3]  (3 bond hops)"),
        ("message-hidden-dim", "[300]"),
        ("aggregation", "norm (÷ 100)"),
        ("activation", "RELU"),
        ("batch-size", "64"),
        ("epochs / seed", "30  /  pytorch-seed=0"),
        ("multi-hot-atom", "V2 featurizer"),
    ]
    for i, (k, v) in enumerate(kv):
        y = 80 + i * 36
        b.append(f'<rect x="386" y="{y}" width="304" height="28" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="0.9"/>')
        b.append(f'<text x="398" y="{y+18}" font-size="11" font-family="Consolas, monospace" fill="{INK}">{k}</text>')
        b.append(f'<text x="678" y="{y+18}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">{v}</text>')

    b.append(f'<rect x="386" y="344" width="304" height="96" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="538" y="368" text-anchor="middle" font-size="12" fill="{CORAL}">Held-Out Test Metrics (N = 1,896)</text>')
    b.append(f'<text x="538" y="394" text-anchor="middle" font-size="13" font-family="Consolas, monospace" fill="{INK}">test/rmse = 1.047 logS</text>')
    b.append(f'<text x="538" y="416" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{NAVY}">mae = 0.709  |  R² = 0.813</text>')
    return svg_wrap("\n".join(b))


def fig_08_parity() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "Chemprop Test Parity Plot (N = 1,896 Held-Out Molecules)",
                      "RMSE = 1.05 logS · MAE = 0.71 logS · R² = 0.81 (matching 10a's custom GNN)", NAVY))

    ox, oy, pw, ph = 112, 386, 326, 294
    def px(v): return ox + ((v + 12.5) / 15.0) * pw
    def py(v): return oy - ((v + 12.5) / 15.0) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for t in [-12, -8, -4, 0, 2]:
        xt, yt = px(t), py(t)
        b.append(f'<line x1="{xt:.1f}" y1="{oy-ph}" x2="{xt:.1f}" y2="{oy}" stroke="{BORDER}" stroke-width="0.6" stroke-dasharray="3 3"/>')
        b.append(f'<line x1="{ox}" y1="{yt:.1f}" x2="{ox+pw}" y2="{yt:.1f}" stroke="{BORDER}" stroke-width="0.6" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{xt:.1f}" y="{oy+18}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{t}</text>')
        b.append(f'<text x="{ox-8}" y="{yt+4:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{t}</text>')

    # Representative AqSolDB parity cloud (R2 ~ 0.81, RMSE ~ 1.05)
    rng = np.random.default_rng(10)
    y_true = rng.normal(-2.88, 2.30, 260).clip(-11.5, 1.8)
    y_pred = (0.83 * y_true - 0.48 + rng.normal(0, 0.96, 260)).clip(-11.8, 2.0)
    for yt, yp in zip(y_true, y_pred):
        b.append(f'<circle cx="{px(yt):.1f}" cy="{py(yp):.1f}" r="2.4" fill="{NAVY}" fill-opacity="0.45"/>')

    # y = x diagonal & +/- 1 corridor
    b.append(f'<line x1="{px(-12):.1f}" y1="{py(-12):.1f}" x2="{px(2):.1f}" y2="{py(2):.1f}" stroke="{CORAL}" stroke-width="2.0" stroke-dasharray="5 3"/>')
    b.append(f'<line x1="{px(-11):.1f}" y1="{py(-12):.1f}" x2="{px(2):.1f}" y2="{py(1):.1f}" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="2 3"/>')
    b.append(f'<line x1="{px(-12):.1f}" y1="{py(-11):.1f}" x2="{px(1):.1f}" y2="{py(2):.1f}" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="2 3"/>')

    b.append(f'<text x="{ox+pw/2}" y="{oy+38}" text-anchor="middle" font-size="11.5" fill="{INK}">Measured logS (log mol/L)</text>')
    b.append(f'<text x="58" y="{oy-ph/2}" text-anchor="middle" font-size="11.5" fill="{INK}" transform="rotate(-90 58 {oy-ph/2})">Predicted logS</text>')

    # Right summary callout cards
    b.append(f'<rect x="466" y="102" width="218" height="132" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="575" y="130" text-anchor="middle" font-size="13" fill="{NAVY}">Chemprop v2.2 Parity</text>')
    b.append(f'<line x1="484" y1="140" x2="666" y2="140" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="575" y="166" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{INK}">RMSE = 1.05 logS</text>')
    b.append(f'<text x="575" y="190" text-anchor="middle" font-size="13.5" font-family="Consolas, monospace" fill="{NAVY}">R²   = 0.81</text>')
    b.append(f'<text x="575" y="214" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{MUTED}">MAE  = 0.71 logS</text>')

    b.append(f'<rect x="466" y="254" width="218" height="132" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="575" y="282" text-anchor="middle" font-size="12.5" fill="{CORAL}">Production Advantages</text>')
    b.append(f'<line x1="484" y1="292" x2="666" y2="292" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="484" y="316" font-size="11.5" fill="{INK}">· Row-aligned SMILES inference</text>')
    b.append(f'<text x="484" y="338" font-size="11.5" fill="{INK}">· Auto target scaling &amp; LR decay</text>')
    b.append(f'<text x="484" y="360" font-size="11.5" fill="{INK}">· Ensemble / RDKit concat ready</text>')
    return svg_wrap("\n".join(b))


def fig_10_leaderboard() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 448, "10-Module Grand Leaderboard on AqSolDB (1,896 Test Molecules)",
                      "Every model from Module 02a through 10b evaluated on the identical split", NAVY))

    models = [
        ("Dummy Mean (02a)",      "—",                2.42, MUTED),
        ("Linear / Ridge (02a)",  "17 RDKit desc",    1.64, MUTED),
        ("kNN / RBF-SVR (02b)",   "17 RDKit desc",    1.24, NAVY_MID),
        ("RF / XGBoost (02c)",    "17 RDKit desc",    1.17, NAVY_MID),
        ("Feedforward MLP (07a)", "17 RDKit desc",    1.17, NAVY_MID),
        ("RF + Count FP (05a)",   "Desc + Morgan FP", 1.11, NAVY),
        ("Hand MPNN / GAT (10a)", "2D Mol Graph",     1.04, CORAL),
        ("Chemprop D-MPNN (10b)", "Directed Bonds",   1.05, CORAL),
    ]
    ox, pw = 212, 412
    def bx(v): return (v / 2.65) * pw

    # Experimental noise floor (~0.52 logS from 01d)
    x_floor = ox + bx(0.52)
    b.append(f'<rect x="{ox}" y="76" width="{bx(0.52):.1f}" height="328" fill="{CORAL_TINT}" fill-opacity="0.45"/>')
    b.append(f'<line x1="{x_floor:.1f}" y1="76" x2="{x_floor:.1f}" y2="404" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{x_floor+4:.1f}" y="92" font-size="10.5" fill="{CORAL}">Exp. Noise Floor (~0.52 logS)</text>')

    for i, (nm, inp, rmse, col) in enumerate(models):
        y = 104 + i * 38
        w = bx(rmse)
        b.append(f'<text x="{ox-10}" y="{y+16}" text-anchor="end" font-size="11.5" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="{ox}" y="{y+2}" width="{w:.1f}" height="22" rx="4" fill="{col}" fill-opacity="0.82"/>')
        if w > 125:
            b.append(f'<text x="{ox+8}" y="{y+17}" font-size="10" fill="{WHITE}">{inp}</text>')
        b.append(f'<text x="{ox+w+8:.1f}" y="{y+17}" font-size="12" font-family="Consolas, monospace" fill="{col}">{rmse:.2f}</text>')

    b.append(f'<text x="360" y="434" text-anchor="middle" font-size="11.5" fill="{MUTED}">Test RMSE (logS) ↓ · Graph models break the 1.11 descriptor ceiling without manual features</text>')
    return svg_wrap("\n".join(b))


def fig_12_osc_domain() -> str:
    b = []
    # Left Card: 8 OSC Predictions
    b.append(svg_card(12, 8, 392, 448, "Chemprop Predictions on 8 Organic Semiconductors",
                      "Predicted logS (NAVY) vs. AqSolDB measured (CORAL dots)", NAVY))

    oscs = [
        ("thiophene",        -1.43, -1.45),
        ("EDOT",             -1.94, None),
        ("carbazole",        -4.46, -5.21),
        ("triphenylamine",   -4.52, None),
        ("3-hexylthiophene", -4.93, None),
        ("BTBT",             -6.35, None),
        ("pentacene",        -7.42, None),
        ("C8-BTBT",          -7.49, None),
    ]
    ox, pw = 148, 210
    def bx(v): return (abs(v) / 8.5) * pw

    for i, (nm, pred, meas) in enumerate(oscs):
        y = 86 + i * 42
        w = bx(pred)
        col = CORAL if "BTBT" in nm or "pentacene" in nm else NAVY
        b.append(f'<text x="{ox-8}" y="{y+15}" text-anchor="end" font-size="11" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="{ox}" y="{y+2}" width="{w:.1f}" height="18" rx="4" fill="{col}" fill-opacity="0.78"/>')
        if meas is not None:
            xm = ox + bx(meas)
            if abs(xm - (ox + w + 20)) < 28:
                if w >= 50:
                    b.append(f'<text x="{ox+w-6:.1f}" y="{y+15}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{WHITE}">{pred:.2f}</text>')
                else:
                    b.append(f'<text x="{max(ox+w+6, xm+8):.1f}" y="{y+15}" font-size="11" font-family="Consolas, monospace" fill="{col}">{pred:.2f}</text>')
            else:
                b.append(f'<text x="{ox+w+6:.1f}" y="{y+15}" font-size="11" font-family="Consolas, monospace" fill="{col}">{pred:.2f}</text>')
            b.append(f'<circle cx="{xm:.1f}" cy="{y+11}" r="4" fill="{WHITE}" stroke="{CORAL}" stroke-width="2"/>')
            b.append(f'<text x="{xm+7:.1f}" y="{y+28}" font-size="9.5" font-family="Consolas, monospace" fill="{CORAL}">meas {meas:.2f}</text>')
        else:
            b.append(f'<text x="{ox+w+6:.1f}" y="{y+15}" font-size="11" font-family="Consolas, monospace" fill="{col}">{pred:.2f}</text>')

    b.append(f'<text x="208" y="438" text-anchor="middle" font-size="10.5" fill="{MUTED}">Side chains drop solubility: BTBT (-6.35) → C8-BTBT (-7.49)</text>')

    # Right Card: BTBT vs C8-BTBT Structures & Domain Warning
    b.append(svg_card(418, 8, 290, 448, "Side-Chain Drop & Domain Alert",
                      "Sparse long-chain fused rings in water data", CORAL))

    b.append(f'<text x="563" y="84" text-anchor="middle" font-size="11.5" fill="{NAVY}">BTBT Core (pred: −6.35)</text>')
    b.append(rdkit_svg_group("c1ccc2c(c1)sc1c3ccccc3sc21", 456, 88, 214, 92, bond_len=16, stroke_color=NAVY))

    b.append(f'<line x1="563" y1="184" x2="563" y2="210" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="563" y="226" text-anchor="middle" font-size="11.5" fill="{CORAL}">C8-BTBT (pred: −7.49 ≈ 3×10⁻⁸ M)</text>')
    b.append(rdkit_svg_group("CCCCCCCCc1ccc2c(c1)sc1c3ccc(CCCCCCCC)cc3sc21", 430, 230, 266, 98, bond_len=12, stroke_color=CORAL))

    b.append(f'<rect x="434" y="340" width="258" height="100" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="563" y="362" text-anchor="middle" font-size="12" fill="{CORAL}">Applicability Domain Warning</text>')
    b.append(f'<text x="563" y="384" text-anchor="middle" font-size="10.5" fill="{INK}">AqSolDB has very few C8-alkyl fused</text>')
    b.append(f'<text x="563" y="402" text-anchor="middle" font-size="10.5" fill="{INK}">rings; −7.49 is qualitatively right</text>')
    b.append(f'<text x="563" y="420" text-anchor="middle" font-size="10.5" fill="{MUTED}">but quantitatively extrapolated!</text>')
    return svg_wrap("\n".join(b))


def fig_13_halicin_funnel() -> str:
    b = []
    # Left Card: 5-Stage Halicin Funnel Mapped to Course Modules
    b.append(svg_card(12, 8, 368, 448, "Cell 2020 Halicin Discovery Funnel",
                      "Stokes et al. — Course modules 01–10b in action", NAVY))

    stages = [
        ("1 · Train D-MPNN + 200 RDKit Desc", "2,335 wet-lab E. coli compounds (01, 02d, 10b)", 320, NAVY),
        ("2 · Train 20-Model Ensemble",      "6,111 Drug Repurposing Hub screen (04b)", 280, NAVY),
        ("3 · Screen 107,349,233 ZINC15",    "107M virtual molecules → top scores", 240, NAVY_MID),
        ("4 · Filter Novelty &amp; Toxicity", "Tanimoto ≤ 0.40 → 23 candidates (05a)", 200, CORAL),
        ("5 · Wet-Lab Validation: Halicin",  "1 broad-spectrum antibiotic hit!", 168, CORAL),
    ]
    for i, (t1, t2, w, col) in enumerate(stages):
        y = 76 + i * 74
        x = 196 - w / 2
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{w}" height="52" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="196" y="{y+21}" text-anchor="middle" font-size="11.5" fill="{col}">{t1}</text>')
        b.append(f'<text x="196" y="{y+40}" text-anchor="middle" font-size="10" fill="{MUTED}">{t2}</text>')
        if i < 4:
            mid = "aCoral" if col == CORAL else "aNavy"
            b.append(f'<line x1="196" y1="{y+52}" x2="196" y2="{y+72}" stroke="{col}" stroke-width="1.4" marker-end="url(#{mid})"/>')

    # Right Card: Halicin vs Ciprofloxacin & Tanimoto Proof
    b.append(svg_card(394, 8, 314, 448, "Scaffold Hopping Proof (Tanimoto)",
                      "Completely distinct core from known antibiotics", CORAL))

    b.append(f'<text x="551" y="82" text-anchor="middle" font-size="12" fill="{CORAL}">Halicin (MW 261.3, TPSA 107.8)</text>')
    b.append(rdkit_svg_group("Nc1nnc(Sc2ncc([N+](=O)[O-])s2)s1", 434, 86, 234, 96, bond_len=17, stroke_color=CORAL))

    b.append(f'<text x="551" y="198" text-anchor="middle" font-size="11.5" fill="{NAVY}">vs. Ciprofloxacin (Quinolone, 0.053)</text>')
    b.append(rdkit_svg_group("O=C(O)c1cn(C2CC2)c2cc(N3CCNCC3)c(F)cc2c1=O", 434, 202, 234, 96, bond_len=15, stroke_color=NAVY))

    sims = [
        ("Ciprofloxacin", 0.053),
        ("Ampicillin",    0.099),
        ("Chloramphen.",  0.131),
        ("Metronidazole", 0.212),
    ]
    ox, pw = 516, 134
    for i, (nm, tv) in enumerate(sims):
        y = 316 + i * 32
        w = (tv / 0.40) * pw
        b.append(f'<text x="{ox-8}" y="{y+14}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{nm}</text>')
        b.append(f'<rect x="{ox}" y="{y+3}" width="{w:.1f}" height="15" rx="3" fill="{NAVY}" fill-opacity="0.78"/>')
        b.append(f'<text x="{ox+w+6:.1f}" y="{y+14}" font-size="10.5" font-family="Consolas, monospace" fill="{NAVY}">{tv:.3f}</text>')
    b.append(f'<text x="551" y="444" text-anchor="middle" font-size="10" fill="{MUTED}">All Tanimoto &lt; 0.22 → genuine novel scaffold!</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 10B",
            "Chemprop & Directed Message Passing (D-MPNN)",
            "Production Molecular GNNs, 10-Module Course Leaderboard & the Halicin Discovery",
            "Companion Notebook: 10b_chemprop.ipynb",
            "欢迎来到第 10 章第二节 10b《Chemprop 有向消息传递与科研实战》。我们从 10a 的手写无向图网络跨入 MIT 开发的工业级工具 Chemprop 2.x，消除消息折返震荡，并在同一测试集上完成第 02 到 10 讲的全课程模型总决算。",
            total
        ),
        roadmap_slide(
            "Lecture 10b Roadmap: D-MPNN to Antibiotic Discovery",
            [
                ("PART 01", "D-MPNN Mechanism", ["Undirected tottering", "Directed bond states", "Exclude reverse j→i", "Tr(A²)=10 vs Tr(B²)=0"], NAVY),
                ("PART 02", "Chemprop CLI", ["Lock splits (--splits-file)", "1-line chemprop train", "config.toml provenance", "chemprop predict parity"], CORAL),
                ("PART 03", "Course Leaderboard", ["8 models (02a–10b)", "1,896 identical test mols", "Graph wins (1.04–1.05)", "Label noise floor (~0.52)"], NAVY),
                ("PART 04", "OSCs & Halicin", ["8 organic semiconductors", "C8-BTBT domain warning", "107M ZINC15 funnel", "Halicin Tanimoto proof"], CORAL),
            ],
            "GOAL",
            "Eliminate undirected tottering with directed bond messages and benchmark all course models fairly on 1,896 molecules.",
            "10b 节分为四大板块：先用非回溯矩阵定量证明有向消息传递如何消灭来回震荡；再掌握 Chemprop v2.2 的标准命令行工作流与 splits-file 锁死测试集方法；随后揭晓横跨十讲的八大模型总榜单；最后回到有机半导体与抗生素 Halicin 发现实战。",
            2, total
        ),
        section_divider_slide(
            1, "PART 01", "Why Directed Message Passing (D-MPNN)?",
            "Moving hidden states from atoms to directed bonds to stop tottering",
            "Tottering echoes · h_{v→w} · excluding reverse edge w→v · non-backtracking matrix B",
            PARTS,
            "第一部分直击 10a 无向消息传递的一个隐蔽数学缺陷：消息在相邻两个原子间反复原路弹跳，浪费感受野并引发震荡。",
            3, total
        ),
        split_slide(
            "Eliminating Tottering: Undirected MPNN vs. D-MPNN",
            fig_04_dmpnn_tottering(),
            code_panel(
                "10b · Non-Backtracking Verification",
                """mol_t = Chem.MolFromSmiles("c1ccsc1")
A = Chem.GetAdjacencyMatrix(mol_t).astype(int)

# B: (u->v)->(w->x) only if v==w and u!=x
for e1, (u, v) in enumerate(dir_edges):
    for e2, (w, x) in enumerate(dir_edges):
        if v == w and u != x:
            B_dir[e1, e2] = 1
print("Tr(A^2) =", np.trace(A @ A))
print("Tr(B^2) =", np.trace(B_dir @ B_dir))""",
                """Tr(A^2) = 10  (10 i->j->i backtracking echoes!)
Tr(B^2) = 0   (zero backtracking, pure exploration!)""",
                badge="CELL 07", accent=NAVY, font_size=12.0
            ),
            "NO BACKTRACKING",
            "Storing states on directed bonds h_{i→j} and excluding the reverse edge j→i guarantees every hop explores new chemistry.",
            "Chemprop 的核心绝招在于：把隐藏状态从“原子”搬到“有向化学键”上。更新从 i 指向 j 的消息时，只汇集来自其他邻居 k 指向 i 的信息，明确剔除反方向 j 指向 i 的那条边。在噻吩环上算一下转移矩阵平方的迹，无向图有 10 条回声路径，有向图精确为 0！",
            4, total
        ),
        section_divider_slide(
            2, "PART 02", "Reproducible Chemprop v2.2 CLI Pipeline",
            "Exact split alignment (--splits-file), training, config.toml, and prediction",
            "solubility_clean.csv · splits.json · chemprop train · config.toml · chemprop predict",
            PARTS,
            "第二部分展示科研工程化的 Chemprop v2.2 标准工作流：只需两行命令就能完成训练与预测，并用 splits.json 和 config.toml 实现百分百可复现。",
            5, total
        ),
        split_slide(
            "Locking Identical Test Splits with --splits-file",
            fig_06_splits_lock(),
            code_panel(
                "10b · Exporting Clean Data & Exact Split",
                """# Filter 2 invalid SMILES -> 9,480 molecules
valid = df["SMILES"].apply(Chem.MolFromSmiles)
df = df[valid.notna()].reset_index(drop=True)
df[["SMILES", "Solubility"]].to_csv(
    "chemprop_data/solubility_clean.csv",
    index=False,
)
# Same random_state=42 split as 02a–10a
idx_trv, idx_te = train_test_split(
    np.arange(len(df)), test_size=0.2,
    random_state=42,
)
idx_tr, idx_va = train_test_split(
    idx_trv, test_size=0.1, random_state=42
)""",
                """9480 molecules written to solubility_clean.csv
train: 6825  |  val: 759  |  test: 1896 -> splits.json""",
                badge="CELL 10–12", accent=CORAL, font_size=12.0
            ),
            "FAIR BENCHMARKING",
            "Never compare models across different random splits—--splits-file locks the exact 1,896 held-out molecules from Module 02a.",
            "科研对比打榜的头号铁律是“绝对不能在两套不同测试集上比分数”。如果不传 splits-file，Chemprop 会按自己的种子重新切分数据。所以我们把从 02a 到 10a 一脉相承的 6825、759、1896 索引号导出成 splits.json 严格锁死。",
            6, total
        ),
        split_slide(
            "One-Command Training & config.toml Reproducibility",
            fig_07_cli_config(),
            code_panel(
                "10b · Chemprop Train CLI & Outputs",
                r"""chemprop train \
  -i chemprop_data/solubility_clean.csv \
  -s SMILES --target-columns Solubility \
  --task-type regression \
  --splits-file chemprop_data/splits.json \
  --epochs 30 --pytorch-seed 0 \
  --metrics rmse mae r2 \
  -o chemprop_runs/solubility""",
                """test/rmse: 1.0469 | test/mae: 0.7087 | test/r2: 0.8126
Saved: config.toml, model_0/best.pt, test_predictions.csv""",
                badge="CELL 15–19", accent=NAVY, font_size=12.0
            ),
            "AUTO-ARCHIVING",
            "Chemprop v2 automatically logs every default hyperparameter into config.toml and checkpoints best.pt on validation loss.",
            "只需要一行终端命令 chemprop train，它就会自动完成 300 维隐层 D-MPNN 构建、前 2 轮学习率预热到 1e-3 再衰减、验证集早停保存 best.pt，并把包括隐式默认参数在内的全部配置写进 config.toml，写论文写方法部分时直接照抄即可。",
            7, total
        ),
        split_slide(
            "chemprop predict: Test Set Parity & Performance",
            fig_08_parity(),
            code_panel(
                "10b · Out-of-Sample Prediction",
                r"""chemprop predict \
  -i chemprop_data/test_smiles.csv -s SMILES \
  --model-paths chemprop_runs/sol/best.pt \
  -o chemprop_runs/sol/test_pred.csv

# Evaluate against held-out ground truth
rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
ss_res = np.sum((y_true - y_pred) ** 2)
ss_tot = np.sum((y_true - y_true.mean()) ** 2)
r2 = 1.0 - ss_res / ss_tot""",
                """chemprop test RMSE = 1.05,  R^2 = 0.81
(Matches 10a custom PyTorch MPNN/GAT ~1.04–1.06)""",
                badge="CELL 21–24", accent=NAVY, font_size=12.0
            ),
            "PRODUCTION INFERENCE",
            "chemprop predict scores any clean SMILES CSV in row order using best.pt—matching 10a's custom PyTorch GNN.",
            "部署推理同样只需要一行 chemprop predict：输入任意包含 SMILES 列的 CSV 表格，模型加载 best.pt 后按原行序输出预测的 logS。在 1,896 个未见测试分子上，测试 RMSE 达到 1.05、决定系数 R² 为 0.81，与 10a 手写图网络高度一致。",
            8, total
        ),
        section_divider_slide(
            3, "PART 03", "10-Module Course Leaderboard",
            "Apples-to-apples showdown from Dummy baseline (02a) to Chemprop (10b)",
            "Dummy 2.42 · Ridge 1.64 · kNN/SVR 1.24 · RF/MLP 1.17 · RF+FP 1.11 · GNNs 1.04–1.05",
            PARTS,
            "第三部分迎来了全课程最震撼的同台大决算：把从第 2 讲到第 10 讲的八种经典机器学习与深度学习方法，全部放在这 1,896 个分子上统一算账。",
            9, total
        ),
        split_slide(
            "Grand Leaderboard: 02a Baseline to 10b D-MPNN",
            fig_10_leaderboard(),
            code_panel(
                "10b · Full-Course AqSolDB Benchmark",
                """# Same 1,896 test mols across Modules 02–10:
results = pd.DataFrame([
    ("Dummy Mean (02a)",      "—",         2.42),
    ("Linear / Ridge (02a)",  "17 RDKit",  1.64),
    ("kNN / RBF-SVR (02b)",   "17 RDKit",  1.24),
    ("RF / XGB / MLP (02/07)","17 RDKit",  1.17),
    ("RF + Count FP (05a)",   "Desc + FP", 1.11),
    ("Hand MPNN / GAT (10a)", "Mol Graph", 1.04),
    ("Chemprop D-MPNN (10b)", "Dir Bonds", 1.05),
])""",
                """Graph models reach 1.04–1.05 without manual feature tuning.
Experimental label RMS noise floor ≈ 0.52 logS (Mod 01)!""",
                badge="CELL 26", accent=NAVY, font_size=12.0
            ),
            "DIMINISHING RETURNS",
            "GNNs win (1.04–1.05) without manual descriptors, yet experimental logS noise (~0.52) caps how low any model can go.",
            "看这张横跨十讲的总榜单：在只用 17 个人工描述符时，无论换树模型还是 MLP，误差都卡死在 1.17；加入计数摩根指纹后降到 1.11；而无需人工设计特征的图神经网络直接突破到 1.04 到 1.05。但也要清醒看到：受限于数据库约 0.52 的实验测量噪声天花板，没有模型能降到零。",
            10, total
        ),
        section_divider_slide(
            4, "PART 04", "Organic Semiconductors & Halicin",
            "Domain boundaries on π-conjugated molecules and Cell 2020 scaffold hopping",
            "8 organic semiconductors · BTBT vs C8-BTBT · ZINC15 107M screen · Halicin Tanimoto",
            PARTS,
            "第四部分把模型带回材料与药物发现最前沿：先检验有机半导体溶解度预测的适用域边界，再完整复盘 Cell 2020 封面成果 Halicin 是如何融合全课程技术发现全新抗生素的。",
            11, total
        ),
        split_slide(
            "Organic Semiconductor Predictions & Domain Limits",
            fig_12_osc_domain(),
            code_panel(
                "10b · Screening 8 Organic Semiconductors",
                r"""chemprop predict -i chemprop_data/osc.csv \
  -s SMILES --model-paths best.pt \
  -o chemprop_data/osc_predictions.csv""",
                """name              predicted logS   measured logS
thiophene               -1.43          -1.45
EDOT                    -1.94            NaN
3-hexylthiophene        -4.93            NaN
carbazole               -4.46          -5.21
triphenylamine          -4.52            NaN
pentacene               -7.42            NaN
BTBT                    -6.35            NaN
C8-BTBT                 -7.49            NaN""",
                badge="CELL 28–29", accent=CORAL, font_size=12.0
            ),
            "APPLICABILITY DOMAIN",
            "Alkyl chains lower aqueous logS as expected, yet sparse long-chain fused rings make C8-BTBT's -7.49 qualitative only.",
            "把模型用来预测 8 种经典有机半导体：噻吩预测负 1.43 与实测负 1.45 极度吻合；咔唑偏差稍大。更值得注意的是 BTBT 接上两条长辛基链变成 C8-BTBT 后，水溶解度预测如期从负 6.35 跌到负 7.49——由于水溶数据库里极少含长链稠环分子，这个数字只能做定性参考。",
            12, total
        ),
        split_slide(
            "Course Synthesis: Cell 2020 Halicin Discovery Funnel",
            fig_13_halicin_funnel(),
            code_panel(
                "10b · Halicin Novelty Check (Tanimoto)",
                """from rdkit import Chem, DataStructs
from rdkit.Chem import AllChem

fp_h = AllChem.GetMorganFingerprintAsBitVect(
    halicin, 2
)
for name, mol in antibiotics_ref.items():
    fp = AllChem.GetMorganFingerprintAsBitVect(
        mol, 2
    )
    sim = DataStructs.TanimotoSimilarity(fp_h, fp)
    print(f"{name:16s} -> {sim:.3f}")""",
                """Molecule           MW    cLogP   TPSA   Tanimoto
Halicin (Hit)    261.3    1.64  107.8    1.000
Ciprofloxacin    331.3    1.58   74.6    0.053
Ampicillin       349.4    0.32  112.7    0.099
Metronidazole    171.2    0.09   81.2    0.212
Chloramphenicol  323.1    0.91  112.7    0.131""",
                badge="CELL 33", accent=CORAL, font_size=12.0
            ),
            "SCAFFOLD HOPPING",
            "Combining D-MPNN + RDKit descriptors + 20-model ensemble + low-Tanimoto filtering discovered a novel antibiotic.",
            "2020 年登上 Cell 封面的抗生素 Halicin，正是本课程所有模块的集大成者：先用两千多个湿实验样本训练混合 RDKit 描述符的 Chemprop 集成模型，再对一亿多个 ZINC15 分子做虚拟筛选，并用 Tanimoto 低于 0.40 的新颖性阈值锁死结构创新，最终找到了与传统抗生素骨架相似度仅 0.05 的全新广谱抗菌分子。",
            13, total
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 10b",
            [
                ("01 · D-MPNN", "Directed Bond States", ["Hidden states on bonds h_{v→w}", "Blocks reverse edge w→v", "Tr(A²)=10 → Tr(B²)=0"], NAVY),
                ("02 · WORKFLOW", "Chemprop v2.2 CLI", ["--splits-file pins 1,896 test", "config.toml logs all defaults", "best.pt → chemprop predict"], CORAL),
                ("03 · LEADERBOARD", "02a–10b Verdict", ["Descriptors plateau at 1.17", "GNNs reach 1.04–1.05 RMSE", "Noise floor caps at ~0.52"], NAVY),
                ("04 · HALICIN", "2D Graph Boundary", ["OSC C8-BTBT domain alert", "D-MPNN + RDKit + Tanimoto", "2D graphs still miss 3D!"], CORAL),
            ],
            "NEXT LECTURE · 10c",
            "10c_crystal_gnn_and_mlips.ipynb — Crystal GNNs (CGCNN), E(3) Equivariance & Conservative Force MLIPs",
            "PRACTICE",
            "Complete Exercises 10b-1 (logS < -4 classification) and 10b-2 (SCAFFOLD_BALANCED split) before 10c.",
            "到这里，我们彻底打通了二维分子图神经网络与 Chemprop 工业实战。但无论是 10a 还是 10b，都只看到二维化学键拓扑，看不见三维坐标、键角和晶体周期性。下一节 10c，我们将跃迁进三维空间，进入晶体图网络与自动微分机器学习原子间势函数！",
            14, total
        ),
    ]

    html_text = render_deck_html(
        "10b · Chemprop & Directed Message Passing (D-MPNN) — AI for Materials Science",
        "Slide Overview · 10b Chemprop (D-MPNN)",
        slides
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
