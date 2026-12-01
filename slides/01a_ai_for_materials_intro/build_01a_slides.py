#!/usr/bin/env python3
"""Build 01a · ML & DL Foundations for Materials Science HTML Slide Deck (oe-course-slides style)."""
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
    (1, "01 · AI / ML / DL"),
    (2, "02 · Three Elements"),
    (3, "03 · Learning Paradigms"),
    (4, "04 · Materials Traps"),
]


def fig_04_trad_ml_dl() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 134, "1. Traditional Programming / Physics",
                      "Human writes exact rules (e.g., PV = nRT) → computer computes output", MUTED))
    b.append(f'<rect x="34" y="76" width="190" height="44" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="129" y="103" text-anchor="middle" font-size="12" fill="{INK}">Data + Fixed Rules</text>')
    b.append(f'<line x1="224" y1="98" x2="278" y2="98" stroke="{MUTED}" stroke-width="1.4" marker-end="url(#aMuted)"/>')
    b.append(f'<rect x="282" y="76" width="150" height="44" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="357" y="103" text-anchor="middle" font-size="12" fill="{INK}">Computer</text>')
    b.append(f'<line x1="432" y1="98" x2="486" y2="98" stroke="{MUTED}" stroke-width="1.4" marker-end="url(#aMuted)"/>')
    b.append(f'<rect x="490" y="76" width="194" height="44" rx="6" fill="{WHITE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(f'<text x="587" y="103" text-anchor="middle" font-size="12" fill="{INK}">Exact Answers</text>')

    b.append(svg_card(12, 156, 696, 140, "2. Classical Machine Learning (ML — Modules 02–06)",
                      "Human computes physical descriptors (MolLogP, MW) → algorithm learns mapping", NAVY))
    b.append(f'<rect x="34" y="226" width="154" height="48" rx="6" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="111" y="255" text-anchor="middle" font-size="12" fill="{NAVY}">Raw Molecule</text>')
    b.append(f'<line x1="188" y1="250" x2="226" y2="250" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="230" y="226" width="206" height="48" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="333" y="255" text-anchor="middle" font-size="12" fill="{INK}">Handcrafted Descriptors</text>')
    b.append(f'<line x1="436" y1="250" x2="474" y2="250" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<rect x="478" y="226" width="206" height="48" rx="6" fill="{NAVY_TINT}" fill-opacity="0.55" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="581" y="255" text-anchor="middle" font-size="12" fill="{NAVY}">ML Model (RF / SVR / Linear)</text>')

    b.append(svg_card(12, 310, 696, 144, "3. Deep Learning (DL — Modules 07–10)",
                      "Multi-layer neural networks learn features + predictions end-to-end from raw data", CORAL))
    b.append(f'<rect x="34" y="382" width="154" height="48" rx="6" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="111" y="411" text-anchor="middle" font-size="12" fill="{CORAL}">SEM Image / Graph</text>')
    b.append(f'<line x1="188" y1="406" x2="226" y2="406" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')
    b.append(f'<rect x="230" y="382" width="454" height="48" rx="6" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="457" y="411" text-anchor="middle" font-size="12.5" fill="{CORAL}">Deep Neural Network (CNN / Transformer / GNN): Feature + Prediction</text>')
    return svg_wrap("\n".join(b))


def fig_06_three_elements() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 256, "The Three Pillars of Every Machine Learning System",
                      "Model (hypothesis family)  +  Loss (scorecard)  +  Algorithm (optimizer)", NAVY))
    cards = [
        (34,  "1 · MODEL FAMILY", "Hypothesis Space", ["Linear line ŷ = wx + b", "Decision tree / Forest", "Neural network"], NAVY),
        (262, "2 · STRATEGY",     "Loss Function",    ["Measures how wrong ŷ is", "Regression: MSE / MAE", "Classification: Cross-Entropy"], NAVY_MID),
        (490, "3 · ALGORITHM",    "Optimization",     ["Adjusts weights (w, b)", "Gradient Descent downhill", "Finds minimum loss bowl"], CORAL),
    ]
    for x, tag, title, pts, col in cards:
        b.append(f'<rect x="{x}" y="82" width="198" height="162" rx="8" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+99}" y="106" text-anchor="middle" font-size="11" fill="{col}">{tag}</text>')
        b.append(f'<text x="{x+99}" y="128" text-anchor="middle" font-size="14" fill="{INK}">{title}</text>')
        b.append(f'<line x1="{x+18}" y1="140" x2="{x+180}" y2="140" stroke="{BORDER}" stroke-width="1"/>')
        for idx, pt in enumerate(pts):
            b.append(f'<text x="{x+18}" y="{166 + idx*24}" font-size="11.5" fill="{MUTED}">• {pt}</text>')
    b.append(f'<line x1="232" y1="163" x2="258" y2="163" stroke="{NAVY}" stroke-width="1.4" marker-end="url(#aNavy)"/>')
    b.append(f'<line x1="460" y1="163" x2="486" y2="163" stroke="{CORAL}" stroke-width="1.4" marker-end="url(#aCoral)"/>')

    b.append(svg_card(12, 282, 696, 172, "Algorithm vs. Model — Never Confuse Them Again!",
                      "Algorithm = Learning Recipe  |  Model = Trained Brain Frozen with Weights", CORAL))
    b.append(f'<rect x="34" y="352" width="186" height="76" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="127" y="382" text-anchor="middle" font-size="13" fill="{NAVY}">Algorithm (Blank)</text>')
    b.append(f'<text x="127" y="406" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{MUTED}">LinearRegression()</text>')
    b.append(f'<line x1="220" y1="390" x2="318" y2="390" stroke="{CORAL}" stroke-width="1.6" marker-end="url(#aCoral)"/>')
    b.append(f'<text x="269" y="378" text-anchor="middle" font-size="11.5" font-family="Consolas, monospace" fill="{CORAL}">.fit(X, y)</text>')
    b.append(f'<rect x="322" y="352" width="364" height="76" rx="6" fill="{CORAL_TINT}" stroke="{CORAL}" stroke-width="1.3"/>')
    b.append(f'<text x="504" y="382" text-anchor="middle" font-size="13" fill="{CORAL}">Trained Model (Learned Weights)</text>')
    b.append(f'<text x="504" y="406" text-anchor="middle" font-size="12" font-family="Consolas, monospace" fill="{INK}">logS = -0.70 × MolLogP - 1.32</text>')
    return svg_wrap("\n".join(b))


