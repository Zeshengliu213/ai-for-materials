#!/usr/bin/env python3
"""Build 04b · Bayesian Optimization & Self-Driving Labs HTML Slide Deck (oe-course-slides style)."""
import sys
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import norm
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler

try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except Exception:
    from sklearn.ensemble import HistGradientBoostingRegressor
    HAS_XGB = False

warnings.filterwarnings("ignore", category=ConvergenceWarning)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oe_html_engine import (
    NAVY, NAVY_MID, NAVY_TINT, CORAL, CORAL_MID, CORAL_TINT, INK, MUTED, BORDER, WHITE,
    code_panel, svg_wrap, svg_card,
    cover_slide, roadmap_slide, section_divider_slide, split_slide, summary_slide, render_deck_html,
)

OUT_HTML = Path(__file__).resolve().parent / "index.html"
PARTS = [
    (1, "01 · BO Loop & Acq"),
    (2, "02 · Catalysis & HPO"),
    (3, "03 · Pareto & HV"),
    (4, "04 · Parallel SDL"),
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


def hidden_process(x):
    return (
        1.18 * np.exp(-0.5 * ((x - 2.1) / 0.8) ** 2)
        + 1.72 * np.exp(-0.5 * ((x - 8.2) / 1.1) ** 2)
    )


def acq_pi(mu, std, f_best, xi=0.01):
    z = np.divide(mu - f_best - xi, std, out=np.zeros_like(mu, dtype=float), where=std > 1e-9)
    return np.where(std > 1e-9, norm.cdf(z), 0.0)


def acq_ei(mu, std, f_best, xi=0.01):
    imp = mu - f_best - xi
    z = np.divide(imp, std, out=np.zeros_like(mu, dtype=float), where=std > 1e-9)
    return np.where(std > 1e-9, imp * norm.cdf(z) + std * norm.pdf(z), 0.0)


def acq_ucb(mu, std, kappa=2.0):
    return mu + kappa * std


# ── DATA-FAITHFUL VECTOR FIGURES FOR 04B ─────────────────────────────────────

def fig_04_bo_loop() -> str:
    b = []
    b.append(svg_card(
        12, 8, 696, 252,
        "4-Step Closed-Loop Bayesian Optimization Workflow",
        "Each new lab measurement updates the GPR surrogate and steers the next query",
        NAVY,
    ))
    steps = [
        ("STEP 1", "Init DoE", "5–10 seed points", "LHS / Medoid (03b)", NAVY, 28),
        ("STEP 2", "Fit GPR", "Compute μ(x), σ(x)", "Matérn + WhiteKernel", NAVY_MID, 198),
        ("STEP 3", "Max Acq(x)", "Score candidate pool", "PI / EI / UCB argmax", CORAL, 368),
        ("STEP 4", "Lab Test", "Synthesize x_next", "Append (x, y) &amp; loop", NAVY, 538),
    ]
    for tag, hd, l1, l2, col, sx in steps:
        b.append(f'<rect x="{sx}" y="78" width="152" height="122" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.4"/>')
        b.append(f'<text x="{sx+76}" y="100" text-anchor="middle" font-size="10.5" fill="{MUTED}">{tag}</text>')
        b.append(f'<text x="{sx+76}" y="122" text-anchor="middle" font-size="13.5" fill="{col}">{hd}</text>')
        b.append(f'<line x1="{sx+16}" y1="134" x2="{sx+136}" y2="134" stroke="{BORDER}" stroke-width="1"/>')
        b.append(f'<text x="{sx+76}" y="158" text-anchor="middle" font-size="11.5" fill="{INK}">{l1}</text>')
        b.append(f'<text x="{sx+76}" y="180" text-anchor="middle" font-size="10.5" fill="{MUTED}">{l2}</text>')

    b.append(f'<line x1="181" y1="139" x2="193" y2="139" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="351" y1="139" x2="363" y2="139" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<line x1="521" y1="139" x2="533" y2="139" stroke="{NAVY}" stroke-width="1.5" marker-end="url(#aNavy)"/>')

    b.append(f'<path d="M 614 202 L 614 232 L 274 232 L 274 206" fill="none" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="5 3" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="364" y="220" width="160" height="22" rx="4" fill="{WHITE}"/>')
    b.append(f'<text x="444" y="235" text-anchor="middle" font-size="11" fill="{CORAL}">Update dataset &amp; re-fit</text>')

    b.append(svg_card(
        12, 276, 696, 182,
        "Why Balance Exploitation (μ) and Exploration (σ)?",
        None, CORAL,
    ))
    strats = [
        ("Pure Exploitation", "argmax μ(x)", "Gets trapped in local peaks", CORAL, 28),
        ("Pure Exploration", "argmax σ(x)", "Wastes budget on corners", MUTED, 256),
        ("Bayesian Optimization", "argmax Acq(μ, σ)", "Finds global peak &lt;1% runs", NAVY, 484),
    ]
    for hd, eq, desc, col, sx in strats:
        fill = NAVY_TINT if col == NAVY else WHITE
        b.append(f'<rect x="{sx}" y="334" width="208" height="106" rx="8" fill="{fill}" fill-opacity="0.35" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{sx+104}" y="362" text-anchor="middle" font-size="13" fill="{col}">{hd}</text>')
        b.append(f'<text x="{sx+104}" y="388" text-anchor="middle" font-size="12.5" font-family="Consolas, monospace" fill="{INK}">{eq}</text>')
        b.append(f'<text x="{sx+104}" y="416" text-anchor="middle" font-size="11.5" fill="{MUTED}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_05_acq_functions() -> str:
    b = []
    grid = np.linspace(0, 10, 200).reshape(-1, 1)
    X_obs = np.array([[1.8], [2.4], [5.0]])
    y_obs = hidden_process(X_obs.ravel())
    kern = ConstantKernel(1.0) * Matern(1.0, nu=2.5)
    gp = GaussianProcessRegressor(kernel=kern, alpha=1e-5, random_state=42).fit(X_obs, y_obs)
    mu, std = gp.predict(grid, return_std=True)
    f_best = float(y_obs.max())

    b.append(svg_card(
        12, 8, 696, 206,
        "1D GPR Posterior on 3 Local Initial Observations (x = 1.8, 2.4, 5.0)",
        f"Current best f* = {f_best:.3f} · Wide uncertainty σ(x) remains on x ∈ [7, 10]",
        NAVY,
    ))
    ox, oy, pw, ph = 64, 186, 616, 112
    def px(v): return ox + (v / 10.0) * pw
    def py(v): return oy - ((v + 0.6) / 2.8) * ph

    xp = [px(v) for v in grid.ravel()]
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<path d="{band_to_path(xp, [py(m+1.96*s) for m, s in zip(mu, std)], [py(m-1.96*s) for m, s in zip(mu, std)])}" fill="{NAVY_TINT}" fill-opacity="0.65"/>')
    b.append(f'<path d="{pts_to_path(xp, [py(m) for m in mu])}" fill="none" stroke="{NAVY}" stroke-width="2.1"/>')
    b.append(f'<line x1="{ox}" y1="{py(f_best):.1f}" x2="{ox+pw}" y2="{py(f_best):.1f}" stroke="{CORAL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{ox+pw-6}" y="{py(f_best)-6:.1f}" text-anchor="end" font-size="10.5" fill="{CORAL}">f* = {f_best:.2f}</text>')
    for xo, yo in zip(X_obs.ravel(), y_obs):
        b.append(f'<circle cx="{px(xo):.1f}" cy="{py(yo):.1f}" r="4.5" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.2"/>')
    b.append(f'<text x="{px(8.3):.1f}" y="{oy-ph+16}" text-anchor="middle" font-size="11" fill="{NAVY}">High σ(x) unexplored zone</text>')

    pi_v = acq_pi(mu, std, f_best, xi=0.01)
    ei_v = acq_ei(mu, std, f_best, xi=0.01)
    ucb_v = acq_ucb(mu, std, kappa=2.0)

    b.append(svg_card(
        12, 226, 696, 232,
        "Computed Step 0 Acquisition Profiles: PI(x), EI(x) &amp; UCB(x)",
        f"PI peak={grid[np.argmax(pi_v),0]:.2f} (local) | EI peak={grid[np.argmax(ei_v),0]:.2f} | UCB peak={grid[np.argmax(ucb_v),0]:.2f}",
        CORAL,
    ))

    def norm01(arr):
        mn, mx = float(arr.min()), float(arr.max())
        return (arr - mn) / max(mx - mn, 1e-9)

    oy2, ph2 = 382, 86
    def py2(v): return oy2 - v * ph2

    b.append(f'<line x1="{ox}" y1="{oy2}" x2="{ox+pw}" y2="{oy2}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{ox}" y1="{oy2}" x2="{ox}" y2="{oy2-ph2}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<path d="{pts_to_path(xp, [py2(v) for v in norm01(pi_v)])}" fill="none" stroke="{MUTED}" stroke-width="1.7" stroke-dasharray="4 3"/>')
    b.append(f'<path d="{pts_to_path(xp, [py2(v) for v in norm01(ucb_v)])}" fill="none" stroke="{NAVY}" stroke-width="1.9"/>')
    b.append(f'<path d="{pts_to_path(xp, [py2(v) for v in norm01(ei_v)])}" fill="none" stroke="{CORAL}" stroke-width="2.3"/>')

    pills = [
        ("PI(x) = Φ(Z)", "Conservative near f*", MUTED, 44),
        ("EI(x) = (μ−f*−ξ)Φ(Z)+σφ(Z)", "Gold standard balance", CORAL, 240),
        ("UCB(x) = μ + κ·σ", "Optimistic (κ=2.0)", NAVY, 488),
    ]
    for idx, (f_txt, sub_txt, col, lx) in enumerate(pills):
        w = 180 if idx != 1 else 232
        b.append(f'<rect x="{lx}" y="394" width="{w}" height="48" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.1"/>')
        b.append(f'<text x="{lx+w/2:.1f}" y="414" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{col}">{f_txt}</text>')
        b.append(f'<text x="{lx+w/2:.1f}" y="432" text-anchor="middle" font-size="10.5" fill="{MUTED}">{sub_txt}</text>')
    return svg_wrap("\n".join(b))


def fig_06_bimodal_counterexample() -> str:
    b = []
    grid = np.linspace(0, 10, 200).reshape(-1, 1)
    X_init = np.array([[1.8], [2.4], [5.0]])
    y_init = hidden_process(X_init.ravel())
    kern = ConstantKernel(1.0) * Matern(1.0, nu=2.5)

    # Top card: 6-step GP-EI trajectory (04b Cell 10)
    Xo, yo = X_init.copy(), y_init.copy()
    traj = []
    for step in range(1, 7):
        gp = GaussianProcessRegressor(kernel=kern, alpha=1e-5, random_state=42).fit(Xo, yo)
        mu, std = gp.predict(grid, return_std=True)
        nx = grid[int(np.argmax(acq_ei(mu, std, float(yo.max()), xi=0.01)))]
        ny = float(hidden_process(nx[0]))
        traj.append((step, float(nx[0]), ny))
        Xo = np.vstack([Xo, nx])
        yo = np.append(yo, ny)

    b.append(svg_card(
        12, 8, 696, 212,
        "1D Bimodal Escape: GP-EI Jumps Local Peak (2.1) → Global Peak (8.14→1.718)",
        "Cell 10: Step 1 (0.00) &amp; Step 3 (10.0) shrink edges → Step 4 hits 8.14 (1.718 ★)",
        NAVY,
    ))
    ox, oy, pw, ph = 64, 198, 610, 114
    def px(v): return ox + (v / 10.0) * pw
    def py(v): return oy - (v / 2.0) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    xp = [px(v) for v in grid.ravel()]
    b.append(f'<path d="{pts_to_path(xp, [py(v) for v in hidden_process(grid.ravel())])}" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="4 3"/>')

    b.append(f'<text x="{px(2.1):.1f}" y="{py(1.18)-22:.1f}" text-anchor="middle" font-size="10.5" fill="{NAVY}">Local (2.1, 1.18)</text>')
    b.append(f'<text x="{px(8.14):.1f}" y="{py(1.72)-22:.1f}" text-anchor="middle" font-size="10.5" fill="{CORAL}">Global (8.14, 1.718 ★)</text>')

    for xi in [1.8, 2.4, 5.0]:
        b.append(f'<circle cx="{px(xi):.1f}" cy="{py(float(hidden_process(xi))):.1f}" r="4.6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.8"/>')

    # Clean non-overlapping positions for Steps 1..6 (0.00, 2.11, 10.00, 8.14, 7.54, 8.49)
    # Place circles 1..6 and put text labels well clear of all circles
    lbl_pos = {
        1: (px(0.0) + 32, py(0.038) - 10, "#1:0.00"),
        3: (px(10.0) - 34, py(0.451) - 12, "#3:10.0"),
        4: (px(8.14) - 4, py(1.718) + 22, "#4:8.14"),
    }
    for step, xq, yq in traj:
        cx, cy = px(xq), py(yq)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.5" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx:.1f}" y="{cy+3.5:.1f}" text-anchor="middle" font-size="9.5" fill="{WHITE}">{step}</text>')
        if step in lbl_pos:
            tx, ty, txt = lbl_pos[step]
            b.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{CORAL}">{txt}</text>')

    for xv in [0, 2, 4, 6, 8, 10]:
        b.append(f'<text x="{px(xv):.1f}" y="{oy+14}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{xv}</text>')

    # Bottom card: 5-strategy 10-round counterexample (04b Cell 12)
    b.append(svg_card(
        12, 234, 696, 224,
        "10-Round Counterexample: 5 Strategies (Cell 12)",
        "Pure Exploit (κ=0.0) &amp; Greedy PI (ξ=0.0) freeze at 1.180; balanced EI / UCB escape!",
        CORAL,
    ))
    strategies = [
        ("UCB κ=0.0 (trap)", lambda m, s, yb: m, MUTED, "4 3"),
        ("PI ξ=0.0 (trap)",  lambda m, s, yb: acq_pi(m, s, yb, xi=0.0), BORDER, "2 2"),
        ("std-only (edges)", lambda m, s, yb: s, NAVY_MID, "6 3"),
        ("EI ξ=0.01 ★",      lambda m, s, yb: acq_ei(m, s, yb, xi=0.01), CORAL, ""),
        ("UCB κ=2.0 ★",      lambda m, s, yb: acq_ucb(m, s, kappa=2.0), NAVY, ""),
    ]
    cx0, cy0, cw, ch = 64, 424, 344, 128
    def cpx(it): return cx0 + (it / 10.0) * cw
    def cpy(v): return cy0 - ((v - 1.0) / 0.82) * ch

    b.append(f'<line x1="{cx0}" y1="{cy0}" x2="{cx0+cw}" y2="{cy0}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{cx0}" y1="{cy0}" x2="{cx0}" y2="{cy0-ch}" stroke="{INK}" stroke-width="1.2"/>')
    for yv in [1.2, 1.4, 1.6, 1.72]:
        b.append(f'<line x1="{cx0}" y1="{cpy(yv):.1f}" x2="{cx0+cw}" y2="{cpy(yv):.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{cx0-8}" y="{cpy(yv)+3.5:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{yv:.2f}</text>')
    for it in [0, 2, 4, 6, 8, 10]:
        b.append(f'<text x="{cpx(it):.1f}" y="{cy0+14}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{it}</text>')
    b.append(f'<text x="{cx0+cw/2}" y="452" text-anchor="middle" font-size="10.5" fill="{INK}">BO Iteration (0 = init best 1.100)</text>')

    results = []
    iters = np.arange(11)
    for label, fn, col, dash in strategies:
        Xs, ys = X_init.copy(), y_init.copy()
        hist = [float(ys.max())]
        for _ in range(10):
            gp = GaussianProcessRegressor(kernel=kern, alpha=1e-5, random_state=42).fit(Xs, ys)
            m, s = gp.predict(grid, return_std=True)
            nx = grid[int(np.argmax(fn(m, s, float(ys.max()))))]
            Xs = np.vstack([Xs, nx])
            ys = np.append(ys, float(hidden_process(nx[0])))
            hist.append(float(ys.max()))
        results.append((label, float(ys.max()), col, dash))
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        b.append(f'<path d="{pts_to_path([cpx(i) for i in iters], [cpy(v) for v in hist])}" fill="none" stroke="{col}" stroke-width="2.0"{dash_attr}/>')

    # Clean legend box on right side
    b.append(f'<rect x="424" y="294" width="268" height="148" rx="7" fill="{WHITE}" stroke="{BORDER}" stroke-width="1"/>')
    b.append(f'<text x="438" y="314" font-size="11" fill="{INK}">Strategy → 10-Step Best y</text>')
    for idx, (label, best_v, col, dash) in enumerate(results):
        ry = 336 + idx * 21
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        b.append(f'<line x1="438" y1="{ry-4}" x2="464" y2="{ry-4}" stroke="{col}" stroke-width="2.1"{dash_attr}/>')
        txt_col = col if col != BORDER else MUTED
        b.append(f'<text x="472" y="{ry}" font-size="10.5" font-family="Consolas, monospace" fill="{txt_col}">{label:17s} {best_v:.3f}</text>')
    return svg_wrap("\n".join(b))


def fig_08_bh_5seed_guardrails() -> str:
    bh = pd.read_csv(find_data_file("bh-reactions.csv"))
    X_bh = OneHotEncoder(sparse_output=False).fit_transform(bh[["ligand", "additive", "base", "aryl halide"]])
    y_bh = bh["yield"].values

    curves = {"Random": [], "GP-EI": [], "GP-UCB": []}
    for sd in range(5):
        rng_s = np.random.default_rng(sd)
        init_idx = list(rng_s.choice(len(bh), size=5, replace=False))
        rand_pool = list(init_idx) + list(rng_s.choice(np.setdiff1d(np.arange(len(bh)), init_idx), size=20, replace=False))
        curves["Random"].append([float(y_bh[rand_pool[:k]].max()) for k in range(5, 26)])
        for strat in ("GP-EI", "GP-UCB"):
            obs_idx = list(init_idx)
            hist = [float(y_bh[obs_idx].max())]
            for _ in range(20):
                gp_bh = GaussianProcessRegressor(
                    kernel=ConstantKernel(1.0) * Matern(1.0, nu=1.5) + WhiteKernel(1.0),
                    normalize_y=True, random_state=sd,
                ).fit(X_bh[obs_idx], y_bh[obs_idx])
                mu_b, std_b = gp_bh.predict(X_bh, return_std=True)
                sc = acq_ei(mu_b, std_b, float(y_bh[obs_idx].max()), xi=0.5) if strat == "GP-EI" else acq_ucb(mu_b, std_b, kappa=2.0)
                sc[obs_idx] = -np.inf
                obs_idx.append(int(np.argmax(sc)))
                hist.append(float(y_bh[obs_idx].max()))
            curves[strat].append(hist)

    b = []
    # Top card: 4-component combinatorial space
    b.append(svg_card(
        12, 8, 696, 128,
        "Buchwald–Hartwig Space (3,955 × 44 One-Hot) · >90% Yield = Only 1.8% of Pool",
        "4 Ligands × 22 Additives × 3 Bases × 15 Aryl Halides · Mean yield 33.1%, Median 28.8%",
        NAVY,
    ))
    comps = [("4 Ligands", NAVY, 28), ("22 Additives", NAVY_MID, 166), ("3 Bases", CORAL, 304), ("15 Halides", NAVY, 442)]
    for txt, col, cx in comps:
        b.append(f'<rect x="{cx}" y="70" width="118" height="50" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx+59}" y="100" text-anchor="middle" font-size="12" fill="{col}">{txt}</text>')
    b.append(f'<line x1="564" y1="95" x2="586" y2="95" stroke="{CORAL}" stroke-width="1.5" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="592" y="70" width="98" height="50" rx="7" fill="{CORAL_TINT}" fill-opacity="0.5" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="641" y="92" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{CORAL}">3,955</text>')
    b.append(f'<text x="641" y="110" text-anchor="middle" font-size="10.5" fill="{INK}">44-D pool</text>')

    # Bottom-left card: Genuine 5-seed convergence plot
    b.append(svg_card(
        12, 150, 416, 308,
        "5-Seed Convergence (25 Runs = 0.63% Budget)",
        "Mean best-so-far yield across 5 seeds (5 init + 20 BO)",
        CORAL,
    ))
    ox, oy, pw, ph = 66, 398, 336, 164
    def px(step): return ox + ((step - 5.0) / 20.0) * pw
    def py(yld): return oy - ((yld - 45.0) / 57.0) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for yv in [50, 65, 80, 95]:
        b.append(f'<line x1="{ox}" y1="{py(yv):.1f}" x2="{ox+pw}" y2="{py(yv):.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-8}" y="{py(yv)+3.5:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{yv}%</text>')
    for sv in [5, 10, 15, 20, 25]:
        b.append(f'<text x="{px(sv):.1f}" y="{oy+15}" text-anchor="middle" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">{sv}</text>')
    b.append(f'<text x="{ox+pw/2}" y="438" text-anchor="middle" font-size="11" fill="{INK}">Total Reactions Evaluated (out of 3,955)</text>')

    steps = np.arange(5, 26)
    styles = [
        ("Random", MUTED, "4 3"),
        ("GP-UCB", NAVY, ""),
        ("GP-EI",  CORAL, ""),
    ]
    for name, col, dash in styles:
        arr = np.array(curves[name])
        mean_c = arr.mean(axis=0)
        std_c = arr.std(axis=0)
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        b.append(f'<path d="{pts_to_path([px(s) for s in steps], [py(v) for v in mean_c])}" fill="none" stroke="{col}" stroke-width="2.2"{dash_attr}/>')
        end_m, end_s = float(mean_c[-1]), float(std_c[-1])
        # Label end values cleanly
        dy = {"GP-EI": -6, "GP-UCB": 6, "Random": 4}[name]
        b.append(f'<text x="{px(25)-4:.1f}" y="{py(end_m)+dy:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{col}">{name} {end_m:.1f}±{end_s:.1f}%</text>')

    # Bottom-right card: EDBO + 4 Guardrails
    b.append(svg_card(
        442, 150, 266, 308,
        "EDBO &amp; BO Guardrails",
        "Shields et al., Nature 590 (2021)",
        NAVY,
    ))
    guard_items = [
        ("EDBO vs. Chemists", "Beat 50 organic chemists on BH", CORAL),
        ("1. Mask Tested Pool", "sc[obs_idx] = -np.inf (not -1!)", NAVY),
        ("2. Cold-Start &amp; Noise", "LHS/Medoid DoE + WhiteKernel", NAVY),
        ("3. High-D &amp; Scaling", "d ≤ 20 / PCA · StandardScaler", CORAL),
    ]
    for idx, (hd, desc, col) in enumerate(guard_items):
        gy = 216 + idx * 58
        b.append(f'<rect x="456" y="{gy}" width="238" height="48" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.1"/>')
        b.append(f'<text x="468" y="{gy+19}" font-size="11.5" fill="{col}">{hd}</text>')
        b.append(f'<text x="468" y="{gy+37}" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{desc}</text>')
    return svg_wrap("\n".join(b))


def fig_09_bayesian_hpo() -> str:
    df_raw = pd.read_csv(find_data_file("solubility.csv"))
    fcols = [
        "MolWt", "MolLogP", "MolMR", "HeavyAtomCount", "NumHAcceptors", "NumHDonors",
        "NumHeteroatoms", "NumRotatableBonds", "NumValenceElectrons", "NumAromaticRings",
        "NumSaturatedRings", "NumAliphaticRings", "RingCount", "TPSA", "LabuteASA",
        "BalabanJ", "BertzCT",
    ]
    df_sol = df_raw[~df_raw["SMILES"].str.contains(r"\.", na=False)].dropna(subset=fcols + ["Solubility"]).reset_index(drop=True)
    rng_hp = np.random.default_rng(42)
    idx_sub = rng_hp.choice(len(df_sol), size=900, replace=False)
    X_hpo, y_hpo = df_sol.iloc[idx_sub][fcols].values, df_sol.iloc[idx_sub]["Solubility"].values
    X_hp_tr, X_hp_val, y_hp_tr, y_hp_val = train_test_split(X_hpo, y_hpo, test_size=300, random_state=42)

    grid_params = [
        (n_est, depth, lr, sub_r)
        for n_est in [40, 80, 120, 180, 240]
        for depth in [2, 4, 6]
        for lr in [0.02, 0.04, 0.08, 0.12, 0.20, 0.30]
        for sub_r in [0.6, 0.8, 1.0]
    ]
    X_hp_raw = np.array(grid_params, dtype=float)
    X_hp_norm = StandardScaler().fit_transform(np.column_stack([
        X_hp_raw[:, 0], X_hp_raw[:, 1], np.log10(X_hp_raw[:, 2]), X_hp_raw[:, 3]
    ]))

    cache = {}
    def eval_cfg(idx: int) -> float:
        if idx in cache:
            return cache[idx]
        ne, d, lr, sr = grid_params[idx]
        if HAS_XGB:
            m = XGBRegressor(
                n_estimators=int(ne), max_depth=int(d), learning_rate=float(lr),
                subsample=float(sr), colsample_bytree=0.85, random_state=42, n_jobs=1, verbosity=0,
            )
        else:
            m = HistGradientBoostingRegressor(max_iter=int(ne), max_depth=int(d), learning_rate=float(lr), random_state=42)
        m.fit(X_hp_tr, y_hp_tr)
        val = float(root_mean_squared_error(y_hp_val, m.predict(X_hp_val)))
        cache[idx] = val
        return val

    N_TRIALS = 18
    rng_b = np.random.default_rng(7)
    init_hp = list(rng_b.choice(len(grid_params), size=5, replace=False))
    rand_hp = list(init_hp) + list(rng_b.choice(np.setdiff1d(np.arange(len(grid_params)), init_hp), size=N_TRIALS - 5, replace=False))
    rand_scores = [eval_cfg(i) for i in rand_hp]
    rand_best = np.minimum.accumulate(rand_scores)

    bo_hp = list(init_hp)
    bo_scores = [eval_cfg(i) for i in bo_hp]
    for _ in range(N_TRIALS - 5):
        y_neg = -np.array(bo_scores)
        gp_hp = GaussianProcessRegressor(
            ConstantKernel(1.0) * Matern(1.0, nu=1.5) + WhiteKernel(1e-3),
            normalize_y=True, random_state=42,
        ).fit(X_hp_norm[bo_hp], y_neg)
        mh, sh = gp_hp.predict(X_hp_norm, return_std=True)
        eh = acq_ei(mh, sh, float(y_neg.max()), xi=0.01)
        eh[bo_hp] = -np.inf
        nxt = int(np.argmax(eh))
        bo_hp.append(nxt)
        bo_scores.append(eval_cfg(nxt))
    bo_best = np.minimum.accumulate(bo_scores)
    best_idx = int(np.argmin(bo_scores))
    best_cfg = grid_params[bo_hp[best_idx]]

    b = []
    # Top-left card: Convergence comparison
    b.append(svg_card(
        12, 8, 416, 286,
        "Bayesian HPO vs. Random (18 / 270 = 6.7%)",
        f"XGBRegressor on AqSolDB (600/300): {rand_best[-1]:.4f} → {bo_best[-1]:.4f}",
        NAVY,
    ))
    ox, oy, pw, ph = 66, 250, 340, 166
    def px(t): return ox + ((t - 1.0) / 17.0) * pw
    ymin = min(float(bo_best.min()), float(rand_best.min())) - 0.03
    ymax = max(float(bo_best.max()), float(rand_best.max())) + 0.03
    def py(r): return oy - ((r - ymin) / max(ymax - ymin, 1e-6)) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.2"/>')
    for rv in np.linspace(ymin + 0.02, ymax - 0.02, 4):
        b.append(f'<line x1="{ox}" y1="{py(rv):.1f}" x2="{ox+pw}" y2="{py(rv):.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-8}" y="{py(rv)+3.5:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{rv:.2f}</text>')
    for tv in [1, 5, 10, 15, 18]:
        b.append(f'<text x="{px(tv):.1f}" y="{oy+15}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{tv}</text>')
    b.append(f'<text x="{ox+pw/2}" y="280" text-anchor="middle" font-size="10.5" fill="{INK}">Evaluated Trials (out of 270 configs)</text>')

    trials = np.arange(1, N_TRIALS + 1)
    b.append(f'<path d="{pts_to_path([px(t) for t in trials], [py(v) for v in rand_best])}" fill="none" stroke="{MUTED}" stroke-width="1.9" stroke-dasharray="5 3"/>')
    b.append(f'<path d="{pts_to_path([px(t) for t in trials], [py(v) for v in bo_best])}" fill="none" stroke="{CORAL}" stroke-width="2.3"/>')
    b.append(f'<text x="{px(18)-4:.1f}" y="{py(rand_best[-1])-8:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{MUTED}">Random {rand_best[-1]:.4f}</text>')
    b.append(f'<text x="{px(18)-4:.1f}" y="{py(bo_best[-1])+14:.1f}" text-anchor="end" font-size="10" font-family="Consolas, monospace" fill="{CORAL}">GP-EI {bo_best[-1]:.4f} ★</text>')

    # Top-right card: Explored lr vs depth
    b.append(svg_card(
        442, 8, 266, 286,
        "Explored Space (lr vs depth)",
        f"Best: ({best_cfg[0]}, {best_cfg[1]}, {best_cfg[2]}, {best_cfg[3]})",
        CORAL,
    ))
    sx0, sy0, sw, sh = 486, 246, 200, 160
    def spx(lr): return sx0 + ((np.log10(lr) - np.log10(0.015)) / (np.log10(0.38) - np.log10(0.015))) * sw
    def spy(d): return sy0 - ((d - 1.2) / 5.6) * sh

    b.append(f'<line x1="{sx0}" y1="{sy0}" x2="{sx0+sw}" y2="{sy0}" stroke="{INK}" stroke-width="1.1"/>')
    b.append(f'<line x1="{sx0}" y1="{sy0}" x2="{sx0}" y2="{sy0-sh}" stroke="{INK}" stroke-width="1.1"/>')
    for dv in [2, 4, 6]:
        b.append(f'<text x="{sx0-8}" y="{spy(dv)+3.5:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{dv}</text>')
    for lrv in [0.02, 0.08, 0.30]:
        b.append(f'<text x="{spx(lrv):.1f}" y="{sy0+15}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{lrv}</text>')
    b.append(f'<text x="{sx0+sw/2}" y="280" text-anchor="middle" font-size="10.5" fill="{INK}">log10(learning_rate)</text>')

    jit = np.linspace(-0.22, 0.22, N_TRIALS)
    for k, (idx_c, sc_v) in enumerate(zip(bo_hp, bo_scores)):
        _, d_c, lr_c, _ = grid_params[idx_c]
        cx_p = spx(lr_c) + (k % 3 - 1) * 4.5
        cy_p = spy(d_c + jit[k] * 0.6)
        is_best = (k == best_idx)
        col = CORAL if is_best else NAVY_MID
        r = 6.2 if is_best else 4.2
        b.append(f'<circle cx="{cx_p:.1f}" cy="{cy_p:.1f}" r="{r}" fill="{col}" fill-opacity="0.85" stroke="{WHITE}" stroke-width="1"/>')
        if is_best:
            b.append(f'<text x="{cx_p+10:.1f}" y="{cy_p+15:.1f}" font-size="10" font-family="Consolas, monospace" fill="{CORAL}">★ 1.2618</text>')

    # Bottom card: How Bayesian HPO reuses the BO skeleton
    b.append(svg_card(
        12, 308, 696, 150,
        "How Bayesian HPO Reuses the Exact Same BO Skeleton",
        None, NAVY,
    ))
    hpo_steps = [
        ("1. 4D Hyperparam Grid", "5×3×6×3 = 270 configs", "Only 18 trials (6.7% budget)", NAVY, 28),
        ("2. Log-Scale Inputs", "np.log10(lr) + Scaler", "Smooth distance in log-lr", CORAL, 256),
        ("3. Maximize −RMSE", "y_neg = -np.array(rmse)", "Matern(1.5) + White(1e-3)", NAVY, 484),
    ]
    for hd, l1, l2, col, gx in hpo_steps:
        b.append(f'<rect x="{gx}" y="362" width="208" height="80" rx="7" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{gx+104}" y="388" text-anchor="middle" font-size="12" fill="{col}">{hd}</text>')
        b.append(f'<text x="{gx+104}" y="410" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{INK}">{l1}</text>')
        b.append(f'<text x="{gx+104}" y="430" text-anchor="middle" font-size="10.5" fill="{MUTED}">{l2}</text>')
    return svg_wrap("\n".join(b))


def fig_11_pareto_hv() -> str:
    films = pd.DataFrame({
        "Film": ["ITO", "AZO", "FTO", "SnO2-A", "ZnO-B", "In2O3-C", "GZO", "SnO2-F2", "TiO2-Nb", "CdO-D", "ZnSnO", "IZO-E"],
        "Conductivity": [8500, 3200, 4800, 1500, 2900, 6200, 4100, 5300, 2100, 7400, 3600, 6800],
        "Bandgap_eV":   [3.60, 3.35, 3.85, 3.40, 3.20, 3.72, 3.48, 3.79, 3.28, 3.30, 3.68, 3.64],
    })
    Y_tco = films[["Conductivity", "Bandgap_eV"]].values

    def pareto_mask(Y):
        return np.array([not np.any(np.all(Y >= y_i, axis=1) & np.any(Y > y_i, axis=1)) for y_i in Y])

    def hypervolume_2d(Y_pts, ref):
        front = Y_pts[pareto_mask(Y_pts)]
        valid = front[(front[:, 0] > ref[0]) & (front[:, 1] > ref[1])]
        order = np.argsort(valid[:, 0])
        front_s = valid[order]
        hv, prev_x = 0.0, ref[0]
        for x_i, y_i in front_s:
            hv += (x_i - prev_x) * (y_i - ref[1])
            prev_x = x_i
        return float(hv)

    ref_pt = np.array([1000.0, 3.10])
    is_p = pareto_mask(Y_tco)
    hv_base = hypervolume_2d(Y_tco, ref_pt)
    hv_dom = hypervolume_2d(np.vstack([Y_tco, [4000.0, 3.50]]), ref_pt)
    hv_imp = hypervolume_2d(np.vstack([Y_tco, [7500.0, 3.80]]), ref_pt)

    b = []
    b.append(svg_card(
        12, 8, 696, 448,
        f"Pareto Front ({is_p.sum()}/12 TCO Champions) &amp; 2D Hypervolume (HV = {hv_base:.1f})",
        f"ref = [1000, 3.10] · +Dominated = {hv_dom:.1f} (invariant!) · +Winner = {hv_imp:.1f} (expands!)",
        NAVY,
    ))
    ox, oy, pw, ph = 84, 384, 594, 284
    def px(s): return ox + ((s - 800.0) / 8800.0) * pw
    def py(e): return oy - ((e - 3.05) / 0.96) * ph

    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+pw}" y2="{oy}" stroke="{INK}" stroke-width="1.3"/>')
    b.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-ph}" stroke="{INK}" stroke-width="1.3"/>')
    for sv in [2000, 4000, 6000, 8000]:
        b.append(f'<line x1="{px(sv):.1f}" y1="{oy-ph}" x2="{px(sv):.1f}" y2="{oy}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{px(sv):.1f}" y="{oy+18}" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{sv}</text>')
    for ev in [3.2, 3.4, 3.6, 3.8]:
        b.append(f'<line x1="{ox}" y1="{py(ev):.1f}" x2="{ox+pw}" y2="{py(ev):.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{ox-10}" y="{py(ev)+4:.1f}" text-anchor="end" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{ev:.1f}</text>')

    # Exact stepped Hypervolume polygon
    front_df = films[is_p].sort_values("Conductivity")
    fx, fy = front_df["Conductivity"].values, front_df["Bandgap_eV"].values
    poly_x = [ref_pt[0], fx[0]]
    poly_y = [fy[0], fy[0]]
    for i in range(1, len(fx)):
        poly_x.extend([fx[i - 1], fx[i]])
        poly_y.extend([fy[i], fy[i]])
    poly_x.extend([fx[-1], ref_pt[0]])
    poly_y.extend([ref_pt[1], ref_pt[1]])
    pts_str = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in zip(poly_x, poly_y))
    b.append(f'<polygon points="{pts_str}" fill="{NAVY_TINT}" fill-opacity="0.45" stroke="{NAVY_MID}" stroke-width="1" stroke-dasharray="4 3"/>')

    # Reference point marker
    rx, ry = px(ref_pt[0]), py(ref_pt[1])
    b.append(f'<rect x="{rx-5:.1f}" y="{ry-5:.1f}" width="10" height="10" fill="{INK}"/>')
    b.append(f'<text x="{rx+10:.1f}" y="{ry+4:.1f}" font-size="10.5" fill="{INK}">r_ref (1000, 3.10)</text>')

    # Pareto step line
    step_x = np.r_[ref_pt[0], fx]
    step_y = np.r_[fy[0], fy]
    step_pts = []
    for i in range(len(fx)):
        step_pts.append((px(fx[i]), py(fy[i])))
        if i + 1 < len(fx):
            step_pts.append((px(fx[i]), py(fy[i + 1])))
    # Draw smooth front connecting Pareto points
    b.append(f'<polyline points="{" ".join(f"{px(s):.1f},{py(e):.1f}" for s, e in zip(fx, fy))}" fill="none" stroke="{CORAL}" stroke-width="2.2"/>')

    # Non-overlapping label offsets for all 12 films
    dom_offsets = {
        "SnO2-A": (8, -6),
        "TiO2-Nb": (8, 4),
        "ZnO-B": (8, 12),
        "AZO": (-8, -8),
        "ZnSnO": (-8, -8),
        "GZO": (8, 10),
        "CdO-D": (-8, 14),
    }
    for _, row in films[~is_p].iterrows():
        nm, sv, ev = row["Film"], row["Conductivity"], row["Bandgap_eV"]
        cx, cy = px(sv), py(ev)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.8" fill="{WHITE}" stroke="{MUTED}" stroke-width="1.6"/>')
        dx, dy = dom_offsets[nm]
        anc = "end" if dx < 0 else "start"
        b.append(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anc}" font-size="10" fill="{MUTED}">{nm}</text>')

    front_offsets = {
        "FTO":     (-10, -10, "end"),
        "SnO2-F2": (10, -10, "start"),
        "In2O3-C": (10, -8, "start"),
        "IZO-E":   (-10, 14, "end"),
        "ITO":     (-8, -14, "end"),
    }
    for _, row in front_df.iterrows():
        nm, sv, ev = row["Film"], row["Conductivity"], row["Bandgap_eV"]
        cx, cy = px(sv), py(ev)
        b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.0" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.5"/>')
        dx, dy, anc = front_offsets[nm]
        b.append(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anc}" font-size="10.5" fill="{CORAL}">{nm} ({sv}, {ev:.2f})</text>')

    # Utopia direction in top-right corner well clear of all film labels
    b.append(f'<line x1="616" y1="126" x2="664" y2="92" stroke="{NAVY}" stroke-width="1.7" marker-end="url(#aNavy)"/>')
    b.append(f'<text x="610" y="106" text-anchor="end" font-size="10.5" fill="{NAVY}">Utopia (both higher)</text>')

    # HV value badge in top-left open region above SnO2-A / left of FTO
    b.append(f'<rect x="116" y="128" width="156" height="44" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.1"/>')
    b.append(f'<text x="194" y="147" text-anchor="middle" font-size="11" fill="{NAVY}">Dominated Area</text>')
    b.append(f'<text x="194" y="164" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">HV = {hv_base:.1f}</text>')

    b.append(f'<text x="{ox+pw/2}" y="434" text-anchor="middle" font-size="12" fill="{INK}">Electrical Conductivity σ (S/cm)</text>')
    b.append(f'<text x="34" y="{oy-ph/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 34 {oy-ph/2})">Optical Bandgap Eg (eV)</text>')
    return svg_wrap("\n".join(b))


