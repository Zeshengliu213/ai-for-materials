#!/usr/bin/env python3
"""Build 04a · Bayesian Inference & Gaussian Processes HTML Slide Deck (oe-course-slides style)."""
import sys
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.linalg import cho_factor, cho_solve
from scipy.stats import norm
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, Matern, WhiteKernel, ConstantKernel
from sklearn.metrics import accuracy_score, roc_auc_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

warnings.filterwarnings("ignore", category=ConvergenceWarning)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · Bayes & Naive Bayes"),
    (2, "02 · GP & Kernels"),
    (3, "03 · Exact GPR & MLE"),
    (4, "04 · 17D AD & Pitfalls"),
]


def find_data_file(filename: str) -> Path:
    candidates = [
        Path(__file__).resolve().parent.parent.parent / "04 - Bayesian Optimization" / "data" / filename,
        Path.cwd() / "course" / "04 - Bayesian Optimization" / "data" / filename,
        Path(r"d:\01_科研资料\AI for materials\course\04 - Bayesian Optimization\data") / filename,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"Cannot locate data file: {filename}")


def pts_to_path(xs, ys) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))


def band_to_path(xs, y_hi, y_lo) -> str:
    top = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, y_hi))
    bot = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(reversed(xs), reversed(y_lo)))
    return f"M {top} L {bot} Z"


# ── DATA-FAITHFUL VECTOR FIGURES FOR 04A ─────────────────────────────────────

def fig_04_small_data_uncertainty() -> str:
    b = []
    b.append(svg_card(
        12, 8, 696, 226,
        "Point-Only Models (RF / XGBoost / SVM): Confident Even When Blind",
        "Outputs single point μ(x) with zero σ(x) warning outside training support",
        NAVY,
    ))
    ox, oy, pw, ph = 64, 206, 614, 128
    def px(v): return ox + (v / 10.0) * pw
    def py(v): return oy - ((v + 0.5) / 3.0) * ph

    x_tr_end = px(5.0)
    b.append(f'<rect x="{x_tr_end:.1f}" y="{oy-ph}" width="{ox+pw-x_tr_end:.1f}" height="{ph}" fill="{CORAL_TINT}" fill-opacity="0.55"/>')
    b.append(f'<line x1="{x_tr_end:.1f}" y1="{oy-ph}" x2="{x_tr_end:.1f}" y2="{oy}" stroke="{CORAL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{(ox+x_tr_end)/2:.1f}" y="{oy-ph+16}" text-anchor="middle" font-size="11" fill="{NAVY}">Training Support (N = 4)</text>')
    b.append(f'<text x="{(x_tr_end+ox+pw)/2:.1f}" y="{oy-ph+16}" text-anchor="middle" font-size="11" fill="{CORAL}">Blind Extrapolation Zone (No σ!)</text>')

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')

    x_pts = np.array([1.2, 2.2, 3.3, 4.4])
    y_pts = np.array([0.45, 1.05, 1.42, 1.65])
    coef = np.polyfit(x_pts, y_pts, 1)
    xs_in = np.linspace(0.5, 5.0, 30)
    xs_out = np.linspace(5.0, 9.5, 30)
    b.append(f'<path d="{pts_to_path([px(v) for v in xs_in], [py(np.polyval(coef, v)) for v in xs_in])}" fill="none" stroke="{NAVY}" stroke-width="2.0"/>')
    b.append(f'<path d="{pts_to_path([px(v) for v in xs_out], [py(min(2.35, np.polyval(coef, v))) for v in xs_out])}" fill="none" stroke="{CORAL}" stroke-width="2.0" stroke-dasharray="6 4"/>')

    for xv, yv in zip(x_pts, y_pts):
        b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="4.8" fill="{WHITE}" stroke="{NAVY}" stroke-width="2.0"/>')

    qx, qy = px(8.4), py(min(2.35, np.polyval(coef, 8.4)))
    b.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="5" fill="{CORAL}"/>')
    b.append(f'<line x1="{qx-80:.1f}" y1="{qy+28:.1f}" x2="{qx-7:.1f}" y2="{qy+4:.1f}" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="{qx-86:.1f}" y="{qy+36:.1f}" text-anchor="end" font-size="11.5" fill="{CORAL}">Point prediction only — zero warning!</text>')

    b.append(svg_card(
        12, 248, 696, 210,
        "Bayesian Surrogate (Xue et al., Nat. Commun. 2016): Small-Data Breakthrough",
        "Uncertainty-guided sequential design on NiTi shape memory alloys",
        CORAL,
    ))
    boxes = [
        ("22 Initial Alloys", "Tiny starting lab set", "High cost per synthesis", NAVY, 32),
        ("GPR Surrogate", "Predicts μ(x) ± σ(x)", "Flags unexplored regions", CORAL, 260),
        ("36 New Alloys", "Record 1.84 K hysteresis", "Discovered in small budget", NAVY, 488),
    ]
    for title, l1, l2, col, bx in boxes:
        b.append(f'<rect x="{bx}" y="318" width="198" height="106" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{bx+99}" y="346" text-anchor="middle" font-size="13.5" fill="{col}">{title}</text>')
        b.append(f'<line x1="{bx+18}" y1="358" x2="{bx+180}" y2="358" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="{bx+99}" y="382" text-anchor="middle" font-size="12" fill="{INK}">{l1}</text>')
        b.append(f'<text x="{bx+99}" y="404" text-anchor="middle" font-size="11.5" fill="{MUTED}">{l2}</text>')

    b.append(f'<line x1="232" y1="371" x2="254" y2="371" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="460" y1="371" x2="482" y2="371" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="360" y="446" text-anchor="middle" font-size="11.5" fill="{MUTED}">Knowing σ(x) turns sparse experiments into targeted discovery</text>')
    return svg_wrap("\n".join(b))


def fig_05_bayes_sequential() -> str:
    b = []
    b.append(svg_card(
        12, 8, 696, 178,
        "Bayes' Theorem: Yesterday's Posterior = Today's Prior",
        "Quantitatively updates belief as independent experimental evidence arrives",
        NAVY,
    ))
    b.append(f'<rect x="110" y="72" width="500" height="44" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="360" y="100" text-anchor="middle" font-size="16" font-family="Consolas, monospace" fill="{INK}">P(H | D)  =  [ P(D | H) · P(H) ]  /  P(D)</text>')

    pills = [
        ("Prior  P(H)", "Initial belief (2%)", NAVY, 48),
        ("Likelihood  P(D|H)", "Assay sensitivity (90%)", CORAL, 266),
        ("Posterior  P(H|D)", "Updated certainty", NAVY, 484),
    ]
    for hd, sub, col, px0 in pills:
        b.append(f'<rect x="{px0}" y="128" width="188" height="46" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{px0+94}" y="148" text-anchor="middle" font-size="12" fill="{col}">{hd}</text>')
        b.append(f'<text x="{px0+94}" y="166" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')

    b.append(svg_card(
        12, 202, 696, 254,
        "Sequential Re-Testing Beats Base-Rate Neglect",
        "Prior = 2.0% · Sensitivity = 90% · False Positive Rate = 8%",
        CORAL,
    ))
    prior, sens, fpr = 0.02, 0.90, 0.08
    probs = [prior]
    p = prior
    for _ in range(3):
        p = (sens * p) / (sens * p + fpr * (1.0 - p))
        probs.append(p)

    labels = [
        ("Start", "Prior", f"{probs[0]*100:.1f}%", "Rare true hit", MUTED, WHITE),
        ("Step 1", "After 1st (+)", f"{probs[1]*100:.1f}%", "81% false alarm!", CORAL, CORAL_TINT),
        ("Step 2", "After 2nd (+)", f"{probs[2]*100:.1f}%", "Crossing 70%", NAVY_MID, WHITE),
        ("Step 3", "After 3rd (+)", f"{probs[3]*100:.1f}%", "High confidence ✓", NAVY, NAVY_TINT),
    ]
    for i, (st, hd, val, sub, col, fill) in enumerate(labels):
        bx = 28 + i * 172
        b.append(f'<rect x="{bx}" y="276" width="144" height="128" rx="9" fill="{fill}" fill-opacity="0.48" stroke="{col}" stroke-width="1.4"/>')
        b.append(f'<text x="{bx+72}" y="298" text-anchor="middle" font-size="11" fill="{MUTED}">{st}</text>')
        b.append(f'<text x="{bx+72}" y="318" text-anchor="middle" font-size="12.5" fill="{col}">{hd}</text>')
        b.append(f'<text x="{bx+72}" y="362" text-anchor="middle" font-size="24" font-family="Consolas, monospace" fill="{col}">{val}</text>')
        b.append(f'<text x="{bx+72}" y="388" text-anchor="middle" font-size="11" fill="{INK}">{sub}</text>')
        if i < 3:
            marker = "url(#aCoral)" if i == 0 else "url(#aNavy)"
            acol = CORAL if i == 0 else NAVY
            b.append(f'<line x1="{bx+145}" y1="340" x2="{bx+168}" y2="340" stroke="{acol}" stroke-width="1.5" marker-end="{marker}"/>')
            b.append(f'<text x="{bx+158}" y="328" text-anchor="middle" font-size="10.5" fill="{acol}">(+)</text>')

    b.append(f'<text x="360" y="438" text-anchor="middle" font-size="12" fill="{CORAL}">Never trust a single positive hit when base rate is tiny—re-test sequentially!</text>')
    return svg_wrap("\n".join(b))


