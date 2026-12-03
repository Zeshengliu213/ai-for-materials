"""Static site configuration: paths, site metadata and course module metadata."""

import os
from pathlib import Path
from typing import Dict, List, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
# website/ 是课程仓库的子目录，仓库根目录本身就是课程内容所在。
COURSE_DIR = ROOT_DIR.parent
ASSETS_SRC = ROOT_DIR / "assets"
DIST_DIR = ROOT_DIR / "dist"
SLIDES_DIR = COURSE_DIR / "slides"
# 姊妹先修课 Basic Math for AI：优先同级目录，也兼容嵌套在 course/ 下。
MATH_COURSE_DIR = (
    COURSE_DIR.parent / "basic-math-for-ai"
    if (COURSE_DIR.parent / "basic-math-for-ai").exists()
    else COURSE_DIR / "basic-math-for-ai"
)

SITE_TITLE = "AI for Materials Science"
SITE_SUBTITLE = "材料人工智能实战课程 · 研究生课程门户"
SITE_DESCRIPTION = (
    "面向零编程基础材料/化学/物理研究生的一学期 AI 实战课程，含 11 个模块与综合科研 Capstone："
    "Python 科学计算、机器学习、贝叶斯优化、神经网络、生成模型与图神经网络，"
    "全部配套可运行的 Jupyter Notebook 课件与数据集。"
)
# Public base URL used for sitemap.xml, canonical links and Open Graph tags.
# Leave as "" to skip those tags; override per build with
#     python website/build.py --base-url https://example.github.io/ai-for-materials
# or by setting the AI4M_BASE_URL environment variable.
SITE_BASE_URL = os.environ.get(
    "AI4M_BASE_URL", "https://zeshengliu213.github.io/ai-for-materials"
).strip()


def set_base_url(url: str) -> None:
    """Override SITE_BASE_URL at build time (used by build.py --base-url)."""
    global SITE_BASE_URL
    SITE_BASE_URL = url.strip().rstrip("/")

# ---------------------------------------------------------------------------
# Google Colab integration.
#
# Colab can open a notebook straight from GitHub, which removes the
# "download then re-upload" step for students. Set GITHUB_REPO to
# "<owner>/<repo>" once the course is pushed to GitHub and every notebook page
# gets a one-click "Open in Colab" button automatically.
# ---------------------------------------------------------------------------
GITHUB_REPO = "Zeshengliu213/ai-for-materials"
GITHUB_BRANCH = "main"
# Path of the course/ folder *inside* the repository. The course directory is
# itself the repository root, so this is empty; set it to "course" if the
# course folder is ever nested inside a larger monorepo.
GITHUB_COURSE_PREFIX = ""

# Shared (content-addressed) directory for de-duplicated dataset downloads.
SHARED_FILES_DIRNAME = "_shared"

STATUS_ORDER = {"done": 0, "partial": 1, "todo": 2}

