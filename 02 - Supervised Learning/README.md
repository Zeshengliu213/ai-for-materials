# 02 — 监督学习：经典算法数学直觉、异构流水线与外推验证（Supervised Learning）

在第一模块打牢 Python 基础语法、Pandas 表格清洗与 SciPy 科学计算之后，本模块采用**“底层数学/几何直觉（拒绝调包黑箱） + 纯净单组分 AqSolDB 与有机半导体真实实例”**双线并重的方式，通过四节高内聚实战讲义（`02a`–`02d`）与一套综合通关习题（`02e`），系统掌握全部经典监督学习算法与防坑验证工程。

全模块统一基于 **AqSolDB 水溶解度数据集**（`data/solubility.csv`，经纯 Pandas 字符串规则 `~SMILES.str.contains(r"\.")` 剥离盐类混杂后共 **8,438 个纯净单组分有机分子、17 个预计算物理化学描述符**，固定 `test_size=0.2, random_state=42`），并在并苯同系物及典型有机半导体（`BTBT`、`C8-BTBT`、`Rubrene`、`TIPS-Pentacene`）上开展外推压力测试与适用域诊断。

> **📌 与第五模块（Module 05）的衔接说明**：本模块完全不依赖任何外部化学结构解析库，专注于在现成物理化学数值与类别表格上把算法与验证做透；关于如何直接从分子结构构建 2048 维分子指纹、Bemis–Murcko 化学骨架划分（Scaffold Split）以及 SHAP 归因，将在 **Module 05** 专门展开并与本章基准正面比拼。

---

## 模块结构（`02a`–`02e`）

| 序号 | Notebook | 核心算法原理与工程机制 | 材料实例与关键指标（8,438 纯净子集） | 建议课时 |
| :--- | :--- | :--- | :--- | :--- |
| **02a** | `02a_regression_and_regularization.ipynb` | **`scikit-learn` 万能三行范式**；平均值瞎猜基线 $\to$ 单特征线性回归；**6 行 NumPy 标量梯度下降（“蒙眼下山法”）**；多项式**欠拟合 vs 过拟合** U 型曲线；17 维共线性“拔河”破案与 **Ridge ($L_2$) / Lasso ($L_1$)** 正则化路径 | Dummy 基线（RMSE `2.338`）$\to$ 单特征 `MolLogP`（`1.528`）$\to$ 17 维线性与正则化模型（`1.379–1.399`，$R^2 \approx 0.65$） | 60–75 min |
| **02b** | `02b_classification_knn_and_svm.ipynb` | **10 行手写感知机** $\to$ Sigmoid 二元逻辑回归；PR 曲线、Specificity、阈值移动与**高通量基础概率陷阱**；**Softmax 三分类回归与多类交叉熵**（`Macro-F1` vs `Weighted-F1`）；特征缩放、**kNN** 与 **SVM / RBF-SVR** | 置换重要性印证 Yalkowsky 溶解度方程；特征缩放使 kNN RMSE 从 `1.375` 降至 **`1.137`**，`RBF-SVR` 达 **`1.063`**（$R^2 = 0.793$） | 75–90 min |
| **02c** | `02c_trees_and_ensembles.ipynb` | **12 行手写 CART 贪心切分**（MSE & Gini）、旋转敏感性与深树过拟合；异构 **Voting**、**Random Forest（含免费袋外验证 `oob_score=True`）** vs **Gradient Boosting & XGBoost** 串行拟合残差 | 随机森林（RMSE **`1.034`**，`OOB R² = 0.810`）、`XGBoost`（RMSE **`1.016`**，$R^2 = 0.811$）；**并苯系列（苯 $\to$ 并五苯）外推水平截断证明** | 60–75 min |
| **02d** | `02d_pipelines_validation_and_ad.ipynb` | **脏表格异构流水线**（`SimpleImputer` + `OneHotEncoder` + `ColumnTransformer` + `Pipeline` 封死数据泄漏）；`GridSearchCV` vs `RandomizedSearchCV`；`learning_curve`；**结构家族 `GroupKFold` 与重原子尺寸外推**；**17 维 kNN 适用域（AD）** | 现场揭穿白噪声预处理泄漏假阳性；尺寸外推（`HeavyAtom <= 22` $\to$ `> 22`）RMSE 跃升预警；成功自动拦截越界有机半导体（`C8-BTBT`、`Rubrene`） | 60–75 min |
| **02e** | `02e_exercises.ipynb` | **8 道综合实战习题**：覆盖 OLS/Ridge/ElasticNet、PR-AUC 与阈值移动、Softmax 三分类 `Macro-F1`、kNN/SVR 缩放、RF `oob_score` vs XGBoost、异构 `ColumnTransformer` 与 `GroupKFold` 外推 | 配套完整可执行参考答案 | 45–60 min |

### 参考答案（`solutions/`）
- `solutions/02_supervised_solutions.ipynb`：`02a`–`02d` 全部随堂练习（`🏋️ 练习`）的完整可执行解答；
- `solutions/02_exercises_solutions.ipynb`：`02e_exercises.ipynb` 全部 8 道综合习题的完整可执行解答。