def fig_06_gaussian_nb() -> str:
    df_raw = pd.read_csv(find_data_file("solubility.csv"))
    fcols = [
        "MolWt", "MolLogP", "MolMR", "HeavyAtomCount", "NumHAcceptors", "NumHDonors",
        "NumHeteroatoms", "NumRotatableBonds", "NumValenceElectrons", "NumAromaticRings",
        "NumSaturatedRings", "NumAliphaticRings", "RingCount", "TPSA", "LabuteASA",
        "BalabanJ", "BertzCT",
    ]
    df = df_raw[~df_raw["SMILES"].str.contains(r"\.", na=False)].dropna(subset=fcols + ["Solubility"]).reset_index(drop=True)
    X, y = df[fcols].values, df["Solubility"].values
    y_bin = (y < -4.0).astype(int)
    Xb_tr, Xb_te, yb_tr, yb_te = train_test_split(X, y_bin, test_size=0.2, stratify=y_bin, random_state=42)
    gnb = GaussianNB().fit(Xb_tr, yb_tr)
    prob_te = gnb.predict_proba(Xb_te)[:, 1]
    auc = roc_auc_score(yb_te, prob_te)
    acc = accuracy_score(yb_te, (prob_te >= 0.5).astype(int))
    ext_pct = float(np.mean((prob_te < 0.05) | (prob_te > 0.95))) * 100.0
    hist_counts, _ = np.histogram(prob_te, bins=10, range=(0.0, 1.0))

    b = []
    # Top card: AqSolDB single-component pipeline
    b.append(svg_card(
        12, 8, 696, 136,
        "Data Hygiene: AqSolDB Single-Component Matrix (8,438 × 17)",
        "Drop multi-component salts ('.' in SMILES) & define y_bin = (logS < −4.0)",
        NAVY,
    ))
    pipe = [
        ("solubility.csv", "9,482 records", BORDER, 28),
        ("Filter '.' &amp; NaN", "Drop 1,044 salts", CORAL, 260),
        ("8,438 × 17 Matrix", "29.5% y_bin=1", NAVY, 492),
    ]
    for t1, t2, col, bx in pipe:
        b.append(f'<rect x="{bx}" y="70" width="198" height="58" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{bx+99}" y="94" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{col}">{t1}</text>')
        b.append(f'<text x="{bx+99}" y="114" text-anchor="middle" font-size="11" fill="{MUTED}">{t2}</text>')
    b.append(f'<line x1="228" y1="99" x2="254" y2="99" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="460" y1="99" x2="486" y2="99" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')

    # Bottom-left card: Class-conditional Gaussians + AUC
    b.append(svg_card(
        12, 158, 338, 300,
        f"Ranking Power: AUC = {auc:.3f}",
        f"Acc = {acc:.3f} · Class likelihoods P(x_j | y)",
        NAVY,
    ))
    ox, oy, pw, ph = 54, 396, 274, 150
    def px(v): return ox + ((v + 2.0) / 10.0) * pw
    def py(v): return oy - (v / 0.36) * ph

    # Use actual sample means/stds of MolLogP (col 1) in training split
    m0, s0 = float(Xb_tr[yb_tr == 0, 1].mean()), float(Xb_tr[yb_tr == 0, 1].std())
    m1, s1 = float(Xb_tr[yb_tr == 1, 1].mean()), float(Xb_tr[yb_tr == 1, 1].std())
    xs = np.linspace(-2.0, 8.0, 140)
    pdf_sol = norm.pdf(xs, loc=m0, scale=s0)
    pdf_ins = norm.pdf(xs, loc=m1, scale=s1)
    x_pix = [px(v) for v in xs]
    b.append(f'<path d="{pts_to_path(x_pix, [py(v) for v in pdf_sol])} L {x_pix[-1]:.1f},{oy} L {x_pix[0]:.1f},{oy} Z" fill="url(#gNavy)"/>')
    b.append(f'<path d="{pts_to_path(x_pix, [py(v) for v in pdf_ins])} L {x_pix[-1]:.1f},{oy} L {x_pix[0]:.1f},{oy} Z" fill="url(#gCoral)"/>')
    b.append(f'<path d="{pts_to_path(x_pix, [py(v) for v in pdf_sol])}" fill="none" stroke="{NAVY}" stroke-width="2.1"/>')
    b.append(f'<path d="{pts_to_path(x_pix, [py(v) for v in pdf_ins])}" fill="none" stroke="{CORAL}" stroke-width="2.1"/>')

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for v in [-2, 0, 2, 4, 6, 8]:
        b.append(f'<text x="{px(v):.1f}" y="{oy+15}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{v}</text>')
    b.append(f'<text x="{ox+pw/2}" y="432" text-anchor="middle" font-size="11" fill="{INK}">MolLogP P(x|y=0) vs P(x|y=1)</text>')
    b.append(f'<text x="200" y="246" font-size="10.5" fill="{NAVY}">Soluble (y=0)</text>')
    b.append(f'<text x="200" y="262" font-size="10.5" fill="{CORAL}">Insoluble (y=1)</text>')

    # Bottom-right card: Collinearity overconfidence histogram
    b.append(svg_card(
        366, 158, 342, 300,
        f"Collinearity Trap: {ext_pct:.1f}% Extremes!",
        "Correlated size features push P(y=1|x) to 0.0 & 1.0",
        CORAL,
    ))
    hx, hy, hw, hh = 414, 388, 272, 148
    b.append(f'<line x1="{hx}" y1="{hy}" x2="{hx+hw}" y2="{hy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{hx}" y1="{hy}" x2="{hx}" y2="{hy-hh}" stroke="{INK}" stroke-width="1.2"/>')
    max_c = float(max(hist_counts))
    bw = hw / 10.0
    for i, cnt in enumerate(hist_counts):
        bh = (cnt / max_c) * (hh - 14)
        col = CORAL if i in (0, 9) else NAVY_MID
        op = 0.85 if i in (0, 9) else 0.55
        bx = hx + i * bw + 2
        b.append(f'<rect x="{bx:.1f}" y="{hy-bh:.1f}" width="{bw-4:.1f}" height="{bh:.1f}" rx="2" fill="{col}" fill-opacity="{op}"/>')
        if i in (0, 9):
            b.append(f'<text x="{bx+(bw-4)/2:.1f}" y="{hy-bh-5:.1f}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{CORAL}">{cnt}</text>')
    for tick, xv in [("0.0", hx), ("0.5", hx + hw / 2), ("1.0", hx + hw)]:
        b.append(f'<text x="{xv:.1f}" y="{hy+15}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{tick}</text>')
    b.append(f'<text x="{hx+hw/2:.1f}" y="422" text-anchor="middle" font-size="11" fill="{INK}">Predicted P(logS &lt; −4 | x)</text>')
    b.append(f'<text x="{hx+hw/2:.1f}" y="442" text-anchor="middle" font-size="10.5" fill="{CORAL}">MolWt, HeavyAtom, LabuteASA double-counted!</text>')
    return svg_wrap("\n".join(b))