MODULE_META: Dict[str, Dict[str, object]] = {
    "01": {
        "zh_title": "课程导论、Python 与科学计算基础",
        "en_title": "Introduction, Python & Scientific Computing",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "材料 AI 全景与物理定律边界、Python 核心语法基础、NumPy/Pandas 数据清洗、科研可视化与 SciPy 曲线拟合/谱图寻峰。",
        "outline": [],
    },
    "02": {
        "zh_title": "监督学习：回归、分类与验证防坑",
        "en_title": "Supervised Learning & Rigorous Validation",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "线性模型与正则化、二分类与 Softmax 多分类、kNN 与 SVM 核技巧、决策树与集成（RF/XGBoost）、异构表格防泄漏流水线与适用域。",
        "outline": [],
    },
    "03": {
        "zh_title": "无监督学习：高维降维、聚类与发现",
        "en_title": "Unsupervised Learning & Discovery",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "维数灾难、手算 PCA/SVD 与流形降维（t-SNE/Isomap）、K-means/DBSCAN/层次聚类/GMM、半监督标签传播与 Science 钯二聚体催化剂发现。",
        "outline": [],
    },
    "04": {
        "zh_title": "贝叶斯学习与自驱动实验设计",
        "en_title": "Bayesian Learning & Self-Driving Labs",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "贝叶斯定理与朴素贝叶斯、高斯过程回归（GPR）与不确定性、PI/EI/UCB 采集函数、多目标帕累托寻优与自驱动实验室闭环。",
        "outline": [],
    },
    "05": {
        "zh_title": "分子信息学、特征工程与可解释 AI",
        "en_title": "Molecular Informatics, Feature Engineering & XAI",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "化学标识符与 RDKit 分子图、MACCS/Morgan 指纹与 Scaffold Split、物理特征构造与互信息/RFECV、SHAP 博弈归因、3D 构象与库仑矩阵/ACSF。",
        "outline": [],
    },
    "06": {
        "zh_title": "无机晶体与实验材料信息学",
        "en_title": "Crystal & Experimental Materials Informatics",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "Pymatgen 晶体对称性与点缺陷、模拟 XRD 与热力学凸包、电化学 Pourbaix 相图与电子态密度（DOS）、SMACT 筛选及“成分+工艺历史”建模。",
        "outline": [],
    },
    "07": {
        "zh_title": "神经网络、训练动力学与显微视觉分割",
        "en_title": "Neural Networks, Training Dynamics & Microstructure Vision",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "XOR 与多任务 MLP、手推反向传播/梯度消失/He 初始化/BatchNorm/MC Dropout、CNN 与 ResNet 残差块、小样本迁移微调及 U-Net 显微语义分割。",
        "outline": [],
    },
    "08": {
        "zh_title": "序列注意力、Transformer 与科研大模型",
        "en_title": "Attention, Transformers & Scientific LLMs",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "化学分词与 BPE、Mat2Vec 词向量代数与序列似然探针、手写多头自注意力与 GPT KV-Cache、反应预测 Transformer、文献零幻觉抽取、RAG 与科研智能体。",
        "outline": [],
    },
    "09": {
        "zh_title": "生成模型：从分子、微结构到三维晶体",
        "en_title": "Generative Models: Molecules, Microstructures & 3D Crystals",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "降噪自编码器（DAE）谱学异常检测、SELFIES 分子 VAE、定向逆向设计与代理模型欺骗防御、电镜超分幻觉审计、条件扩散（DDPM）、流匹配与三维周期性晶体生成。",
        "outline": [],
    },
    "10": {
        "zh_title": "图神经网络、等变几何与机器学习势函数",
        "en_title": "Graph Neural Networks, Equivariance & MLIPs",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "手写消息传递与置换不变性、GCN/MPNN/GAT 横评与过平滑诊断、Chemprop 全课程打榜与 Halicin 复盘、晶体 CGCNN、三维等变几何直观与保守力 MLIP。",
        "outline": [],
    },
    "11": {
        "zh_title": "综合科研实战与论文发表工作流",
        "en_title": "Capstone & Publication Workflow",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "贯通湿实验贝叶斯寻优、通用原子势微调与分子动力学、分子逆向发现，以及审稿级可复现性与物理一致性自查。",
        "outline": [],
    },
}

# ---------------------------------------------------------------------------
# Home-page knowledge roadmap: the conceptual path through the eleven modules.
# Each stage lists the module numbers it covers; the modules themselves (and
# their completion status) are resolved at build time from MODULE_META, so a
# stage never drifts out of sync with the syllabus.
# ---------------------------------------------------------------------------

ROADMAP_STAGES: List[Dict[str, object]] = [
    {
        "icon": "stage-1",
        "title": "科学计算与范式",
        "desc": "厘清物理定律与数据驱动边界，把实验表格与谱图变成可计算的数组",
        "modules": ["01"],
    },
    {
        "icon": "stage-2",
        "title": "经典机器学习与探索",
        "desc": "回归与多分类、集成模型、防泄漏流水线，以及降维、聚类与半监督扩充",
        "modules": ["02", "03"],
    },
    {
        "icon": "stage-3",
        "title": "贝叶斯自驱动实验",
        "desc": "先验后验推理、高斯过程不确定性、多目标帕累托寻优与闭环实验设计",
        "modules": ["04"],
    },
    {
        "icon": "stage-4",
        "title": "分子与材料信息学",
        "desc": "RDKit 指纹与骨架划分、SHAP 归因、3D 几何表征、晶体相图与工艺建模",
        "modules": ["05", "06"],
    },
    {
        "icon": "stage-5",
        "title": "深度视觉与科学大模型",
        "desc": "深度训练动力学、显微图像 U-Net 分割、多头注意力、文献抽取与智能体",
        "modules": ["07", "08"],
    },
    {
        "icon": "stage-6",
        "title": "生成设计与等变图网络",
        "desc": "分子/微结构/三维晶体逆向生成、图注意力网络与保守力原子间势函数",
        "modules": ["09", "10"],
    },
    {
        "icon": "stage-7",
        "title": "科研闭环与论文发表",
        "desc": "从候选生成到独立验证、可复现性审计与投稿前方法学自查",
        "modules": ["11"],
    },
]