def fig_13_kriging_believer() -> str:
    b = []
    grid = np.linspace(0, 10, 200).reshape(-1, 1)
    X_init = np.array([[1.8], [2.4], [5.0]])
    y_init = hidden_process(X_init.ravel())
    kern = ConstantKernel(1.0) * Matern(nu=2.5) + WhiteKernel(1e-4, noise_level_bounds=(1e-6, 1.0))

    gp0 = GaussianProcessRegressor(kernel=kern, normalize_y=True, random_state=42).fit(X_init, y_init)
    m0, s0 = gp0.predict(grid, return_std=True)
    naive = np.sort(grid[np.argsort(acq_ei(m0, s0, y_init.max()))[-4:]].ravel())
    min_naive = float(np.min(np.diff(naive)))

    X_kb, y_kb = X_init.copy(), y_init.copy()
    kb_idx, kb_pts = [], []
    for _ in range(4):
        gpk = GaussianProcessRegressor(kernel=kern, normalize_y=True, random_state=42).fit(X_kb, y_kb)
        mk, sk = gpk.predict(grid, return_std=True)
        eik = acq_ei(mk, sk, y_init.max())
        eik[kb_idx] = -np.inf
        idx = int(np.argmax(eik))
        kb_idx.append(idx)
        kb_pts.append(float(grid[idx, 0]))
        X_kb = np.vstack([X_kb, grid[idx]])
        y_kb = np.append(y_kb, mk[idx])
    kb_pts = sorted(kb_pts)
    min_kb = float(np.min(np.diff(kb_pts)))

    b.append(svg_card(
        12, 8, 696, 152,
        f"✗ Naive Top-4 EI: {np.round(naive, 2).tolist()} (Min Spacing = {min_naive:.2f})",
        "Taking top-4 EI without updating σ wastes 3 robotic synthesis wells on duplicates",
        CORAL,
    ))
    ox, pw = 66, 594
    def px(v): return ox + (v / 10.0) * pw
    b.append(f'<line x1="{ox}" y1="120" x2="{ox+pw}" y2="120" stroke="{INK}" stroke-width="1.2"/>')
    for xv in [0, 2, 4, 6, 8, 10]:
        b.append(f'<text x="{px(xv):.1f}" y="140" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{xv}</text>')
    for xw in naive:
        b.append(f'<circle cx="{px(xw):.1f}" cy="120" r="6" fill="{CORAL}" fill-opacity="0.7" stroke="{WHITE}" stroke-width="1"/>')
    b.append(f'<text x="200" y="96" font-size="11.5" fill="{CORAL}">All 4 wells stacked at x ∈ [0.00, 0.15]!</text>')

    b.append(svg_card(
        12, 174, 696, 176,
        f"✓ Kriging Believer 4-Well Batch: {[round(v, 2) for v in kb_pts]} (Min Spacing = {min_kb:.2f})",
        "Hallucinate y = μ(x_next) after each pick to collapse local σ and spread wells",
        NAVY,
    ))
    b.append(f'<line x1="{ox}" y1="294" x2="{ox+pw}" y2="294" stroke="{INK}" stroke-width="1.2"/>')
    for xv in [0, 2, 4, 6, 8, 10]:
        b.append(f'<text x="{px(xv):.1f}" y="314" text-anchor="middle" font-size="10.5" font-family="Consolas, monospace" fill="{MUTED}">{xv}</text>')
    for idx, xw in enumerate(kb_pts, 1):
        cx = px(xw)
        b.append(f'<circle cx="{cx:.1f}" cy="294" r="8" fill="{NAVY}" stroke="{WHITE}" stroke-width="1.4"/>')
        b.append(f'<text x="{cx:.1f}" y="298" text-anchor="middle" font-size="10" fill="{WHITE}">W{idx}</text>')
        b.append(f'<text x="{cx:.1f}" y="274" text-anchor="middle" font-size="11" font-family="Consolas, monospace" fill="{NAVY}">{xw:.2f}</text>')
    b.append(f'<text x="360" y="336" text-anchor="middle" font-size="11" fill="{NAVY}">Spreads 36× wider across left edge, local peak (2.11), global peak (8.19) &amp; 10.0!</text>')

    b.append(svg_card(
        12, 364, 696, 94,
        "Burger et al., Nature 583, 237–241 (2020): A Mobile Robotic Chemist",
        "BO-driven robot · 10D space · 8 continuous days · 688 exps → 6× higher H₂ evolution",
        CORAL,
    ))
    return svg_wrap("\n".join(b))