def fig_08_gp_sausage() -> str:
    b = []
    x_obs = np.array([1.0, 2.0, 3.0, 7.5, 8.5])
    y_obs = np.sin(x_obs)
    def rbf_k(a, c, ell=1.2):
        return np.exp(-0.5 * ((a[:, None] - c[None, :]) / ell) ** 2)

    xg = np.linspace(0.0, 13.0, 160)
    K_prior = rbf_k(xg, xg, ell=1.2) + 1e-8 * np.eye(len(xg))
    rng = np.random.default_rng(12)
    prior_draws = rng.multivariate_normal(np.zeros(len(xg)), K_prior, size=4)

    b.append(svg_card(
        12, 8, 696, 122,
        "GP Prior f(x) ~ GP(0, k): Infinite Family of Smooth Curves Before Data",
        None, NAVY,
    ))
    ox, oy_p, pw, ph_p = 66, 88, 594, 52
    def px(v): return ox + (v / 13.0) * pw
    def py_p(v): return oy_p - (v / 2.2) * (ph_p / 2.0)

    b.append(f'<rect x="{ox}" y="{py_p(1.96):.1f}" width="{pw}" height="{py_p(-1.96)-py_p(1.96):.1f}" fill="{NAVY_TINT}" fill-opacity="0.35"/>')
    b.append(f'<line x1="{ox}" y1="{oy_p}" x2="{ox+pw}" y2="{oy_p}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 3"/>')
    x_pix = [px(v) for v in xg]
    for idx, draw in enumerate(prior_draws):
        col = NAVY_MID if idx % 2 == 0 else CORAL_MID
        b.append(f'<path d="{pts_to_path(x_pix, [py_p(np.clip(v, -2.0, 2.0)) for v in draw])}" fill="none" stroke="{col}" stroke-width="1.2" opacity="0.78"/>')
    b.append(f'<text x="{ox+pw-6}" y="68" text-anchor="end" font-size="10.5" fill="{NAVY}">±1.96σ prior = ±1.96 everywhere</text>')

    b.append(f'<line x1="360" y1="132" x2="360" y2="152" stroke="{CORAL}" stroke-width="1.7" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="372" y="146" font-size="11" fill="{CORAL}">Condition via Cholesky (cho_factor / cho_solve)</text>')

    b.append(svg_card(
        12, 156, 696, 302,
        "GP Posterior μ(x) ± 1.96σ(x): The Uncertainty Sausage",
        "Variance pinches at measured data, bulges in gaps, and reverts to prior far away",
        NAVY,
    ))
    K = rbf_k(x_obs, x_obs) + 0.02 * np.eye(len(x_obs))
    c_fac = cho_factor(K, lower=True)
    alpha = cho_solve(c_fac, y_obs)
    ks = rbf_k(xg, x_obs)
    V = cho_solve(c_fac, ks.T)
    mu = ks @ alpha
    var = np.maximum(1.0 - np.sum(ks * V.T, axis=1), 0.0)
    std = np.sqrt(var)

    oy_b, ph_b = 316, 178
    def py_b(v): return oy_b - (v / 2.25) * (ph_b / 2.0)

    b.append(f'<line x1="{ox}" y1="{oy_b}" x2="{ox+pw}" y2="{oy_b}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 3"/>')
    b.append(f'<line x1="{ox}" y1="{oy_b+ph_b/2}" x2="{ox+pw}" y2="{oy_b+ph_b/2}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy_b+ph_b/2}" x2="{ox}" y2="{oy_b-ph_b/2}" stroke="{INK}" stroke-width="1.2"/>')

    y_hi = [py_b(m + 1.96 * s) for m, s in zip(mu, std)]
    y_lo = [py_b(m - 1.96 * s) for m, s in zip(mu, std)]
    b.append(f'<path d="{band_to_path(x_pix, y_hi, y_lo)}" fill="{NAVY_TINT}" fill-opacity="0.65"/>')
    b.append(f'<path d="{pts_to_path(x_pix, [py_b(m) for m in mu])}" fill="none" stroke="{NAVY}" stroke-width="2.3"/>')

    for xo, yo in zip(x_obs, y_obs):
        b.append(f'<circle cx="{px(xo):.1f}" cy="{py_b(yo):.1f}" r="4.8" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.4"/>')

    for xq, col, dy in [
        (2.0,  NAVY,  -52),
        (5.2,  CORAL, -82),
        (12.0, CORAL, -82),
    ]:
        ks_q = rbf_k(np.array([xq]), x_obs)
        mq = float((ks_q @ alpha)[0])
        sq = float(np.sqrt(max(0.0, 1.0 - np.sum(ks_q * cho_solve(c_fac, ks_q.T).T))))
        lbl = f"x={xq:.1f}: σ={sq:.3f}"
        cx = px(xq)
        b.append(f'<line x1="{cx:.1f}" y1="{py_b(mq+1.96*sq):.1f}" x2="{cx:.1f}" y2="{py_b(mq-1.96*sq):.1f}" stroke="{col}" stroke-width="1.4" stroke-dasharray="3 2"/>')
        tx = min(cx, ox + pw - 68)
        b.append(f'<text x="{tx:.1f}" y="{oy_b+dy}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{lbl}</text>')

    for v in [0, 2, 4, 6, 8, 10, 12]:
        b.append(f'<text x="{px(v):.1f}" y="{oy_b+ph_b/2+16:.1f}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{v}</text>')
    b.append(f'<text x="{ox+pw/2}" y="446" text-anchor="middle" font-size="11.5" fill="{INK}">Design coordinate x (observed vs. gap vs. far extrapolation)</text>')
    return svg_wrap("\n".join(b))


def phase_transition_curve(x: np.ndarray) -> np.ndarray:
    return np.where(x < 5.0, 0.25 * x, 1.25 - 0.55 * (x - 5.0)) + 0.12 * np.sin(1.8 * x)


