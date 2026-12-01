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

SITE_TITLE = "AI for Materials Science"
SITE_SUBTITLE = "材料人工智能实战课程 · 研究生课程门户"
SITE_DESCRIPTION = (
    "面向零编程基础材料/化学/物理研究生的一学期 AI 实战课程："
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
}

# ---------------------------------------------------------------------------
# Home-page knowledge roadmap: the conceptual path through the ten modules.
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
}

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