def fig_14_2d_sdl() -> str:
    def sdl_film_landscape(Tt: np.ndarray) -> np.ndarray:
        T, t = Tt[:, 0], Tt[:, 1]
        false_pk = 0.65 * np.exp(-0.5 * (((T - 125.0) / 16.0) ** 2 + ((t - 15.0) / 5.5) ** 2))
        true_pk  = 0.96 * np.exp(-0.5 * (((T - 195.0) / 14.0) ** 2 + ((t - 38.0) / 6.0) ** 2))
        return false_pk + true_pk

    T_ax = np.linspace(90.0, 230.0, 30)
    t_ax = np.linspace(5.0, 50.0, 30)
    TT_s, tt_s = np.meshgrid(T_ax, t_ax)
    X_sdl_raw = np.column_stack([TT_s.ravel(), tt_s.ravel()])
    X_sdl_norm = (X_sdl_raw - X_sdl_raw.min(0)) / (X_sdl_raw.max(0) - X_sdl_raw.min(0))
    y_sdl_true = sdl_film_landscape(X_sdl_raw)

    obs_wells = [70, 195, 365, 580]
    round_plates = []
    best_by_cycle = [float(y_sdl_true[obs_wells].max())]
    for _ in range(3):
        X_f, y_f = X_sdl_norm[obs_wells].copy(), y_sdl_true[obs_wells].copy()
        f_cur = float(y_f.max())
        pool = [i for i in range(len(X_sdl_raw)) if i not in obs_wells]
        plate = []
        for _ in range(4):
            gp_r = GaussianProcessRegressor(
                ConstantKernel(1.0) * Matern(0.25, nu=2.5), alpha=1e-5, random_state=42
            ).fit(X_f, y_f)
            mr, sr = gp_r.predict(X_sdl_norm[pool], return_std=True)
            pick = int(np.argmax(acq_ei(mr, sr, f_cur, xi=0.01)))
            chosen = pool.pop(pick)
            plate.append(chosen)
            X_f = np.vstack([X_f, X_sdl_norm[chosen]])
            y_f = np.append(y_f, mr[pick])
        obs_wells.extend(plate)
        round_plates.append(plate)
        best_by_cycle.append(float(y_sdl_true[obs_wells].max()))

    b = []
    # Top-left card: 30x30 heatmap + plate picks
    b.append(svg_card(
        12, 8, 396, 332,
        "2D SDL Window (30×30 T×t · 4 Wells × 3 Cycles)",
        "True efficiency heatmap + sequential robot plate trajectories",
        NAVY,
    ))
    hx, hy, hw, hh = 64, 294, 316, 212
    cw, ch = hw / 30.0, hh / 30.0
    ymax = float(y_sdl_true.max())
    Y_grid = y_sdl_true.reshape(30, 30)
    for r_i in range(30):
        for c_i in range(30):
            v = Y_grid[r_i, c_i] / ymax
            # Interpolate white -> soft navy tint -> deep navy/coral near peak
            if v < 0.6:
                f = v / 0.6
                red = int(248 - f * (248 - 180))
                grn = int(250 - f * (250 - 205))
                blu = int(252 - f * (252 - 232))
            else:
                f = (v - 0.6) / 0.4
                red = int(180 - f * (180 - 31))
                grn = int(205 - f * (205 - 78))
                blu = int(232 - f * (232 - 121))
            rx = hx + c_i * cw
            ry = hy - (r_i + 1) * ch
            b.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{cw+0.3:.1f}" height="{ch+0.3:.1f}" fill="#{red:02x}{grn:02x}{blu:02x}"/>')

    def ptx(T): return hx + ((T - 90.0) / 140.0) * hw
    def pty(t): return hy - ((t - 5.0) / 45.0) * hh

    b.append(f'<rect x="{hx}" y="{hy-hh}" width="{hw}" height="{hh}" fill="none" stroke="{INK}" stroke-width="1.1"/>')
    for Tv in [100, 140, 180, 220]:
        b.append(f'<text x="{ptx(Tv):.1f}" y="{hy+14}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{Tv}</text>')
    for tv in [10, 25, 40]:
        b.append(f'<text x="{hx-7}" y="{pty(tv)+3.5:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{tv}</text>')
    b.append(f'<text x="{hx+hw/2}" y="328" text-anchor="middle" font-size="10.5" fill="{INK}">Annealing Temperature T (°C)</text>')

    # Plot init & cycles
    for idx in obs_wells[:4]:
        T, t = X_sdl_raw[idx]
        b.append(f'<circle cx="{ptx(T):.1f}" cy="{pty(t):.1f}" r="4.2" fill="{WHITE}" stroke="{INK}" stroke-width="1.4"/>')
    cycle_styles = [(MUTED, 4.5), (NAVY, 5.0), (CORAL, 5.8)]
    for pl, (col, rad) in zip(round_plates, cycle_styles):
        for idx in pl:
            T, t = X_sdl_raw[idx]
            b.append(f'<circle cx="{ptx(T):.1f}" cy="{pty(t):.1f}" r="{rad}" fill="{col}" stroke="{WHITE}" stroke-width="1.2"/>')
    b.append(f'<text x="{ptx(125):.1f}" y="{pty(15)-10:.1f}" text-anchor="middle" font-size="9.5" fill="{INK}">Local (0.65)</text>')
    b.append(f'<text x="{ptx(195):.1f}" y="{pty(38)-12:.1f}" text-anchor="middle" font-size="9.5" fill="{WHITE}">Global (0.96 ★)</text>')

    # Top-right card: Cycle 0..3 convergence
    b.append(svg_card(
        422, 8, 286, 332,
        "SDL Plate Convergence",
        f"16 / 900 tested ({best_by_cycle[0]:.4f} → {best_by_cycle[-1]:.4f})",
        CORAL,
    ))
    cx0, cy0, cw0, ch0 = 474, 282, 212, 186
    def cpx(cy): return cx0 + (cy / 3.0) * cw0
    def cpy(eff): return cy0 - ((eff - 0.15) / 0.88) * ch0

    b.append(f'<line x1="{cx0}" y1="{cy0}" x2="{cx0+cw0}" y2="{cy0}" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="{cx0}" y1="{cy0}" x2="{cx0}" y2="{cy0-ch0}" stroke="{INK}" stroke-width="1.2"/>')
    for ev in [0.2, 0.4, 0.6, 0.8]:
        b.append(f'<line x1="{cx0}" y1="{cpy(ev):.1f}" x2="{cx0+cw0}" y2="{cpy(ev):.1f}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 3"/>')
        b.append(f'<text x="{cx0-7}" y="{cpy(ev)+3.5:.1f}" text-anchor="end" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">{ev:.1f}</text>')
    b.append(f'<line x1="{cx0}" y1="{cpy(ymax):.1f}" x2="{cx0+cw0}" y2="{cpy(ymax):.1f}" stroke="{NAVY}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    b.append(f'<text x="{cx0+cw0-4}" y="{cpy(ymax)-5:.1f}" text-anchor="end" font-size="9.5" fill="{NAVY}">Grid max {ymax:.3f}</text>')

    cxs = [cpx(i) for i in range(4)]
    cys = [cpy(v) for v in best_by_cycle]
    b.append(f'<path d="{pts_to_path(cxs, cys)}" fill="none" stroke="{CORAL}" stroke-width="2.4"/>')
    lbl_dy = [14, -10, -10, 15]
    for i, (x_c, y_c, val) in enumerate(zip(cxs, cys, best_by_cycle)):
        b.append(f'<circle cx="{x_c:.1f}" cy="{y_c:.1f}" r="5" fill="{CORAL}" stroke="{WHITE}" stroke-width="1.2"/>')
        anc = "start" if i == 0 else ("end" if i == 3 else "middle")
        b.append(f'<text x="{x_c:.1f}" y="{y_c+lbl_dy[i]:.1f}" text-anchor="{anc}" font-size="9.5" font-family="Consolas, monospace" fill="{CORAL}">{val:.4f}</text>')
        b.append(f'<text x="{x_c:.1f}" y="{cy0+15}" text-anchor="middle" font-size="9.5" font-family="Consolas, monospace" fill="{MUTED}">C{i}</text>')
    b.append(f'<text x="{cx0+cw0/2}" y="322" text-anchor="middle" font-size="10.5" fill="{INK}">Robot Plate Cycle (4 wells/cycle)</text>')

    # Bottom card: Sync vs Async SDL
    b.append(svg_card(
        12, 354, 696, 104,
        "Synchronous Batch vs. Asynchronous Multi-Fidelity SDL",
        "Kriging Believer seamlessly generalizes from fixed-plate batches to continuous robotics",
        NAVY,
    ))
    b.append(f'<rect x="28" y="408" width="320" height="38" rx="6" fill="{NAVY_TINT}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="1"/>')
    b.append(f'<text x="188" y="431" text-anchor="middle" font-size="11" fill="{NAVY}">Sync: wait for all 4 wells → update GP once</text>')
    b.append(f'<rect x="364" y="408" width="328" height="38" rx="6" fill="{CORAL_TINT}" fill-opacity="0.4" stroke="{CORAL}" stroke-width="1"/>')
    b.append(f'<text x="528" y="431" text-anchor="middle" font-size="11" fill="{CORAL}">Async: hallucinate μ(x_in_flight) while running</text>')
    return svg_wrap("\n".join(b))


# ── BUILD ALL 15 SLIDES ──────────────────────────────────────────────────────

def main():
    total = 15
    slides = [
        cover_slide(
            "AI FOR MATERIALS SCIENCE · MODULE 04B",
            "Bayesian Optimization & Self-Driving Labs",
            "Acquisition Functions, Catalysis & HPO, Pareto Hypervolume & Parallel Robotics",
            "Companion Notebook: 04b_bayesian_optimization_and_sdl.ipynb",
            "欢迎回到《材料科学中的人工智能》第四讲下半部分 04b。在 04a 里我们打造了能给出预测均值 μ 和不确定度 σ 的高斯过程大脑；今天，我们要给大脑装上决策神经，涵盖采集函数、真实催化反应、贝叶斯超参数调优、帕累托超体积与 2D 自动驾驶实验室闭环。",
            total,
        ),
        roadmap_slide(
            "04b Roadmap: From GPR Uncertainty to Autonomous Discovery",
            [
                ("PART 01 · DECISION", "BO Loop & Acq", ["4-step loop + PI/EI/UCB", "1D bimodal escape (8.14→1.72)", "5-strategy trap counterexample"], NAVY),
                ("PART 02 · CATALYSIS & HPO", "Real BH & XGB HPO", ["BH 3,955 rxns 5-seed bench", "Cold start, noise & high-D", "Bayesian HPO (18/270 = 6.7%)"], CORAL),
                ("PART 03 · TRADE-OFFS", "Pareto & Hypervolume", ["12 TCO films (σ vs Eg)", "5/12 Pareto champions", "2D Hypervolume invariance"], NAVY),
                ("PART 04 · ROBOTICS", "Parallel & 2D SDL", ["Kriging Believer 4-well", "2D 30×30 T×t (3 cycles)", "Cooper Nature 2020 & Async"], CORAL),
            ],
            "CORE QUESTION",
            "How do acquisition functions choose the next experiment—across catalysts, XGB hyperparameters, Pareto trade-offs, and parallel robots—under <7% budget?",
            "我们先一起来看看 04b 节的四步学习路线：第一部分，学习贝叶斯优化的四步闭环与 PI、EI、UCB 三大采集函数，并通过五策略反例实验看清纯利用为什么会锁死在局部陷阱；第二部分，挑战 3,955 个 Buchwald–Hartwig 真实催化反应的五种子基准测试、梳理工程防坑清单，再拓展到 XGBoost 贝叶斯超参数调优；第三部分，用帕累托前沿与二维超体积量化 12 种透明导电薄膜的性能权衡；第四部分，用 Kriging Believer 跑通 1D 多孔并行与 2D 自动驾驶实验室闭环。",
            2, total,
        ),
        section_divider_slide(
            1, "PART 01", "BO Loop & Acquisition Functions",
            "Turning GPR mean μ(x) and uncertainty σ(x) into next-experiment decisions",
            "4-Step Active Loop · PI / EI / UCB · 1D Bimodal Escape · 5-Strategy Counterexample",
            PARTS,
            "现在进入第一部分：贝叶斯优化闭环与采集函数。传统的网格搜索或随机盲试不会从刚测完的实验里吸取教训；而贝叶斯优化每测出一个新样品，都会实时刷新代理模型并用采集函数决策下一步最值得做的实验。",
            3, total,
        ),
        split_slide(
            "Exploration vs. Exploitation & The 4-Step BO Loop",
            fig_04_bo_loop(),
            code_panel(
                "04b · Closed-Loop BO Skeleton",
                '''from sklearn.gaussian_process import (
    GaussianProcessRegressor as GPR
)
from sklearn.gaussian_process.kernels import (
    Matern, WhiteKernel, ConstantKernel as C
)
kern = C(1.0) * Matern(nu=2.5) + WhiteKernel(1e-4)

for step in range(1, n_rounds + 1):
    gp = GPR(kernel=kern, normalize_y=True,
             random_state=42).fit(X_obs, y_obs)
    mu, std = gp.predict(X_pool, return_std=True)
    x_next = X_pool[np.argmax(acq(mu, std, y_obs))]
    y_next = run_experiment(x_next)
    X_obs = np.vstack([X_obs, x_next])
    y_obs = np.append(y_obs, y_next)''',
                '''04a GPR (mu, std) + Acq argmax -> Active Lab Loop''',
                badge="CONCEPT + GP", accent=NAVY, font_size=11.8,
            ),
            "ACTIVE LOOP",
            "BO alternates between updating a GPR surrogate on observed data and querying the candidate that maximizes an acquisition function.",
            "请看左侧的贝叶斯优化四步闭环：第一步，用拉丁超立方或 K-means Medoid 铺出 5 到 10 个初始冷启动样品；第二步，在已有数据上拟合 GPR，预测所有未测候选池的均值 μ 和不确定度 σ；第三步，用采集函数给每个候选配方打分，挑出最高分 x_next；第四步，进实验室实测后把新数据塞回数据库，重新回到第二步闭环迭代。记住：只看 μ 做纯利用容易困死在局部小峰，只看 σ 做纯探索又会把预算浪费在边角，唯有采集函数能用极小预算实现全局寻优。",
            4, total,
        ),
        split_slide(
            "Acquisition Functions: PI, EI & UCB Math & Intuition",
            fig_05_acq_functions(),
            code_panel(
                "04b · PI, EI & UCB with Zero-Std Guardrail",
                '''from scipy.stats import norm

def acq_pi(mu, std, f_best, xi=0.01):
    z = np.divide(mu - f_best - xi, std,
                  out=np.zeros_like(mu),
                  where=std > 1e-9)
    return np.where(std > 1e-9, norm.cdf(z), 0.0)

def acq_ei(mu, std, f_best, xi=0.01):
    imp = mu - f_best - xi
    z = np.divide(imp, std, out=np.zeros_like(mu),
                  where=std > 1e-9)
    val = imp * norm.cdf(z) + std * norm.pdf(z)
    return np.where(std > 1e-9, val, 0.0)

def acq_ucb(mu, std, kappa=2.0):
    return mu + kappa * std''',
                '''PI=[0. 0.833 0.206] | EI=[0. 0.317 0.058]''',
                badge="CELLS 07–08", accent=NAVY, font_size=11.5,
            ),
            "GOLD STANDARD",
            "EI naturally sums an exploitation reward (μ − f*)Φ(Z) and an exploration bonus σφ(Z), avoiding PI's myopic stalling.",
            "拆解三大采集函数：UCB 直接看乐观上限 μ + κ·σ；PI 只看超过当前冠军 f* 的概率 Φ(Z)，在 Step 0 容易死守局部峰 x=2.11；而期望提升 EI 把利用项和探索项相加，与 UCB 一起果断跳出舒适区。代码用 np.divide(..., where=std > 1e-9) 严格避免除以零报错。",
            5, total,
        ),
        split_slide(
            "1D Bimodal Escape & 5-Strategy Exploitation Trap",
            fig_06_bimodal_counterexample(),
            code_panel(
                "04b · 5-Strategy 10-Round Counterexample (Cell 12)",
                '''strategies = [
    ("UCB k=0", lambda m, s, y: m),
    ("PI xi=0", lambda m, s, y: acq_pi(m, s, y, 0)),
    ("std-only", lambda m, s, y: s),
    ("EI .01",  lambda m, s, y: acq_ei(m, s, y)),
    ("UCB k=2", lambda m, s, y: acq_ucb(m, s, 2)),
]
for name, fn in strategies:
    Xo, yo = X_obs.copy(), y_obs.copy()
    for _ in range(10):
        gp = GPR(kern, alpha=1e-5, random_state=42)
        gp.fit(Xo, yo)
        m, s = gp.predict(grid, return_std=True)
        nx = grid[np.argmax(fn(m, s, yo.max()))]
        Xo = np.vstack([Xo, nx])
        yo = np.append(yo, hidden_process(nx[0]))''',
                '''UCB (k=0.0): Best=1.180 [2.11, 2.11, ...] (stuck!)
PI (xi=0.0): Best=1.180 [2.26, 2.21, 2.16, 2.11...]
std-only   : Best=1.720 (wastes edges 10.0, 0.0...)
EI (xi=.01): Best=1.719 | UCB (k=2.0): Best=1.720''',
                badge="CELLS 10–12", accent=CORAL, font_size=11.3,
            ),
            "ESCAPE TRAP",
            "Pure exploitation (κ = 0.0) and greedy PI (ξ = 0.0) stall at 1.180; std-only wastes edges; balanced EI and UCB (κ = 2.0) hit 1.719–1.720.",
            "来看 1D 双峰退火曲线上的真实闭环战况：真峰在右侧 8.2（性能 1.72），三个初始点却全挤在左侧 2.1 局部假峰附近。上方是 GP-EI 的 6 轮轨迹：第 1、3 轮先探左右边界 0.00 和 10.00 压低方差，第 4 轮便一跃命中 8.14 拿下 1.718 的全局高分！下方则是 Cell 12 的五策略 10 轮反例实验：纯利用 UCB(κ=0.0) 和零裕度 PI(ξ=0.0) 全都原地踏步在 x=2.11、卡死于 1.180；纯探索 std-only 把大量预算浪费在 10 和 0 边角；唯有平衡的 EI 和 UCB(κ=2.0) 高效跳出陷阱，达到 1.719–1.720！",
            6, total,
        ),
        section_divider_slide(
            2, "PART 02", "Real Catalysis & Bayesian HPO",
            "Buchwald–Hartwig 3,955 reactions, production guardrails & beating GridSearchCV",
            "5-Seed BH Benchmark · sc[obs_idx] = -np.inf · Guardrails · XGBRegressor HPO (18/270)",
            PARTS,
            "现在我们进入第二部分：把贝叶斯优化搬上真实的 3,955 个 Buchwald–Hartwig 钯催化偶联反应库做五种子基准测试，梳理一套工程防坑清单，并进一步拓展到 XGBoost 的贝叶斯超参数调优。",
            7, total,
        ),
        split_slide(
            "Buchwald–Hartwig (N = 3,955): 5-Seed BO & Guardrails",
            fig_08_bh_5seed_guardrails(),
            code_panel(
                "04b · 5-Seed Discrete Pool BO (Cell 17)",
                '''k_bh = C(1.0)*Matern(1.0, nu=1.5) + WhiteKernel(1.0)
for sd in range(5):
    obs = list(
        rng_s.choice(len(bh), 5, replace=False)
    )
    for _ in range(20):  # 5 init + 20 BO = 25 tries
        gp = GPR(
            k_bh, normalize_y=True, random_state=sd
        ).fit(X_bh[obs], y_bh[obs])
        mu_b, std_b = gp.predict(
            X_bh, return_std=True
        )
        f_max = float(y_bh[obs].max())
        sc = acq_ei(mu_b, std_b, f_max, xi=0.5)
        sc[obs] = -np.inf  # strict mask
        obs.append(int(np.argmax(sc)))''',
                '''Random | Step 15=78.7% | Step 25=82.9% ± 7.7%
GP-EI  | Step 15=86.7% | Step 25=90.6% ± 6.9%
GP-UCB | Step 15=85.2% | Step 25=88.9% ± 8.9%''',
                badge="CELLS 15–18", accent=CORAL, font_size=11.3,
            ),
            "CATALYSIS BENCHMARK",
            "Across 5 seeds at 0.63% budget (25/3,955), GP-EI reaches 90.6±6.9% vs. Random 82.9±7.7%—always mask with -np.inf and guard against noise & high-D.",
            "在 3,955 个真实催化反应（仅 1.8% 配方产率超 90%）上运行 5 组随机种子测试，只用 25 次实验（0.63% 预算）：GP-EI 平均达到 90.6±6.9%，GP-UCB 为 88.9±8.9%，显著胜过随机搜索的 82.9±7.7%。工程上务必用 sc[obs_idx] = -np.inf 屏蔽已测点（比 -1.0 更稳妥），同时牢记冷启动均匀铺点、加 WhiteKernel 抗噪、控制维度 d<=20 与 StandardScaler。",
            8, total,
        ),
        split_slide(
            "Bayesian HPO (18 / 270 = 6.7%): Beating GridSearchCV",
            fig_09_bayesian_hpo(),
            code_panel(
                "04b · XGBRegressor Bayesian HPO (Cells 20–21)",
                '''# 5 x 3 x 6 x 3 = 270 grid; transform log10(lr)
X_hp = np.column_stack([
    X_raw[:, 0], X_raw[:, 1],
    np.log10(X_raw[:, 2]), X_raw[:, 3],
])
X_hp_norm = StandardScaler().fit_transform(X_hp)
k_hp = C(1.0)*Matern(nu=1.5) + WhiteKernel(1e-3)
for _ in range(13):  # 5 init + 13 BO = 18 (6.7%)
    y_neg = -np.array(bo_scores)  # max(-RMSE)
    gp = GPR(k_hp, normalize_y=True, random_state=0)
    gp.fit(X_hp_norm[bo_hp], y_neg)
    mh, sh = gp.predict(X_hp_norm, return_std=True)
    eh = acq_ei(mh, sh, y_neg.max(), xi=0.01)
    eh[bo_hp] = -np.inf
    bo_hp.append(int(np.argmax(eh)))''',
                '''Shapes: train (600, 17) / val (300, 17) | 270 cfgs
Random Search (18/270) Best Val RMSE = 1.2765
GP-EI HPO     (18/270) Best Val RMSE = 1.2618
Best cfg = (240, 6, 0.02, 0.6)''',
                badge="CELLS 19–23", accent=NAVY, font_size=11.0,
            ),
            "BAYESIAN HPO",
            "Treating (hyperparameters → -Val RMSE) as a black-box objective lets GP-EI find a better XGBRegressor (1.2618 vs. 1.2765) in just 18/270 (6.7%) trials.",
            "这是新增的第三节实战：如果用 GridSearchCV 遍历 270 组 XGBRegressor 超参数组合会非常耗时。只要把输入 x 从分子特征换成超参数向量（学习率做 log10 缩放），把目标换成最大化负的验证集 RMSE（-RMSE），就能零改造复用同一套 GP-EI 框架！在 AqSolDB 600 训练 / 300 验证集上仅花 18 次试验（6.7% 预算），GP-EI 就在 RMSE 上以 1.2618 战胜随机搜索的 1.2765。",
            9, total,
        ),
        section_divider_slide(
            3, "PART 03", "Multi-Objective Pareto & Hypervolume",
            "Quantifying competing material trade-offs with Pareto fronts and 2D Hypervolume",
            "12 TCO Films · 5/12 Pareto Champions · hypervolume_2d (HV = 4927.0) · Invariance Check",
            PARTS,
            "现在我们进入第三部分：材料研发很少只有一个指标。透明导电薄膜既要高电导率又要高透光带隙，当多个目标互相冲突时，我们需要用帕累托前沿与二维超体积指标，严格衡量整条性能权衡边界的质量。",
            10, total,
        ),
        split_slide(
            "Pareto Dominance & 2D Hypervolume: 12 TCO Films",
            fig_11_pareto_hv(),
            code_panel(
                "04b · Pareto Mask & 2D Hypervolume (Cell 25)",
                '''def pareto_mask(Y):
    dom = lambda y: np.any(
        np.all(Y >= y, 1) & np.any(Y > y, 1)
    )
    return np.array([not dom(y) for y in Y])

def hypervolume_2d(Y_pts, ref):
    f = Y_pts[pareto_mask(Y_pts)]
    f = f[(f[:, 0] > ref[0]) & (f[:, 1] > ref[1])]
    f = f[np.argsort(f[:, 0])]
    hv, px = 0.0, ref[0]
    for x_i, y_i in f:
        hv += (x_i - px) * (y_i - ref[1])
        px = x_i
    return float(hv)''',
                '''Pareto (5/12): ITO, IZO-E, In2O3-C, SnO2-F2, FTO
HV (ref=[1000.0, 3.1]) = 4927.0
+Dominated [4000, 3.5] -> 4927.0 (unchanged!)
+Winner    [7500, 3.8] -> 5240.0 (expands!)''',
                badge="CELLS 24–26", accent=NAVY, font_size=11.1,
            ),
            "PARETO & HYPERVOLUME",
            "Across 12 TCO films, 5 non-dominated champions span HV = 4927.0; dominated additions leave HV invariant while true front breakthroughs expand it.",
            "看这 12 种透明导电薄膜的权衡：用向量化支配判据找出 5 个帕累托冠军（FTO、SnO2-F2、In2O3-C、IZO-E、ITO）。更进一步，我们手写了二维超体积函数 hypervolume_2d，以参考点 [1000, 3.10] 为基准算出前沿支配面积 HV=4927.0。不变量检验也直观验证：加入一个被支配的平庸配方，HV 严格保持 4927.0 不变；只有突破前沿的新冠军才能把 HV 推高到 5240.0！",
            11, total,
        ),
        section_divider_slide(
            4, "PART 04", "Parallel Batch BO & Self-Driving Labs",
            "From Kriging Believer well-spreading to 2D closed-loop robotic synthesis",
            "Naive Top-4 Failure · Kriging Believer · Cooper Nature '20 · 2D 30×30 SDL & Async",
            PARTS,
            "终于来到第四讲的压轴部分：并行批次优化与自动驾驶实验室（SDL）。当多通道机器人在多孔板上一次并行合成 4 个反应时，我们先用 Kriging Believer 解决选点扎堆问题，再完整跑通二维退火工艺窗口的机器人闭环。",
            12, total,
        ),
        split_slide(
            "Parallel SDL: Kriging Believer & Robotic Chemists",
            fig_13_kriging_believer(),
            code_panel(
                "04b · Kriging Believer 4-Well Batch (Cell 28)",
                '''X_kb, y_kb = X_obs[:3].copy(), y_obs[:3].copy()
kb_idx, kb_batch = [], []

for _ in range(4):  # 4 parallel robot wells
    gp_k = GPR(kern, normalize_y=True,
               random_state=42).fit(X_kb, y_kb)
    m_k, s_k = gp_k.predict(grid, return_std=True)
    ei_k = acq_ei(m_k, s_k, y_obs[:3].max(), 0.01)
    ei_k[kb_idx] = -np.inf
    idx = int(np.argmax(ei_k))
    kb_idx.append(idx)
    kb_batch.append(float(grid[idx, 0]))
    X_kb = np.vstack([X_kb, grid[idx]])
    y_kb = np.append(y_kb, m_k[idx])  # hallucinate!''',
                '''Naive Top-4 EI : [0. 0.05 0.1 0.15] | dist = 0.05
Kriging Believer: [0. 2.11 8.19 10.] | dist = 1.81''',
                badge="CELL 28", accent=CORAL, font_size=11.3,
            ),
            "KRIGING BELIEVER",
            "Temporarily hallucinating y = μ(x_next) collapses local σ and expands 4-well batch spacing 36×—powering robotic workflows like Cooper (Nature 2020).",
            "如果直接取 EI 前 4 名，结果全挤在 [0.00, 0.15]，最小间距只有 0.05，浪费三个孔位！Kriging Believer（幻想占位法）每挑出第 1 孔，先假装实验已完成且结果等于预测均值 μ，临时塞回 GPR 压扁局部方差；于是 4 个孔位自动分散到 [0.00, 2.11, 8.19, 10.00]，最小间距扩大 36 倍到 1.81！正如 Cooper 团队 2020 年 Nature 的移动机器人化学家，8 天完成 688 次实验发现 6 倍活性光催化剂。",
            13, total,
        ),
        split_slide(
            "2D Closed-Loop SDL (30×30 T×t): 4-Well × 3 Cycles & Async",
            fig_14_2d_sdl(),
            code_panel(
                "04b · 2D 30×30 SDL Closed-Loop (Cell 29)",
                '''obs = [70, 195, 365, 580]  # Cycle 0 init 4 wells
k_2d = C(1.0) * Matern(0.25, nu=2.5)
for _ in range(3):  # 3 robot plate cycles
    X_f, y_f = X_sdl[obs], y_true[obs]
    f_cur = float(y_f.max())
    pool = [i for i in range(900) if i not in obs]
    for _ in range(4):
        gp_r = GPR(k_2d, alpha=1e-5).fit(X_f, y_f)
        mr, sr = gp_r.predict(
            X_sdl[pool], return_std=True
        )
        pk = int(np.argmax(acq_ei(mr, sr, f_cur)))
        c = pool.pop(pk)
        obs.append(c)
        X_f = np.vstack([X_f, X_sdl[c]])
        y_f = np.append(y_f, mr[pk])''',
                '''Cycle 0 (Init 4) | Best Efficiency = 0.2099
Cycle 1 (+4)     | Best Efficiency = 0.3219
Cycle 2 (+4)     | Best Efficiency = 0.5571
Cycle 3 (+4)     | Best Efficiency = 0.6431 (16/900)''',
                badge="CELLS 29–31", accent=NAVY, font_size=10.8,
            ),
            "2D SDL & ASYNC",
            "Over 3 parallel 4-well cycles (16/900 points), 2D Kriging Believer climbs from 0.2099 to 0.6431—and extends naturally to asynchronous in-flight scheduling.",
            "把 Kriging Believer 升级到二维工艺窗口：退火温度 T 乘沉积时间 t 共 30×30=900 个候选点。从初始 4 孔板最高效率 0.2099 出发，机器人每轮并行合成 4 孔、更新模型后再开下一板：3 轮仅测 16 个样品就一路攀升到 0.3219、0.5571 和 0.6431！而且当不同表征耗时不一致时，只要把正在测试中的在途孔位也按预测均值 μ 临时占位，就能无缝升级成异步 SDL 调度器。",
            14, total,
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 04b",
            [
                ("01 · BO & ACQ", "Active Decision", ["Surrogate (GPR) + PI/EI/UCB", "Avoid κ=0 / ξ=0 local traps", "1D bimodal escape in 4–6 steps"], NAVY),
                ("02 · CATALYSIS & HPO", "Real Spaces", ["BH 5-seed GP-EI: 90.6±6.9%", "Mask sc[obs] = -np.inf", "XGB HPO: 1.2618 in 18/270"], CORAL),
                ("03 · PARETO & HV", "Multi-Objective", ["5/12 TCO Pareto champions", "2D HV = 4927.0 (ref-based)", "Invariant to dominated pts"], NAVY),
                ("04 · PARALLEL SDL", "Robotic Loops", ["Kriging Believer spreads 36×", "2D 30×30 SDL: 0.21 → 0.64", "Sync batch → Async in-flight"], CORAL),
            ],
            "NEXT · 04b-1..3, 04c & MODULE 05",
            "Complete 04b-1 (PI/EI/UCB trap), 04b-2 (BH physchem PCA18), 04b-3 (2D Kriging Believer) & 04c (8 problems incl. HV) → Module 05 (Morgan FP & SHAP).",
            "CHAPTER 04 COMPLETE",
            "Together, 04a (Bayesian GPR) and 04b (BO, HPO, Pareto HV & 2D SDL) establish the active closed-loop paradigm for data-scarce materials discovery.",
            "让我们一起总结整个第四章的知识闭环：04a 用贝叶斯推断与高斯过程回归打造了知道自己何时不确定、何时越界的智能大脑；04b 用采集函数、5 种子催化寻优、18/270 贝叶斯超参数调优、帕累托超体积与 2D Kriging Believer，让大脑真正指挥自动化机器人高效探索。课后请大家完成 04b-1、04b-2、04b-3 三道随堂练习与 04c 八道巩固习题，下一讲 Module 05 我们将进入分子指纹与 SHAP 可解释性！",
            15, total,
        ),
    ]

    html_text = render_deck_html(
        "04b · Bayesian Optimization & Self-Driving Labs — AI for Materials Science",
        "Slide Overview · 04b BO & SDL",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} chars, {total} slides)")


if __name__ == "__main__":
    main()