def fig_09_kernels() -> str:
    b = []
    rng_pt = np.random.default_rng(11)
    X_pt = np.linspace(0.5, 9.5, 16).reshape(-1, 1)
    y_pt = phase_transition_curve(X_pt.ravel()) + rng_pt.normal(0.0, 0.08, size=len(X_pt))
    xg = np.linspace(0.0, 10.0, 160).reshape(-1, 1)
    y_true = phase_transition_curve(xg.ravel())

    specs = [
        ("Matérn (ν=0.5)", "Rough; noisy band", ConstantKernel(1.0)*Matern(1.0, nu=0.5)+WhiteKernel(0.02), MUTED, 12),
        ("Matérn (ν=1.5) ★", "Best on x=5.0 kink!", ConstantKernel(1.0)*Matern(1.0, nu=1.5)+WhiteKernel(0.02), CORAL, 248),
        ("RBF Kernel", "Oversmooths kink", ConstantKernel(1.0)*RBF(1.0)+WhiteKernel(0.02), NAVY, 484),
    ]
    for title, sub, kern, col, x0 in specs:
        gp_k = GaussianProcessRegressor(kernel=kern, n_restarts_optimizer=5, random_state=42).fit(X_pt, y_pt)
        mk, sk = gp_k.predict(xg, return_std=True)
        rmse_k = root_mean_squared_error(y_true, mk)
        lml_k = gp_k.log_marginal_likelihood_value_

        b.append(svg_card(x0, 8, 224, 274, title, f"{sub}", col))
        ox, oy, pw, ph = x0 + 22, 136, 180, 102
        def px(v): return ox + (v / 10.0) * pw
        def py(v): return oy + ph - ((v + 1.55) / 3.15) * ph

        b.append(f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="5" fill="{WHITE}" stroke="{BORDER}" stroke-width="0.9"/>')
        b.append(f'<line x1="{px(5.0):.1f}" y1="{oy}" x2="{px(5.0):.1f}" y2="{oy+ph}" stroke="{CORAL}" stroke-width="1" stroke-dasharray="3 2"/>')
        b.append(f'<text x="{px(5.0)+4:.1f}" y="{oy+12}" font-size="9.5" fill="{CORAL}">kink x=5</text>')

        xp = [px(v) for v in xg.ravel()]
        b.append(f'<path d="{band_to_path(xp, [py(np.clip(m+1.96*s,-1.5,1.55)) for m,s in zip(mk,sk)], [py(np.clip(m-1.96*s,-1.5,1.55)) for m,s in zip(mk,sk)])}" fill="{CORAL_TINT if col==CORAL else NAVY_TINT}" fill-opacity="0.55"/>')
        b.append(f'<path d="{pts_to_path(xp, [py(v) for v in y_true])}" fill="none" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="3 2"/>')
        b.append(f'<path d="{pts_to_path(xp, [py(m) for m in mk])}" fill="none" stroke="{col}" stroke-width="1.9"/>')
        for xv, yv in zip(X_pt.ravel(), y_pt):
            b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="2.6" fill="{INK}"/>')

        b.append(f'<text x="{x0+112}" y="254" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">RMSE = {rmse_k:.3f}</text>')
        b.append(f'<text x="{x0+112}" y="272" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">LML = {lml_k:+.2f}</text>')

    # Bottom card: 3x3 RBF matrix + Materials Default recipe
    b.append(svg_card(
        12, 296, 696, 162,
        "Kernel Similarity Matrix K (X = [1.0, 2.0, 5.0], ℓ = 1.0) &amp; Materials Default",
        None, NAVY,
    ))
    K_3 = np.round(RBF(length_scale=1.0)(np.array([[1.0], [2.0], [5.0]])), 3)
    pts_lbl = ["x=1", "x=2", "x=5"]
    mx0, my0, cw, ch = 88, 364, 86, 26
    for j, lb in enumerate(pts_lbl):
        b.append(f'<text x="{mx0+j*cw+cw/2:.1f}" y="{my0-6}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{lb}</text>')
    for i, lb in enumerate(pts_lbl):
        ry = my0 + i * ch
        b.append(f'<text x="{mx0-10}" y="{ry+17}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{lb}</text>')
        for j in range(3):
            val = K_3[i, j]
            col = NAVY if val >= 0.5 else (CORAL if val == 0.0 else MUTED)
            fill = NAVY_TINT if val >= 0.5 else WHITE
            b.append(f'<rect x="{mx0+j*cw+2}" y="{ry+2}" width="{cw-4}" height="{ch-4}" rx="4" fill="{fill}" fill-opacity="0.45" stroke="{BORDER}" stroke-width="0.9"/>')
            b.append(f'<text x="{mx0+j*cw+cw/2:.1f}" y="{ry+17}" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{val:.3f}</text>')

    b.append(f'<line x1="360" y1="402" x2="394" y2="402" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#aSlate)"/>')
    b.append(f'<rect x="402" y="352" width="288" height="92" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="546" y="376" text-anchor="middle" font-size="12" fill="{CORAL}">Recommended Materials Kernel</text>')
    b.append(f'<text x="546" y="398" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">C(1.0)*Matern(ν=1.5) + WhiteKernel</text>')
    b.append(f'<text x="546" y="420" text-anchor="middle" font-size="10.5" fill="{INK}">Captures phase kinks &amp; lab noise σ_n²</text>')
    b.append(f'<text x="546" y="436" text-anchor="middle" font-size="10.5" fill="{MUTED}">x=1 &amp; 2 share (0.607); 1 &amp; 5 decouple (0.000)</text>')
    return svg_wrap("\n".join(b))


def fig_11_mle_white() -> str:
    b = []
    # Top card: Exact analytical equations
    b.append(svg_card(
        12, 8, 696, 128,
        "Exact Analytical Posterior Equations &amp; MLE Log Marginal Likelihood",
        None, NAVY,
    ))
    b.append(f'<rect x="28" y="58" width="442" height="64" rx="8" fill="{NAVY_TINT}" fill-opacity="0.32" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="44" y="82" font-size="12.5" font-family="Consolas, monospace" fill="{NAVY}">μ(x*)  = k*ᵀ (K + σ_n² I)⁻¹ y</text>')
    b.append(f'<text x="44" y="108" font-size="12.5" font-family="Consolas, monospace" fill="{CORAL}">σ²(x*) = k(x*,x*) − k*ᵀ (K + σ_n² I)⁻¹ k*</text>')

    b.append(f'<line x1="474" y1="90" x2="504" y2="90" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="510" y="58" width="180" height="64" rx="8" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="600" y="84" text-anchor="middle" font-size="12" fill="{CORAL}">Maximize LML</text>')
    b.append(f'<text x="600" y="106" text-anchor="middle" font-size="11" fill="{INK}">Auto-learns ℓ &amp; noise σ_n</text>')

    # Side-by-side Cell 24: Without WhiteKernel vs With WhiteKernel
    rng_n = np.random.default_rng(7)
    X_n = np.linspace(0, 10, 25).reshape(-1, 1)
    y_n = np.sin(X_n.ravel()) + rng_n.normal(0.0, 0.20, size=25)
    X_ev = np.linspace(0, 10, 200).reshape(-1, 1)

    gp_bad = GaussianProcessRegressor(
        kernel=ConstantKernel(1.0) * RBF(1.0), alpha=1e-6, n_restarts_optimizer=5, random_state=42
    ).fit(X_n, y_n)
    gp_good = GaussianProcessRegressor(
        kernel=ConstantKernel(1.0) * Matern(1.0, nu=1.5) + WhiteKernel(noise_level=0.1),
        n_restarts_optimizer=5, random_state=42
    ).fit(X_n, y_n)

    mu_b, std_b = gp_bad.predict(X_ev, return_std=True)
    mu_g, std_g = gp_good.predict(X_ev, return_std=True)
    rmse_b = root_mean_squared_error(np.sin(X_ev.ravel()), mu_b)
    rmse_g = root_mean_squared_error(np.sin(X_ev.ravel()), mu_g)
    ell_b = float(gp_bad.kernel_.k2.length_scale)
    est_n = float(np.sqrt(gp_good.kernel_.k2.noise_level))

    panels = [
        ("✗ Without WhiteKernel (Overfits)", f"ℓ → {ell_b:.3f} | RMSE = {rmse_b:.3f} (collapsed σ!)", mu_b, std_b, CORAL, 12),
        ("✓ With WhiteKernel (Denoised)", f"est σ_n = {est_n:.3f} | RMSE = {rmse_g:.3f} (true 0.20)", mu_g, std_g, NAVY, 368),
    ]
    for title, sub, mu_i, std_i, col, x0 in panels:
        b.append(svg_card(x0, 148, 340, 310, title, sub, col))
        ox, oy, pw, ph = x0 + 38, 324, 282, 166
        def px(v): return ox + (v / 10.0) * pw
        def py(v): return oy - (np.clip(v, -1.75, 1.75) / 1.75) * (ph / 2.0)

        b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{BORDER}" stroke-width="0.9" stroke-dasharray="3 3"/>')
        b.append(f'<line x1="{ox}" y1="{oy+ph/2}" x2="{ox+pw}" y2="{oy+ph/2}" stroke="{INK}" stroke-width="1.1"/>')
        b.append(f'<line x1="{ox}" y1="{oy+ph/2}" x2="{ox}" y2="{oy-ph/2}" stroke="{INK}" stroke-width="1.1"/>')

        xp = [px(v) for v in X_ev.ravel()]
        tint = CORAL_TINT if col == CORAL else NAVY_TINT
        b.append(f'<path d="{band_to_path(xp, [py(m+1.96*s) for m, s in zip(mu_i, std_i)], [py(m-1.96*s) for m, s in zip(mu_i, std_i)])}" fill="{tint}" fill-opacity="0.65"/>')
        b.append(f'<path d="{pts_to_path(xp, [py(v) for v in np.sin(X_ev.ravel())])}" fill="none" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="4 3"/>')
        b.append(f'<path d="{pts_to_path(xp, [py(m) for m in mu_i])}" fill="none" stroke="{col}" stroke-width="2.1"/>')
        for xv, yv in zip(X_n.ravel(), y_n):
            b.append(f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="3.0" fill="{INK}" stroke="{WHITE}" stroke-width="0.7"/>')
        for v in [0, 2, 4, 6, 8, 10]:
            b.append(f'<text x="{px(v):.1f}" y="{oy+ph/2+15:.1f}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{v}</text>')
        note = "Chases every outlier; 0 at data!" if col == CORAL else "Smooth posterior recovers sin(x)"
        b.append(f'<text x="{x0+170}" y="444" text-anchor="middle" font-size="11" fill="{col}">{note}</text>')
    return svg_wrap("\n".join(b))


def fig_12_pitfalls() -> str:
    b = []
    x_obs = np.array([1.0, 2.0, 3.0, 7.5, 8.5])
    y_obs = np.sin(x_obs)
    xg = np.linspace(0.0, 10.0, 160).reshape(-1, 1)

    configs = [
        (0.15, "ℓ = 0.15 · Overfit",  "Needles; forgets gap", CORAL, 12),
        (1.20, "ℓ = 1.20 · Matched",  "Calibrated gap σ",     NAVY,  248),
        (8.00, "ℓ = 8.00 · Over-Stiff","Dangerously narrow σ",CORAL, 484),
    ]
    for ell, title, tag, col, x0 in configs:
        gp = GaussianProcessRegressor(
            kernel=ConstantKernel(1.0) * RBF(length_scale=ell),
            optimizer=None, alpha=0.01, random_state=42
        ).fit(x_obs[:, None], y_obs)
        mu, std = gp.predict(xg, return_std=True)
        rmse_t = root_mean_squared_error(np.sin(xg.ravel()), mu)
        m52, s52 = gp.predict([[5.2]], return_std=True)
        lml = gp.log_marginal_likelihood_value_

        b.append(svg_card(x0, 8, 224, 304, title, f"RMSE={rmse_t:.3f} | LML={lml:.2f}", col))
        ox, oy, pw, ph = x0 + 22, 168, 180, 148
        def px(v): return ox + (v / 10.0) * pw
        def py(v): return oy - (v / 2.2) * (ph / 2.0)

        b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{BORDER}" stroke-width="0.9" stroke-dasharray="3 3"/>')
        b.append(f'<line x1="{ox}" y1="{oy+ph/2}" x2="{ox+pw}" y2="{oy+ph/2}" stroke="{INK}" stroke-width="1"/>')
        b.append(f'<line x1="{ox}" y1="{oy+ph/2}" x2="{ox}" y2="{oy-ph/2}" stroke="{INK}" stroke-width="1"/>')

        xp = [px(v) for v in xg.ravel()]
        b.append(f'<path d="{band_to_path(xp, [py(np.clip(m+1.96*s, -2.1, 2.1)) for m, s in zip(mu, std)], [py(np.clip(m-1.96*s, -2.1, 2.1)) for m, s in zip(mu, std)])}" fill="{NAVY_TINT if col==NAVY else CORAL_TINT}" fill-opacity="0.7"/>')
        b.append(f'<path d="{pts_to_path(xp, [py(v) for v in np.sin(xg.ravel())])}" fill="none" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="3 2"/>')
        b.append(f'<path d="{pts_to_path(xp, [py(np.clip(m, -2.1, 2.1)) for m in mu])}" fill="none" stroke="{col}" stroke-width="1.9"/>')
        for xo, yo in zip(x_obs, y_obs):
            b.append(f'<circle cx="{px(xo):.1f}" cy="{py(yo):.1f}" r="3.4" fill="{INK}"/>')
        b.append(f'<line x1="{px(5.2):.1f}" y1="{oy-ph/2}" x2="{px(5.2):.1f}" y2="{oy+ph/2}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 2"/>')
        b.append(f'<text x="{x0+112}" y="274" text-anchor="middle" font-size="11.5" fill="{col}">{tag}</text>')
        b.append(f'<text x="{x0+112}" y="294" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">σ(5.2)={s52[0]:.3f} | μ={m52[0]:+.2f}</text>')

    b.append(svg_card(12, 326, 696, 132, "Three Engineering Guardrails for Production GPR", None, NAVY))
    guards = [
        ("1. Bound Lengthscale", "length_scale_bounds=(0.1, 20)", NAVY, 28),
        ("2. Scale Features", "StandardScaler + normalize_y", CORAL, 256),
        ("3. O(n³) Cost Limit", "Best for N &lt; 2,000 samples", NAVY, 484),
    ]
    for hd, desc, col, gx in guards:
        b.append(f'<rect x="{gx}" y="380" width="208" height="62" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{gx+104}" y="405" text-anchor="middle" font-size="12" fill="{col}">{hd}</text>')
        b.append(f'<text x="{gx+104}" y="427" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_13_17d_ad() -> str:
    b = []
    b.append(svg_card(
        12, 8, 696, 252,
        "Native AD Alert via σ(x): AqSolDB 17D Matérn-GPR (N_train = 500)",
        "Test RMSE = 1.358 · Corr(σ, 1-NN dist) r = 0.972 · q90 threshold = 1.46",
        NAVY,
    ))
    bars = [
        ("Aspirin (drug)",      0.86, "-2.00 ± 0.86 (OK)",    NAVY),
        ("Test Set Mean",       1.09, "1.09 avg uncertainty", NAVY_MID),
        ("C8-BTBT (osc.)",      1.83, "-7.68 ± 1.83 (OOD!)",  CORAL),
        ("Rubrene (large PAH)", 2.57, "-7.10 ± 2.57 (OOD!)",  CORAL),
    ]
    ox, pw = 186, 338
    max_s = 2.80
    xq90 = ox + (1.456 / max_s) * pw
    b.append(f'<line x1="{xq90:.1f}" y1="74" x2="{xq90:.1f}" y2="246" stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{xq90:.1f}" y="70" text-anchor="middle" font-size="10.5" fill="{CORAL}">q90 = 1.46</text>')

    for i, (lbl, val, note, col) in enumerate(bars):
        y = 86 + i * 40
        bw = (val / max_s) * pw
        b.append(f'<text x="{ox-12}" y="{y+17}" text-anchor="end" font-size="11.5" fill="{INK}">{lbl}</text>')
        b.append(f'<rect x="{ox}" y="{y+2}" width="{bw:.1f}" height="22" rx="4" fill="{col}" fill-opacity="0.82"/>')
        b.append(f'<text x="{ox+bw+8:.1f}" y="{y+17}" font-size="11" font-family="Consolas, monospace" fill="{col}">{note}</text>')

    # Bottom card: Exercise 04a-3 calibration & rejection check
    b.append(svg_card(
        12, 276, 696, 182,
        "Calibration &amp; Exercise 04a-3 Rejection Check",
        "500/100 split by σ(x) &amp; Ex 04a-3 (600/300: top 20% MAE=0.609 vs 100% 0.844, r=0.927)",
        CORAL,
    ))
    b.append(f'<rect x="34" y="346" width="286" height="92" rx="8" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1.3"/>')
    b.append(f'<text x="177" y="372" text-anchor="middle" font-size="12.5" fill="{NAVY}">Low-σ 50% (High Confidence)</text>')
    b.append(f'<text x="177" y="406" text-anchor="middle" font-size="22" font-family="Consolas, monospace" fill="{NAVY}">RMSE = 1.003</text>')
    b.append(f'<text x="177" y="428" text-anchor="middle" font-size="11" fill="{MUTED}">Accurate inside training domain</text>')

    b.append(f'<line x1="326" y1="392" x2="394" y2="392" stroke="{CORAL}" stroke-width="1.8" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="360" y="382" text-anchor="middle" font-size="11.5" fill="{CORAL}">+63%</text>')

    b.append(f'<rect x="400" y="346" width="286" height="92" rx="8" fill="{CORAL_TINT}" fill-opacity="0.45" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="543" y="372" text-anchor="middle" font-size="12.5" fill="{CORAL}">High-σ 50% (Low Confidence)</text>')
    b.append(f'<text x="543" y="406" text-anchor="middle" font-size="22" font-family="Consolas, monospace" fill="{CORAL}">RMSE = 1.637</text>')
    b.append(f'<text x="543" y="428" text-anchor="middle" font-size="11" fill="{MUTED}">Error rises with predicted σ(x)</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 14 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 14
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 04A",
            "Bayesian Inference & Gaussian Processes",
            "Sequential Belief Updating, Kernel Smoothness & Native Uncertainty Quantification",
            "Companion Notebook: 04a_bayesian_inference_and_gpr.ipynb",
            "欢迎来到第四讲第一节 04a《贝叶斯推断与高斯过程回归》。前三讲的模型只输出孤零零的点预测，而真实材料实验每测一次都要耗费几天与昂贵试剂。今天我们从贝叶斯定理出发，构建自带不确定度误差棒的小样本神器——高斯过程回归（GPR）。",
            total,
        ),
        roadmap_slide(
            "Lecture 04a Roadmap: From Prior Beliefs to Calibrated Uncertainty",
            [
                ("PART 01", "Bayes & Naive Bayes", ["Small-data σ(x) need", "Sequential re-test math", "GaussianNB AUC = 0.881", "Collinearity overconfidence"], NAVY),
                ("PART 02", "GP & Kernels", ["Distribution over curves", "Cholesky posterior solve", "Phase kink: Matérn vs RBF", "+ WhiteKernel noise floor"], CORAL),
                ("PART 03", "Exact GPR & MLE", ["No-WhiteKernel overfit", "LML noise & ℓ tuning", "ℓ=0.15 / 1.2 / 8.0 traps", "O(n³) budget & limits"], NAVY),
                ("PART 04", "17D AD & Pitfalls", ["8,438×17 AqSolDB clean set", "Corr(σ, 1-NN) r = 0.972", "C8-BTBT & Rubrene alerts", "Ex 04a-1..3 calibration"], CORAL),
            ],
            "GOAL",
            "Quantify prediction confidence μ(x) ± 1.96σ(x) natively so small-data models know what they do not know.",
            "04a 节分为四个部分：第一部分用贝叶斯定理打破稀有材料初筛的假阳性陷阱，并诊断 GaussianNB 因特征共线性导致的过度自信；第二部分理解高斯过程先验、Cholesky 解析解与相变折角核函数；第三部分对比不加 WhiteKernel 的崩溃与长度尺度失调；第四部分实战 17 维 GPR 原生适用域报警。",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01", "Small Data, Bayes' Theorem & GaussianNB",
            "Sequential belief updating and fast probabilistic baseline screening",
            "Why σ(x) matters · P(H|D) = P(D|H)P(H)/P(D) · Base-rate neglect · GaussianNB collinearity trap",
            PARTS,
            "第一部分解决三个核心问题：为什么材料小样本实验迫切需要不确定度误差棒？如何用贝叶斯序贯复测打破基础概率陷阱？以及为什么 GaussianNB 排序很准却会产生极端自信的概率？",
            3, total,
        ),
        split_slide(
            "Why Materials Experiments Demand Uncertainty σ(x)",
            fig_04_small_data_uncertainty(),
            code_panel(
                "04a · Point Prediction vs. Probabilistic Output",
                '''# Point-only (RF/XGB/SVM): outputs mu, no sigma!
# y_hat = model.predict(X_c8btbt) -> scalar only

# GPR natively returns mean AND uncertainty std:
mu, std = gpr_17.predict(X_c8btbt, return_std=True)
lo = mu[0] - 1.96 * std[0]
hi = mu[0] + 1.96 * std[0]
print(f"C8-BTBT: {mu[0]:+.2f} ± {std[0]:.2f}")
print(f"95% CI : [{lo:.2f}, {hi:.2f}] (ALERT! OOD)")''',
                '''C8-BTBT: logS = -7.68 ± 1.83
95% CI : [-11.27, -4.09] (ALERT! OOD)''',
                badge="MOTIVATION", accent=NAVY, font_size=12.0,
            ),
            "SMALL-DATA NEED",
            "When each synthesis costs days and reagents, knowing σ(x) is just as valuable as predicting μ(x).",
            "随机森林和 XGBoost 只吐出一个冷冰冰的点预测，遇到从未见过的新材料照样盲目自信。而在 2016 年《自然·通讯》形状记忆合金研究中，Xue 等人仅凭 22 个初始实验点，靠带不确定度估计的代理模型再补测 36 次，就找到了热滞后低至 1.84 K 的创纪录合金。右边以有机半导体 C8-BTBT 为例，GPR 一行 predict 就直接算出 -7.68 ± 1.83 与 95% 置信区间并自动预警越界。",
            4, total,
        ),
        split_slide(
            "Bayes' Theorem & Sequential Belief Updating",
            fig_05_bayes_sequential(),
            code_panel(
                "04a · Sequential Bayesian Update Loop",
                '''# Rare active material prior = 2%
# Assay sensitivity = 90%, false positive = 8%
prior, sens, fpr = 0.02, 0.90, 0.08
p = prior

for step in range(1, 4):
    p = (sens * p) / (sens * p + fpr * (1 - p))
    print(f"Test {step} (+) -> Posterior = {p:.1%}")''',
                '''Test 1 (+) -> Posterior = 18.7%
Test 2 (+) -> Posterior = 72.1%
Test 3 (+) -> Posterior = 96.7%''',
                badge="CELL 08", accent=NAVY, font_size=12.5,
            ),
            "BASE-RATE TRAP",
            "When true hits are rare (2%), one positive screen yields only 18.7% certainty—independent re-tests rapidly drive confidence above 96%.",
            "贝叶斯定理的精髓就是“把昨天的后验当成今天的先验”。当好材料先验占比只有 2% 时，即便仪器灵敏度高达 90%、误报率仅 8%，测出一次阳性时真阳性概率其实只有 18.7%，超过八成是假警报！但只要独立复测两次、三次，后验置信度就会飙升到 72.1% 和 96.7%。",
            5, total,
        ),
        split_slide(
            "Gaussian Naïve Bayes: Fast Screening vs. Overconfidence",
            fig_06_gaussian_nb(),
            code_panel(
                "04a · GaussianNB & Collinearity Diagnostic",
                '''s = df_raw["SMILES"]
df = df_raw[~s.str.contains(r"\\.", na=False)]
df = df.dropna(subset=fcols + ["Solubility"])
y_bin = (df["Solubility"].values < -4.0).astype(int)
Xb_tr, Xb_te, yb_tr, yb_te = train_test_split(
    df[fcols].values, y_bin, test_size=0.2,
    stratify=y_bin, random_state=42,
)
gnb = GaussianNB().fit(Xb_tr, yb_tr)
prob_te = gnb.predict_proba(Xb_te)[:, 1]
auc = roc_auc_score(yb_te, prob_te)
acc = accuracy_score(yb_te, (prob_te >= 0.5))
ext = np.mean((prob_te < 0.05) | (prob_te > 0.95))
print(f"AUC={auc:.3f} Acc={acc:.3f} Ext={ext:.1%}")''',
                '''Shape (8438, 17) | AUC=0.881 | Acc=0.809
Extreme P (<0.05 or >0.95): 87.1% (overconfident!)''',
                badge="CELLS 10–12", accent=CORAL, font_size=11.6,
            ),
            "COLLINEARITY TRAP",
            "GaussianNB scores AUC = 0.881 in milliseconds, yet 87.1% of predicted probabilities pile near 0 or 1 by double-counting correlated descriptors.",
            "把贝叶斯公式推广到 17 维特征，假设给定类别下各特征条件独立且服从高斯分布，就得到 GaussianNB。对 8,438 个单组分 AqSolDB 分子做难溶物初筛，毫秒级训练就拿到 0.881 的 ROC-AUC 和 0.809 准确率！但看右侧诊断直方图，竟有 87.1% 的概率堆在 0.0 和 1.0 两端！因为 MolWt、HeavyAtomCount 和 LabuteASA 高度正相关，朴素独立假设把同一份分子大小证据重复计票了四五次——排序能用，概率绝对不能轻信。",
            6, total,
        ),
        section_divider_slide(
            2, "PART 02", "Gaussian Process Priors & Kernel Functions",
            "Cholesky posterior conditioning and encoding non-smooth material phase transitions",
            "GP prior f(x) ~ GP(0, k) · cho_factor / cho_solve · Phase-kink Matérn(1.5) vs RBF · WhiteKernel",
            PARTS,
            "为了同时保留不确定性框架又严格刻画输入点之间的相关性，第二部分正式请出高斯过程回归（GPR）：用 Cholesky 分解算出稳健后验，并用 Matérn 核刻画真实材料相变。",
            7, total,
        ),
        split_slide(
            "GP Prior to Posterior: Cholesky Conditioning & Variance",
            fig_08_gp_sausage(),
            code_panel(
                "04a · Cholesky GPR Posterior (Cell 18)",
                '''from scipy.linalg import cho_factor, cho_solve

K = rbf_k(x_obs, x_obs) + 0.02 * np.eye(5)
c_fac = cho_factor(K, lower=True)
alpha = cho_solve(c_fac, y_obs)

xq = np.array([2.0, 5.2, 12.0])
ks = rbf_k(xq, x_obs)
V = cho_solve(c_fac, ks.T)
mu_q = ks @ alpha
var_q = np.maximum(1.0 - np.sum(ks * V.T, 1), 0.0)
std_q = np.sqrt(var_q)
for x, m, s in zip(xq, mu_q, std_q):
    print(f"x={x:4.1f} | mu={m:+.3f} | s={s:.3f}")''',
                '''x= 2.0 | mu=+0.878 | s=0.135  (observed)
x= 5.2 | mu=-0.007 | s=0.949  (blank gap)
x=12.0 | mu=+0.005 | s=1.000  (extrapol.)''',
                badge="CELL 18", accent=NAVY, font_size=11.8,
            ),
            "CHOLESKY SOLVE",
            "Using cho_factor / cho_solve avoids unstable matrix inversion; conditioning pinches σ(x) at data and inflates it in gaps and OOD regions.",
            "高斯过程把所有可能曲线看成联合高斯分布。工程上我们不用不稳定的直接求逆 np.linalg.inv，而是用 scipy.linalg 的 cho_factor 和 cho_solve 做 Cholesky 分解来求解后验均值和方差。看运行结果：在已测点 x=2.0 处香肠带收窄到 0.135；在空白窗口 x=5.2 处鼓起到 0.949；到了 x=12.0 远方外推区，标准差自动退回先验最大值 1.000 报警。",
            8, total,
        ),
        split_slide(
            "Kernels k(x, x'): Phase-Transition Kinks & WhiteKernel",
            fig_09_kernels(),
            code_panel(
                "04a · Non-Smooth Phase Kink (x=5.0, Cell 25)",
                '''W = WhiteKernel(0.02)
kernels = [
    ("Matern 0.5", C(1.0)*Matern(1.0, nu=0.5)+W),
    ("Matern 1.5", C(1.0)*Matern(1.0, nu=1.5)+W),
    ("RBF",        C(1.0)*RBF(1.0)+W),
]
for name, kern in kernels:
    gp = GaussianProcessRegressor(
        kernel=kern, n_restarts_optimizer=5,
        random_state=42).fit(X_pt, y_pt)
    mk, _ = gp.predict(X_pt_grid, return_std=True)
    rmse = root_mean_squared_error(y_true, mk)
    lml = gp.log_marginal_likelihood()
    print(
        f"{name:10s}| RMSE={rmse:.3f} "
        f"| LML={lml:.2f}"
    )''',
                '''Matern 0.5| RMSE=0.077 | LML=-4.52
Matern 1.5| RMSE=0.049 | LML=-1.05 (best!)
RBF       | RMSE=0.053 | LML=-0.58''',
                badge="CELL 25", accent=CORAL, font_size=11.6,
            ),
            "KERNEL CHOICE",
            "On a non-smooth phase-transition kink (x = 5.0), Matérn (ν = 1.5) achieves lower true-curve RMSE (0.049) than infinitely smooth RBF (0.053) or rough ν = 0.5 (0.077).",
            "核函数决定了材料性质曲面的光滑性格。很多教材默认教 RBF 核，但它在 x=5.0 处出现晶体相变折角时往往会过度平滑。左上方 Cell 25 的实测对比清楚表明：在带相变折角的曲线上，Matérn (ν=1.5) 拿到了最低的真实 RMSE 0.049，既胜过太粗糙的 ν=0.5（0.077），也胜过过度光滑的 RBF（0.053）。因此材料科学默认首选 ConstantKernel 乘 Matérn 1.5 再加上 WhiteKernel。",
            9, total,
        ),
        section_divider_slide(
            3, "PART 03", "Exact GPR Posterior, MLE & Pitfalls",
            "Why WhiteKernel rescues noisy data and how lengthscale ℓ failures break trust",
            "Without vs With WhiteKernel (0.689 vs 0.145) · ℓ = 0.15 / 1.2 / 8.0 traps · O(n³) limit",
            PARTS,
            "第三部分掀开 GPR 引擎盖：用真实反例看看实验数据如果不加 WhiteKernel 会发生什么灾难，以及长度尺度 ell 过小或过大带来的两类典型翻车。",
            10, total,
        ),
        split_slide(
            "MLE Noise Separation: Without vs. With WhiteKernel",
            fig_11_mle_white(),
            code_panel(
                "04a · Noisy sin(x) Counterexample (Cell 24)",
                '''# Without WhiteKernel: forces noise interpolation!
gp_bad = GaussianProcessRegressor(
    kernel=C(1.0)*RBF(1.0), alpha=1e-6,
    n_restarts_optimizer=5, random_state=42
).fit(X_n, y_n)

# With WhiteKernel: separates signal & noise
kern_w = (
    C(1.0) * Matern(1.0, nu=1.5) + WhiteKernel(0.1)
)
gp_good = GaussianProcessRegressor(
    kernel=kern_w, n_restarts_optimizer=5,
    random_state=42,
).fit(X_n, y_n)
est_n = np.sqrt(gp_good.kernel_.k2.noise_level)''',
                '''No WhiteKernel : RMSE=0.689 | learned ell=0.000
With WhiteKernel: RMSE=0.145 | est_n=0.126 (0.200)''',
                badge="CELL 24", accent=CORAL, font_size=11.8,
            ),
            "NOISE SEPARATION",
            "Omitting WhiteKernel collapses lengthscale (ℓ → 0.000), interpolates noisy outliers (RMSE = 0.689), and destroys uncertainty calibration.",
            "看 Cell 24 这组鲜明反例！在 25 个注入 0.200 高斯噪声的数据点上，如果不加 WhiteKernel，只给微弱的 alpha=1e-6，MLE 会把长度尺度 ell 一路压成 0.000，强行穿过每一个噪点，真实曲线 RMSE 飙升到 0.689 且把观测点处误差棒压成零！加上 WhiteKernel 后，模型无需人工告知噪声大小，自动学出 0.126 的噪声地板，真实 RMSE 骤降到 0.145。",
            11, total,
        ),
        split_slide(
            "Pitfalls: Bad Lengthscale ℓ, Extrapolation & O(n³)",
            fig_12_pitfalls(),
            code_panel(
                "04a · Lengthscale Counterexamples (Cell 22)",
                '''ELL_LIST = [0.15, 1.2, 8.0]
for ell in ELL_LIST:
    gp = GaussianProcessRegressor(
        kernel=C(1.0) * RBF(length_scale=ell),
        alpha=0.01, optimizer=None, random_state=42,
    ).fit(X_obs_1d, y_obs_1d)
    mu_f, _ = gp.predict(X_plot, return_std=True)
    _, s52 = gp.predict([[5.2]], return_std=True)
    y_true = np.sin(X_plot.ravel())
    rmse = root_mean_squared_error(y_true, mu_f)
    lml = gp.log_marginal_likelihood()
    print(
        f"ell={ell:4.2f} RMSE={rmse:.3f} "
        f"LML={lml:+.2f}"
    )''',
                '''ell=0.15 | RMSE=0.574 | LML=-6.14  | s(5.2)=1.000
ell=1.20 | RMSE=0.406 | LML=-4.59  | s(5.2)=0.947
ell=8.00 | RMSE=0.818 | LML=-16.70 | s(5.2)=0.087''',
                badge="CELL 22", accent=CORAL, font_size=11.6,
            ),
            "PITFALL ALERT",
            "Too small ℓ (0.15) memorizes needles; too large ℓ (8.0) gives dangerously narrow σ(5.2) = 0.087 in blank gaps—plus O(n³) limits N < 2,000.",
            "除了不加 WhiteKernel，还有三个经典工程坑：第一，长度尺度 ell 设成 0.15 太短视，退化成针尖记忆，RMSE=0.574、LML=-6.14；第二，更致命的是设成 8.0 过度僵硬，不但 RMSE 暴跌到 0.818、LML=-16.70，还会把空白窗口 x=5.2 的标准差虚假压窄到 0.087，骗你以为自己十拿九稳；第三，Cholesky 复杂度是 O(n 的立方)，样本量最好控制在两千条以内。",
            12, total,
        ),
        split_slide(
            "17D Tabular GPR & Native Applicability Domain",
            fig_13_17d_ad(),
            code_panel(
                "04a · 17D GPR & Out-of-Domain Probes",
                '''sc = StandardScaler().fit(X_tr_g)
kern = C(1.0)*Matern(2.0, nu=1.5) + WhiteKernel(0.5)
gpr_17 = GaussianProcessRegressor(
    kernel=kern, normalize_y=True, random_state=42
).fit(sc.transform(X_tr_g), y_tr_g)

mu_te, std_te = gpr_17.predict(
    sc.transform(X_te_g), return_std=True
)
q90 = np.quantile(std_te, 0.90)
for name, feat in probes:
    xf = sc.transform([feat])
    m, s = gpr_17.predict(xf, return_std=True)
    tag = "OK" if s[0] < q90 else "ALERT! OOD"
    print(f"{name}: {m[0]:+.2f}±{s[0]:.2f} {tag}")''',
                '''500-mol GPR | RMSE = 1.358 | r(std, 1-NN) = 0.972
Aspirin : -2.00 ± 0.86 | OK
C8-BTBT : -7.68 ± 1.83 | ALERT! OOD
Rubrene : -7.10 ± 2.57 | ALERT! OOD''',
                badge="CELLS 27–30", accent=CORAL, font_size=11.6,
            ),
            "NATIVE AD",
            "Without writing any k-NN detector, Matérn-GPR σ(x) correlates r = 0.972 with 1-NN distance and flags C8-BTBT and Rubrene automatically.",
            "第四部分把 GPR 搬上 17 维 AqSolDB 理化特征表：仅用 500 个训练分子，测试集 RMSE 为 1.358，并且后验不确定度与 17 维最近邻距离的相关系数高达 r=0.972！探针测试中，常规药物阿司匹林的 sigma 只有 0.86；而越界有机半导体 C8-BTBT 和红荧烯的 sigma 自动飙红到 1.83 和 2.57 触发预警！下方校准与随堂练习 04a-3 的不确定性拒识检验也证实：低 σ 半数样本 RMSE 仅为 1.003，高 σ 半数高达 1.637；在 600/300 划分下只保留最自信前 20% 分子时 MAE 从 0.844 降至 0.609（r=0.927）。",
            13, total,
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 04a",
            [
                ("01 · BAYES", "Belief & Collinearity", ["Sequential re-tests beat trap", "GaussianNB AUC = 0.881", "87.1% extreme P warning"], NAVY),
                ("02 · GP & KERNELS", "Cholesky & Kinks", ["cho_factor / cho_solve fit", "Matérn ν=1.5 wins kink (0.049)", "+ WhiteKernel absorbs σ_n"], CORAL),
                ("03 · MLE & PITFALLS", "Noise & Lengthscale", ["No WhiteKernel -> RMSE 0.689", "ℓ=0.15/1.2/8.0 LML check", "O(n³) cost suits N < 2,000"], NAVY),
                ("04 · NATIVE AD", "Calibrated Trust", ["r(σ, 1-NN dist) = 0.972", "Flags C8-BTBT & Rubrene", "Ex 04a-3: 1.003 vs 1.637"], CORAL),
            ],
            "NEXT LECTURE · 04b",
            "04b_bayesian_optimization_and_sdl.ipynb — PI / EI / UCB, Buchwald–Hartwig 3,955 Reactions, Bayesian HPO, Pareto HV & Parallel SDL",
            "PRACTICE (EXERCISES 04a-1..3)",
            "Complete 04a-1 (sequential >95%), 04a-2 (kernels & 4-pt infill -77.6%), and 04a-3 (Confidence–Error Rejection Curve) before 04b.",
            "04a 节我们从贝叶斯序贯更新与 GaussianNB 过度自信诊断出发，手写了 Cholesky 高斯过程后验，剖析了相变折角核函数、不加 WhiteKernel 与长度尺度失调反例，并验证了 17 维原生适用域预警。课后请依次完成 04a-1、04a-2 和 04a-3 三道随堂练习，下一节 04b 正式开启贝叶斯优化与自动驾驶实验室实战！",
            14, total,
        ),
    ]

    html_text = render_deck_html(
        "04a · Bayesian Inference & Gaussian Processes — AI for Materials Science",
        "Slide Overview · 04a Bayesian Inference & GPR",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} chars, {total} slides)")


if __name__ == "__main__":
    main()