# ---------------------------------------------------------------------------
# Home-page "periodic table of the course": every module gets a two-letter
# element-style symbol and a short label. Several double as real element
# symbols on purpose (Cl = clustering, Cr = crystals, Ge = generative),
# which makes the table easier to remember.
# Modules missing here fall back to their number and Chinese title.
# ---------------------------------------------------------------------------

MODULE_ELEMENTS: Dict[str, Tuple[str, str]] = {
    "01": ("Py", "Python 与科学计算"),
    "02": ("Sl", "监督学习"),
    "03": ("Cl", "降维与聚类"),
    "04": ("Bo", "贝叶斯寻优"),
    "05": ("Ml", "分子与可解释"),
    "06": ("Cr", "晶体与工艺"),
    "07": ("Cn", "深度视觉分割"),
    "08": ("Tf", "大模型与智能体"),
    "09": ("Ge", "逆向生成设计"),
    "10": ("Gn", "图网络与势函数"),
    "11": ("Cp", "科研闭环与发表"),
}

# ---------------------------------------------------------------------------
# Prerequisite course: Basic Math for AI (M01–M08)
# ---------------------------------------------------------------------------

MATH_MODULE_META: Dict[str, Dict[str, object]] = {
    "M01": {
        "zh_title": "数学实验台：函数、坐标系与 NumPy 几何画板",
        "en_title": "Math Lab, Elementary Functions & Activation Geometry",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "初等函数与对数三大 AI 神技、四大激活函数折纸直觉、零基础 NumPy 向量化/广播与网格，以及 2D 向量箭头、3D 曲面与等高线地形图。",
        "outline": [],
    },
    "M02": {
        "zh_title": "线性代数（上）：向量空间、距离度量与正交投影",
        "en_title": "Linear Algebra I: Vectors, Norms & Orthogonal Projection",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "向量与 L1/L2/L∞ 单位球稀疏几何、量纲标准化修复 kNN、点积与线性分类器法向量、余弦相似度、正交投影公式、Gram–Schmidt 与多重共线性爆炸。",
        "outline": [],
    },
    "M03": {
        "zh_title": "线性代数（下）：矩阵空间变换、特征分解与 SVD",
        "en_title": "Linear Algebra II: Transformations, Eigendecomposition & SVD",
        "semester": "part1",
        "status": "done",
        "status_label": "已完成",
        "summary": "矩阵即空间旋转/拉伸/剪切与行列式面积倍率、超定方程组与最小二乘正规方程推导、岭回归压制条件数、实对称谱分解二次型地形与 SVD 图像低秩压缩。",
        "outline": [],
    },
    "M04": {
        "zh_title": "微积分（上）：导数、泰勒局部逼近与数值积分",
        "en_title": "Calculus I: Derivatives, Taylor Approximations & Monte Carlo",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "割线切线与中心差分误差谷底、单变量链式法则与激活函数梯度消失根源、泰勒一二阶局部逼近与牛顿法、高斯积分与高维蒙特卡洛 O(1/√N) 采样。",
        "outline": [],
    },
    "M05": {
        "zh_title": "微积分（下）与最优化：多元梯度、计算图与下山算法",
        "en_title": "Calculus II & Optimization: Gradients, Autograd & Optimizers",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "偏导数、梯度垂直等高线定理、雅可比与海森矩阵、凸性与峡谷震荡、GD/Momentum/Adam 轨迹横评，以及手搓微型 Autograd 与拉格朗日乘子法。",
        "outline": [],
    },
    "M06": {
        "zh_title": "概率论：随机变量、多元高斯与贝叶斯推断",
        "en_title": "Probability: Distributions, Multivariate Gaussian & Bayes",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "伯努利/分类/均匀/拉普拉斯/高斯分布全景、期望/方差/协方差椭球几何与中心极限定理、条件概率与贝叶斯动态后验更新。",
        "outline": [],
    },
    "M07": {
        "zh_title": "统计推断与信息论：损失函数与正则化的真正来历",
        "en_title": "Statistics & Information Theory: MLE, MAP & Cross-Entropy",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "MLE 导出 MSE/MAE 与 MAP 导出 L2/L1 正则化、偏差-方差分解数学实验、香农熵、交叉熵损失与 KL 散度几何直觉。",
        "outline": [],
    },
    "M08": {
        "zh_title": "终章毕业实训：纯 NumPy 手搓四大 AI 算法",
        "en_title": "Capstone: ML & Neural Networks from Scratch with NumPy",
        "semester": "part2",
        "status": "done",
        "status_label": "已完成",
        "summary": "不调任何机器学习库，纯 NumPy 从零手搓岭回归、Softmax 多分类、PCA 降维与 GMM 软聚类，以及 40 行代码手搓双层神经网络解螺旋分类。",
        "outline": [],
    },
}

