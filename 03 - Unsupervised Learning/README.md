# 03 — 无监督与半监督学习：流形探索、家族聚类与催化剂发现（Unsupervised & Semi-Supervised Learning）

在前两讲完成数据清洗与经典监督学习（回归/分类）建模后，本讲进入**无监督与半监督学习（Unsupervised & Semi-Supervised Learning，对齐 LiU Lecture 07）**：当面对成千上万个没有实验标签（或仅有极少数散落正例/标注预算）的候选分子与配体时，如何直接从物理化学或量子化学特征矩阵 $X$ 出发，规避高维“维数灾难”、绘制二维化学空间流形地图、自动划分分子与配体结构谱系、构建防同系物泄漏的外推评估集，并在小预算条件下通过图标签传播与共识聚类加速新材料发现。

> **特征体系说明**：本模块全程基于预计算表格型物理化学描述符（AqSolDB 单组分分子库 17 维特征）与量子化学 DFT 配体描述符（LKB-P / Dimer-LKB-P），不依赖任何外部化学结构解析包；离散二值分子指纹与化学信息学专用球形排除聚类将在第五讲（`05`）专门展开。

---

## 课程模块结构

| 序号 | Notebook | 核心算法原理（对齐 LiU L07） | 材料与化学实战案例 | 建议课时 |
|---|---|---|---|---|
| **03a** | `03a_dimensionality_reduction.ipynb` | **维数灾难**（距离浓缩 $\max/\min \to 1$ 与超立方体壳层集中）、手写 **PCA**（协方差特征分解 & SVD）、**`KernelPCA` / `Isomap` / `TSNE`** 流形展开及四大读图铁律 | AqSolDB 单组分分子库（8,438 分子）主成分载荷热力学解读、7 种有机半导体投影与 **17 维全空间适用域（AD）体检**、LKB-P 配体流形与**性质悬崖（Activity Cliff）** | 65–80 min |
| **03b** | `03b_clustering_and_semisupervised.ipynb` | 10 行手写 **K-means** 与 `k-means++`、惯性肘部与**分簇轮廓刀片图（Silhouette Diagram）**、**DBSCAN** 密度聚类与异常检测、**高斯混合模型（`GaussianMixture`）** 软概率与 BIC、**凝聚层次聚类树状图**、**图半监督 `LabelSpreading`** | LKB-P 膦配体（28 维 DFT）多级家族树谱系、AqSolDB **Cluster Split（`GroupKFold`）** 外推检验、预算受限下的 **K-means Medoid 冷启动采样**与“50 标 / 950 未标”流形标签传播 | 70–85 min |
| **03c** | `03c_pd_dimer_discovery.ipynb` | 连续过渡空间中的 $k$ 先验定夺、单次聚类边界不稳定性诊断、**1,000 次随机重启共识聚类（Consensus K-means）** 与两阶段漏斗过滤 | 完整复现 Hueffel et al. (*Science* 2021)：仅凭 **4 个已知正例**，结合 LKB-P 与二聚体专属 DFT 描述符，从 348 个膦配体精准浓缩至 21 个新候选并实验证实 8 个新型双核 $\text{Pd(I)}$ 催化剂 | 50–60 min |
| **03d** | `03d_exercises.ipynb` | 覆盖 PCA/SVD 等价验证、载荷排序、新分子适用域诊断、K-means、GMM 软概率、`LabelSpreading` 半监督传播、`GroupKFold` 与 LKB-P 配体近邻检索的 8 道巩固练习 | 统一基于 AqSolDB 单组分分子子集与 LKB-P 数据库 | 35–45 min |
| **参考答案** | `solutions/03_unsupervised_solutions.ipynb`<br>`solutions/03_exercises_solutions.ipynb` | 分别汇总 `03a`–`03c` 全部 **9 道随堂练习**与 `03d` 全部 **8 道基础习题**的完整可运行代码、图表与物理化学解析 | 课后自查 | — |

---

## 与前后模块的呼应

| 前序伏笔与核心痛点 | 本讲在何处深入解答 |
|---|---|
| `01c` / `02a`：描述符高度共线导致线性模型权重正负反转 | **`03a` 第 2–3 节**：PCA 通过正交奇异值分解消除冗余，前 5 个主成分保留 >90% 方差，`PC1`（分子尺寸）与 `PC2`（亲油 vs 极性）无监督复现热力学驱动力 |
| `02b`：高维空间中均匀网格与欧氏近邻为何逐渐失效 | **`03a` 第 1 节**：定量模拟揭示维度从 $2 \to 200$ 时成对距离比 $\max/\min \to 1$ 且 >99% 体积集中于超立方体边界壳层 |
| `02d`：随机交叉验证混入同系物近亲，高估真实外推能力 | **`03b` 第 5 节**：用 17 维物化聚类配合 `GroupKFold` 构建 **Cluster Split**，整簇留出测试真实暴露跨家族外推误差增幅 |
| 新课题起步阶段成千上万候选分子仅测得起几十个标签 | **`03b` 第 5–6 节 & 下一讲 `04`**：先用 **K-means Medoids** 均匀铺设首轮代表点，再用 **`LabelSpreading`** 沿高密度流形传播标签，并为第四讲闭环贝叶斯优化奠定高质量初始集 |

---

## 数据集说明

- `data/solubility.csv`：AqSolDB 水溶解度数据集，通过 `~df["SMILES"].str.contains(r"\.", na=False)` 剔除多组分盐类后含 **8,438 个单组分分子**及预计算的 **17 个物理化学描述符**；
- `data/LKB_P.csv`（348 个膦配体的 28 个通用 DFT 描述符）与 `data/Dimer_LKB_P.csv`（66 个膦配体的 36 个二聚体专用 DFT 描述符），源自 Hueffel et al., *Science* **374**, 1134–1140 (2021)。
