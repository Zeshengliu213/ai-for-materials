# 02 — 监督学习：经典算法家族演进与科研防坑工程（Supervised Learning）

在第一模块打牢 Python 基础语法、Pandas 表格清洗与 SciPy 科学计算之后，本模块采用**“经典算法家族演进（零门槛直觉 + 形象比喻） + 纯净单组分 AqSolDB 与有机半导体真实实例”**双线并重的方式，通过五节高内聚实战讲义（`02a`–`02e`）与一套综合通关习题（`02f`），系统掌握经典监督学习全貌与科研防坑验证工程。

全模块统一基于 **AqSolDB 水溶解度数据集**（`data/solubility.csv`，经纯 Pandas 字符串规则 `~SMILES.str.contains(r"\.")` 剥离盐类混杂后共 **8,438 个纯净单组分有机分子、17 个预计算物理化学描述符**，固定 `test_size=0.2, random_state=42`），并在并苯同系物及典型有机半导体（`BTBT`、`C8-BTBT`、`Rubrene`、`TIPS-Pentacene`）上开展外推压力测试与适用域诊断。

> **📌 与第五模块（Module 05）的衔接说明**：本模块完全不依赖任何外部化学结构解析库，专注于在现成物理化学数值与类别表格上把算法与验证做透；关于如何直接从分子结构构建 2048 维分子指纹、Bemis–Murcko 化学骨架划分（Scaffold Split）以及 SHAP 归因，将在 **Module 05** 专门展开并与本章基准正面比拼。

---

## 模块结构（`02a`–`02f`）

| 序号 | Notebook | 核心算法家族与直觉主线 | 材料实例与关键指标（8,438 纯净子集） | 建议课时 |
| :--- | :--- | :--- | :--- | :--- |
| **02a** | `02a_regression_and_regularization.ipynb` | **线性回归家族**：`scikit-learn` 万能三行；平均值瞎猜基线 $\to$ **一元线性回归** $\to$ **6 行梯度下降（蒙眼下山）** $\to$ 多项式欠/过拟合 $\to$ **17 维多元线性回归**与共线性“拔河”破案 $\to$ **Ridge ($L_2$) / Lasso ($L_1$)** 预算罚款 | Dummy 基线（RMSE `2.338`）$\to$ 单特征 `MolLogP`（`1.528`）$\to$ 17 维线性与正则化模型（`1.379–1.399`，$R^2 \approx 0.65$） | 55–65 min |
| **02b** | `02b_linear_classification.ipynb` | **线性分类家族**：高通量筛选“是非题”与**准确率陷阱**（Precision / Recall）；**6 行手写感知机（铁面裁判）** $\to$ **逻辑回归（Sigmoid 概率开关 + 阈值移动 + ROC）** $\to$ **Softmax 三分类回归**与 3×3 混淆矩阵 | 逻辑回归二分类 `ROC-AUC = 0.936`；阈值 `0.5 → 0.3` 将 Recall 从 `0.734` 提至 `0.865`；Softmax 三分类 `Macro-F1 = 0.725` | 50–60 min |
| **02c** | `02c_knn_and_svm.ipynb` | **距离与核边界算法**：**kNN（物以类聚）**与**特征缩放震撼对比**、邻居数 $k$ 权衡；**SVM（最宽马路 + RBF 核升维一刀切）**与 **RBF-SVR 平滑容错管道** | 特征缩放使 kNN RMSE 从 `1.356` 暴降至 **`1.118`**；`RBF-SVR` 进一步刷至 **`1.054`**（$R^2 = 0.797$） | 45–55 min |
| **02d** | `02d_trees_and_ensembles.ipynb` | **树模型与集成学习**：**CART 决策树**贪心切分与深树过拟合；异构 **Voting**、**随机森林（含免费袋外验证 `oob_score=True`）** vs **梯度提升树 / XGBoost** 串行接力纠错 | 随机森林（RMSE **`1.034`**，`OOB R² = 0.810`）、`XGBoost`（RMSE **`1.016`**，$R^2 = 0.811$）；**并苯系列外推水平截断证明** | 55–65 min |
| **02e** | `02e_pipelines_validation_and_ad.ipynb` | **科研防坑工程**：脏表格异构流水线（`SimpleImputer` + `OneHotEncoder` + `ColumnTransformer` + `Pipeline` 封死数据泄漏）；交叉验证与超参数搜索；学习曲线；**结构家族 `GroupKFold` 与尺寸外推**；**17 维 kNN 适用域（AD）** | 现场揭穿白噪声预处理泄漏假阳性；尺寸外推 RMSE 跃升预警；自动拦截越界有机半导体（`C8-BTBT`、`Rubrene`） | 55–65 min |
| **02f** | `02f_exercises.ipynb` | **8 道综合实战习题**：覆盖线性/正则化、分类阈值与 Softmax、kNN/SVR 缩放、RF `oob_score` vs XGBoost、异构 `ColumnTransformer` 与 `GroupKFold` 外推 | 配套完整可执行参考答案 | 45–60 min |

### 参考答案（`solutions/`）
- `solutions/02_supervised_solutions.ipynb`：`02a`–`02e` 全部随堂练习（`🏋️ 练习`）的完整可执行解答；
- `solutions/02_exercises_solutions.ipynb`：`02f_exercises.ipynb` 全部 8 道综合习题的完整可执行解答。