MATH_MODULE_ELEMENTS: Dict[str, Tuple[str, str]] = {
    "M01": ("Fn", "函数画板"),
    "M02": ("Vc", "向量空间"),
    "M03": ("Sv", "矩阵 SVD"),
    "M04": ("Df", "微分积分"),
    "M05": ("Gd", "梯度优化"),
    "M06": ("Pr", "概率贝叶斯"),
    "M07": ("Kl", "统计信息论"),
    "M08": ("Np", "纯 NumPy 实战"),
}

MATH_STAGE_OF: Dict[str, int] = {
    "M01": 1,
    "M02": 2,
    "M03": 2,
    "M04": 3,
    "M05": 3,
    "M06": 4,
    "M07": 5,
    "M08": 6,
}

MATH_STAGE_TITLES: Dict[str, str] = {
    "M01": "数学实验台",
    "M02": "线性代数支柱",
    "M03": "线性代数支柱",
    "M04": "微积分与优化支柱",
    "M05": "微积分与优化支柱",
    "M06": "概率统计支柱",
    "M07": "信息论与损失推导",
    "M08": "终章手搓闭环",
}


def math_module_meta(num: str, fallback_title: str) -> Dict[str, object]:
    """Return metadata for a Basic Math for AI module (M01–M08)."""
    if num in MATH_MODULE_META:
        return MATH_MODULE_META[num]
    meta = dict(DEFAULT_META)
    meta["zh_title"] = fallback_title
    meta["en_title"] = fallback_title
    return meta

DEFAULT_META: Dict[str, object] = {
    "zh_title": "",
    "en_title": "",
    "semester": "part1",
    "status": "todo",
    "status_label": "待编写",
    "summary": "",
    "outline": [],
}


def module_meta(num: str, fallback_title: str) -> Dict[str, object]:
    """Return metadata for a module number, falling back to directory naming."""
    if num in MODULE_META:
        return MODULE_META[num]
    meta = dict(DEFAULT_META)
    meta["zh_title"] = fallback_title
    meta["en_title"] = fallback_title
    meta["semester"] = "part1" if int(num) <= 6 else "part2"
    return meta


def colab_url(module_dir_name: str, rel_path: str) -> str:
    """Build a Colab "open from GitHub" URL, or "" when GitHub is not configured."""
    if not GITHUB_REPO:
        return ""
    from urllib.parse import quote
    path = "/".join(
        quote(part) for part in [GITHUB_COURSE_PREFIX, module_dir_name, rel_path] if part
    )
    return (
        "https://colab.research.google.com/github/"
        f"{GITHUB_REPO}/blob/{GITHUB_BRANCH}/{path}"
    )


def page_url(href: str) -> str:
    """Absolute URL of a dist-relative page, or "" when no base URL is set."""
    if not SITE_BASE_URL:
        return ""
    return "%s/%s" % (SITE_BASE_URL.rstrip("/"), href.lstrip("/"))