def fig_08_supervised() -> str:
    b = []
    b.append(svg_card(12, 8, 340, 446, "Regression (Continuous y)",
                      "Predict a real number on a continuous scale", NAVY))
    # mini scatter + line
    b.append(f'<line x1="48" y1="242" x2="322" y2="242" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="48" y1="242" x2="48" y2="104" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="65" y1="126" x2="305" y2="226" stroke="{NAVY}" stroke-width="2.4"/>')
    for cx, cy in [(80, 134), (125, 148), (175, 174), (230, 198), (285, 222)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{CORAL}"/>')
    b.append(f'<text x="185" y="264" text-anchor="middle" font-size="11.5" fill="{MUTED}">Descriptor x (e.g., MolLogP)</text>')
    for i, ex in enumerate(["• Aqueous solubility logS = -3.25", "• Semiconductor bandgap = 1.85 eV", "• Battery cycle life = 850 cycles", "• Metrics: MAE, RMSE, R²"]):
        b.append(f'<text x="38" y="{306 + i*30}" font-size="12.5" fill="{INK if i<3 else NAVY}">{ex}</text>')

    b.append(svg_card(368, 8, 340, 446, "Classification (Discrete y)",
                      "Assign each material to a category / class", CORAL))
    b.append(f'<line x1="404" y1="242" x2="678" y2="242" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="404" y1="242" x2="404" y2="104" stroke="{INK}" stroke-width="1.2"/>')
    b.append(f'<line x1="450" y1="232" x2="635" y2="112" stroke="{CORAL}" stroke-width="2.2" stroke-dasharray="6 4"/>')
    for cx, cy in [(440, 145), (470, 130), (490, 165), (455, 185)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{NAVY}"/>')
    for cx, cy in [(585, 210), (620, 190), (645, 225), (605, 165)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{CORAL}"/>')
    b.append(f'<text x="541" y="264" text-anchor="middle" font-size="11.5" fill="{MUTED}">Decision Boundary Separating Classes</text>')
    for i, ex in enumerate(["• Soluble vs. Insoluble (Binary)", "• Metal / Semiconductor / Insulator", "• SEM microstructure defect type", "• Metrics: Precision, Recall, F1, AUC"]):
        b.append(f'<text x="394" y="{306 + i*30}" font-size="12.5" fill="{INK if i<3 else CORAL}">{ex}</text>')
    return svg_wrap("\n".join(b))


def fig_09_unsupervised() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 214, "Unsupervised Learning (No Labels y — Explore Structure in X)",
                      "Discover hidden chemical space maps & natural molecular families before measuring labels", NAVY))
    b.append(f'<rect x="34" y="80" width="310" height="122" rx="6" fill="{WHITE}" stroke="{NAVY}" stroke-width="1.2"/>')
    b.append(f'<text x="189" y="106" text-anchor="middle" font-size="13.5" fill="{NAVY}">Dimensionality Reduction (03a)</text>')
    b.append(f'<text x="52" y="134" font-size="12" fill="{INK}">• Compress 17D / 28D descriptors → 2D map</text>')
    b.append(f'<text x="52" y="158" font-size="12" fill="{INK}">• PCA (linear axes) &amp; t-SNE (local islands)</text>')
    b.append(f'<text x="52" y="182" font-size="12" fill="{MUTED}">• Uncovers size vs. polarity automatically</text>')

    b.append(f'<rect x="374" y="80" width="312" height="122" rx="6" fill="{WHITE}" stroke="{CORAL}" stroke-width="1.2"/>')
    b.append(f'<text x="530" y="106" text-anchor="middle" font-size="13.5" fill="{CORAL}">Clustering &amp; Family Trees (03b–03c)</text>')
    b.append(f'<text x="392" y="134" font-size="12" fill="{INK}">• Group similar molecules without labels</text>')
    b.append(f'<text x="392" y="158" font-size="12" fill="{INK}">• K-means, DBSCAN (outliers), GMM</text>')
    b.append(f'<text x="392" y="182" font-size="12" fill="{MUTED}">• Science 2021: 4 positives → 8 Pd catalysts</text>')

    b.append(svg_card(12, 238, 696, 216, "Beyond Supervised & Unsupervised: The Full Course Map",
                      "Semi-supervised learning, Active Learning (BO), and Generative AI for Materials", CORAL))
    boxes = [
        (34,  "Semi-Supervised", "50 labeled + 950 unlabeled", "LabelSpreading (03b)", NAVY),
        (262, "Active Learning / BO", "Pick next best experiment", "Gaussian Process (04)", CORAL),
        (490, "Generative & GNNs", "Inverse molecular design", "VAE / Diffusion / GNN (09–10)", NAVY),
    ]
    for x, t1, t2, t3, col in boxes:
        b.append(f'<rect x="{x}" y="314" width="198" height="118" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<text x="{x+99}" y="344" text-anchor="middle" font-size="13" fill="{col}">{t1}</text>')
        b.append(f'<text x="{x+99}" y="372" text-anchor="middle" font-size="11.5" fill="{INK}">{t2}</text>')
        b.append(f'<text x="{x+99}" y="402" text-anchor="middle" font-size="11" fill="{MUTED}">{t3}</text>')
    return svg_wrap("\n".join(b))


def fig_10_traps() -> str:
    b = []
    b.append(svg_card(12, 8, 696, 240, "Five Unique Pitfalls of Materials Science Data",
                      "Why blindly copying internet-scale ML tutorials fails in a chemistry lab", CORAL))
    traps = [
        ("1 · Small Data", "Often only 20–500 expensive experimental points → severe overfitting risk"),
        ("2 · Experimental Noise", "Different labs & protocols create an irreducible accuracy ceiling"),
        ("3 · Publication Bias", "Literature mostly reports successful high-performing materials (missing negatives)"),
        ("4 · Data Leakage", "Scaling before splitting or splitting near-duplicate analogs inflates scores"),
        ("5 · Extrapolation Failure", "Models hallucinate outside their training Applicability Domain (AD)"),
    ]
    for i, (k, v) in enumerate(traps):
        y = 78 + i * 32
        b.append(f'<text x="36" y="{y+16}" font-size="12.5" fill="{CORAL}">{k}</text>')
        b.append(f'<text x="210" y="{y+16}" font-size="12" fill="{INK}">{v}</text>')

    b.append(svg_card(12, 266, 696, 188, "The Universal 6-Step Materials AI Workflow",
                      "Our disciplined engineering checklist across all 10 modules", NAVY))
    steps = ["1. Define\nProblem", "2. Clean &\nFeaturize", "3. Lock\nTest Set", "4. Train &\nTune", "5. Rigorous\nValidation", "6. Physics &\nLab Check"]
    for i, st in enumerate(steps):
        x = 30 + i * 111
        l1, l2 = st.split("\n")
        col = CORAL if i in (2, 4) else NAVY
        b.append(f'<rect x="{x}" y="346" width="96" height="78" rx="6" fill="{WHITE}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+48}" y="378" text-anchor="middle" font-size="12" fill="{col}">{l1}</text>')
        b.append(f'<text x="{x+48}" y="398" text-anchor="middle" font-size="12" fill="{INK}">{l2}</text>')
        if i < 5:
            b.append(f'<line x1="{x+96}" y1="385" x2="{x+109}" y2="385" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#aMuted)"/>')
    return svg_wrap("\n".join(b))


def main():
    total = 11
    slides = [
        cover_slide(
            "LECTURE 01A  ·  AI FOR MATERIALS SCIENCE",
            "Introduction to Machine Learning\n& Deep Learning for Materials",
            "AI vs. ML vs. DL · The Three Elements · Algorithm vs. Model · Supervised & Unsupervised Paradigms",
            "Zesheng Liu  ·  Laboratory of Organic Electronics (LOE), Linköping University",
            "Companion Notebook: 01a_ai_for_materials_intro.ipynb",
            "欢迎来到《AI for Materials Science》第一讲 01a！在写代码之前，我们先用最直观的图解把机器学习（ML）和深度学习（DL）的核心概念一次理顺：什么是三要素、算法和模型有什么区别、监督与无监督、回归与分类到底怎么分。",
            1, total,
        ),
        roadmap_slide(
            "Lecture 01a Roadmap: Zero-Barrier ML & DL Foundations",
            [
                ("PART 01", "AI, ML & Deep Learning", ["Traditional code vs. ML", "Handcrafted descriptors", "End-to-end neural nets"], NAVY),
                ("PART 02", "Three Elements & Models", ["Model · Loss · Algorithm", "Recipe vs. Trained Brain", "When to use physics vs. AI"], CORAL),
                ("PART 03", "Learning Paradigms", ["Supervised: Reg vs. Clf", "Unsupervised: DR & Cluster", "Semi-supervised & BO"], NAVY),
                ("PART 04", "Materials Data Traps", ["Small N & lab noise", "Data leakage prevention", "6-step research workflow"], CORAL),
            ],
            "CORE GOAL",
            "Build crystal-clear conceptual intuition for every ML term before writing your first Python & scikit-learn pipeline.",
            "本节分四大块：第一块分清传统编程、机器学习和深度学习；第二块掌握机器学习三要素与算法/模型的区别；第三块分清监督学习（回归、分类）与无监督学习（降维、聚类）；第四块提前认识材料数据的五大专属陷阱。",
            2, total,
        ),
        section_divider_slide(
            "PART 01", "What Are AI, ML & Deep Learning?",
            "From human-written physics equations to data-driven models and end-to-end neural networks",
            "Preview: Traditional Programming vs. Classical ML vs. Deep Learning",
            PARTS, 1,
            "进入第一部分：先用最直白的对比，彻底分清传统编程、经典机器学习（ML）和深度学习（DL）。",
            3, total,
        ),
        split_slide(
            "Traditional Programming vs. Machine Learning vs. Deep Learning",
            fig_04_trad_ml_dl(),
            code_panel(
                "01a · Rules Written by Human vs. Learned from Data",
                '''# 1. Traditional physics: human writes exact rule
def ideal_gas_pressure(n, T, V):
    return n * 8.314 * T / V

# 2. Machine Learning: learned weights from AqSolDB
#    w = -0.72, b = -1.24 learned by fitting data
mol_logp  = [0.5, 1.5, 3.0, 4.5]
true_logS = [-1.6, -2.3, -3.4, -4.5]
for x, y in zip(mol_logp, true_logS):
    y_hat = -0.72 * x - 1.24
    print(f"logP={x:.1f} | true={y:5.2f} | pred={y_hat:5.2f}")''',
                '''logP=0.5 | true=-1.60 | pred=-1.60
logP=1.5 | true=-2.30 | pred=-2.32
logP=3.0 | true=-3.40 | pred=-3.40
logP=4.5 | true=-4.50 | pred=-4.48''',
                badge="CELL 04", accent=NAVY,
            ),
            "KEY DISTINCTION",
            "Classical ML excels on tabular descriptors (N = 10²–10⁴); Deep Learning shines on raw images, spectra, texts & molecular graphs.",
            "这张图讲透三者区别：传统编程是人写死公式；经典 ML 是人先提取物理描述符（如 MolLogP），让机器学规律；深度学习则直接吃原始电镜图或分子图，连特征提取一起自动学会。表格小数据上经典 ML 往往更稳！",
            4, total,
        ),
        section_divider_slide(
            "PART 02", "The Three Elements & Algorithm vs. Model",
            "Every ML method—from linear regression to LLMs—is built from Model, Loss, and Optimization",
            "Preview: Disentangling the learning recipe (Algorithm) from the trained artifact (Model)",
            PARTS, 2,
            "进入第二部分：拆开任何机器学习的黑箱，里面永远只有三块积木——模型、策略（损失函数）、算法（优化）。",
            5, total,
        ),
        split_slide(
            "ML Three Elements & Algorithm vs. Model",
            fig_06_three_elements(),
            code_panel(
                "01a · The Universal 3-Line scikit-learn Pattern",
                '''from sklearn.linear_model import LinearRegression

# 1. Choose an ALGORITHM (blank learning recipe)
algo = LinearRegression()

# 2. Optimize loss on training data -> produces a MODEL
model = algo.fit(X_train, y_train)

# 3. Use the frozen MODEL to predict unseen molecules
y_pred = model.predict(X_test)''',
                '''Algorithm: LinearRegression (no weights yet)
After .fit(): Model holds w = -0.70, b = -1.32
Predicts any new molecule in < 1 millisecond!''',
                badge="CONCEPT", accent=CORAL,
            ),
            "MENTAL MODEL",
            "Algorithm = how to learn (e.g., Gradient Descent); Model = what was learned (the concrete weights frozen after .fit()).",
            "新手最容易混的就是“算法”和“模型”：记住一个比喻——算法是菜谱/学习方法（还没看数据），喂进数据调用 .fit() 之后，固化下来的具体权重参数（如 logS = -0.70*MolLogP - 1.32）才叫模型！",
            6, total,
        ),
        section_divider_slide(
            "PART 03", "Supervised vs. Unsupervised Learning",
            "Two simple questions classify every materials AI task: Do we have labels y? Continuous or discrete?",
            "Preview: Regression, Classification, Dimensionality Reduction & Clustering",
            PARTS, 3,
            "进入第三部分：拿到任何一个材料科研课题，怎么一眼判断它属于监督还是无监督、回归还是分类？",
            7, total,
        ),
        split_slide(
            "Supervised Learning: Regression vs. Classification",
            fig_08_supervised(),
            code_panel(
                "01a · Matching Materials Tasks to ML Paradigms",
                '''tasks = [
    ("Predict perovskite PCE = 23.4%",     "Regression"),
    ("Flag insoluble molecule (logS<-4)",  "Binary Clf"),
    ("Metal / Semiconductor / Insulator",  "Multiclass Clf"),
]
for desc, kind in tasks:
    print(f"{desc:36s} -> {kind}")''',
                '''Predict perovskite PCE = 23.4%       -> Regression
Flag insoluble molecule (logS<-4)    -> Binary Clf
Metal / Semiconductor / Insulator    -> Multiclass Clf''',
                badge="CELL 06", accent=NAVY,
            ),
            "DECISION RULE",
            "Supervised learning always requires labeled examples (X, y): numeric targets → Regression; discrete labels → Classification.",
            "只要手里有实验测好的标准答案 y，就是监督学习！猜连续数字（如溶解度、带隙、效率）叫回归；做是非题或单选题（溶/不溶、金属/半导体/绝缘体）叫分类。",
            8, total,
        ),
        split_slide(
            "Unsupervised, Semi-Supervised & Active Learning",
            fig_09_unsupervised(),
            code_panel(
                "01a · Unsupervised & Active Discovery Tasks",
                '''unsupervised_tasks = [
    ("Compress 17D descriptors to 2D map", "PCA / t-SNE"),
    ("Group 348 ligands into 4 families",  "Clustering"),
    ("50 labeled + 950 unlabeled mols",    "Semi-Supervised"),
    ("Pick next best lab experiment",      "Bayesian Opt"),
]
for desc, method in unsupervised_tasks:
    print(f"{desc:35s} -> {method}")''',
                '''Compress 17D descriptors to 2D map  -> PCA / t-SNE
Group 348 ligands into 4 families   -> Clustering
50 labeled + 950 unlabeled mols     -> Semi-Supervised
Pick next best lab experiment       -> Bayesian Opt''',
                badge="MAP", accent=CORAL,
            ),
            "NO LABELS NEEDED",
            "When labels are missing or scarce, unsupervised methods map chemical space, cluster families, and guide which experiment to run next.",
            "没有实验标签 y 也能用 AI！无监督学习帮你画化学空间地图（降维）和自动分家族（聚类）；如果只有极少量标签，还可以用半监督传播，或者在第四讲用贝叶斯优化指导下一步做什么实验。",
            9, total,
        ),
        split_slide(
            "Materials Data Pitfalls & 6-Step Research Workflow",
            fig_10_traps(),
            code_panel(
                "01a · HTS Funnel Speedup Calculation",
                '''n_total = 100_000          # virtual library
dft_hours_per_mol = 2.0    # 2h per DFT calc

pure_dft_years = (n_total * dft_hours_per_mol) / (24 * 365)
funnel_hours   = 0.05 + (500 * dft_hours_per_mol)
print(f"Pure DFT  : {pure_dft_years:5.1f} years")
print(f"AI Funnel : {funnel_hours/24:5.1f} days")
print(f"Speedup   : {(n_total*dft_hours_per_mol)/funnel_hours:,.0f}x")''',
                '''Pure DFT  :  22.8 years
AI Funnel :  41.7 days
Speedup   : 200x''',
                badge="FUNNEL", accent=NAVY,
            ),
            "DISCIPLINE FIRST",
            "Always lock away your test set first, prevent preprocessing leakage, and verify Applicability Domain before trusting predictions.",
            "最后打好五剂预防针：材料数据普遍小样本、有噪声、有选择偏差，最忌讳数据泄漏和盲目外推。记住下方六步标准闭环，它将贯穿整个学期的实战！",
            10, total,
        ),
        summary_slide(
            "Summary: Core Takeaways from Lecture 01a",
            [
                ("01 · AI / ML / DL", "Hierarchy", ["Rules from data, not hardcoded", "ML: tabular descriptors", "DL: end-to-end raw inputs"], NAVY),
                ("02 · 3 ELEMENTS", "Under the Hood", ["Model + Loss + Optimizer", "Algorithm = learning recipe", "Model = trained weights"], CORAL),
                ("03 · PARADIGMS", "Task Taxonomy", ["Supervised: Reg & Clf", "Unsupervised: DR & Cluster", "Active Learning / BO next"], NAVY),
                ("04 · MATERIALS", "Stay Rigorous", ["Small N & experimental noise", "Zero data leakage iron rule", "6-step closed research loop"], CORAL),
            ],
            "NEXT LECTURE · 01b",
            "01b_python_crash_course.ipynb — Zero-Prerequisite Python Basics: Variables, Containers, Loops & Functions",
            "REFLECTION",
            "Identify your own materials research problem: What is X, what is y, and which ML paradigm fits best?",
            "恭喜完成第一讲 01a！你现在已经彻底掌握了 AI/ML/DL、三要素、算法与模型、监督与无监督、回归与分类的核心概念。下一节 01b 我们将用 30 分钟极速上手 Python 编程！",
            11, total,
        ),
    ]

    html_text = render_deck_html(
        "01a · Introduction to ML & DL for Materials Science",
        "Slide Overview · 01a ML & DL Foundations",
        slides,
    )
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html_text):,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
