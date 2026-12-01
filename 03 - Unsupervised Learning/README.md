# 03 — 无监督与半监督学习：化学空间地图、家族聚类与催化剂发现（Unsupervised & Semi-Supervised Learning）

在前两讲完成数据清洗与经典监督学习建模后，本讲进入**无监督与半监督学习**：当面对成千上万个没有实验标签（或仅有极少数正例/极少测试预算）的候选分子与配体时，如何规避高维“维数灾难”、用 **PCA / t-SNE** 绘制化学空间地图、用 **K-means / DBSCAN / GMM / 层次家族树**自动划分子家族、用 **图半监督 `LabelSpreading`** 借力无标签样本，并通过 ***Science* (2021) 两阶段共识聚类漏斗**发现新型双核 $\text{Pd(I)}$ 催化剂。

---

## 课程模块结构（`03a`–`03d`）

| 序号 | Notebook | 核心算法原理与直觉主线 | 材料与化学实战案例 | 建议课时 |
| :--- | :--- | :--- | :--- | :--- |
| **03a** | `03a_dimensionality_reduction.ipynb` | **维数灾难**模拟；**PCA 主成分分析**（找方差最大的拍照角度 + 载荷解码）；**非线性 t-SNE** 流形展开与读图三条铁律 | AqSolDB 17 维描述符前 5 主成分保留 >90% 信息；`PC1`（分子尺寸）与 `PC2`（极性 vs 疏水）无监督复现热力学主驱动力；LKB-P 28 维配体流形 | 45–55 min |
| **03b** | `03b_clustering_and_semisupervised.ipynb` | **K-means** 两步舞与轮廓系数；**DBSCAN** 密度连片与异常噪点剔除；**GMM** 软概率椭圆；**凝聚层次聚类**家族树；**Cluster Split** 与**图半监督 `LabelSpreading`** | 双半月含噪点 ARI 对比；LKB-P 膦配体四大家族谱系；AqSolDB 跨簇外推 `GroupKFold`；“50 标 / 950 未标”流形标签传播 | 55–65 min |
| **03c** | `03c_pd_dimer_discovery.ipynb` | 仅凭 **4 个已知正例**、无负例场景破局：**1,000 次随机重启共识聚类（Consensus K-means）**与两阶段“粗筛 + 精筛”漏斗 | 复现 Hueffel et al. (*Science* 2021)：从 348 个 LKB-P 膦配体粗筛至 66 个，再引入 36 维二聚体专属 DFT 描述符精准锁定高潜候选 | 40–50 min |
| **03d** | `03d_exercises.ipynb` | 覆盖 PCA、载荷解读、K-means、DBSCAN、GMM、Cluster Split 与半监督学习的 8 道综合巩固练习 | 统一基于 AqSolDB 与 LKB-P 数据库 | 35–45 min |

### 参考答案（`solutions/`）
- `solutions/03_unsupervised_solutions.ipynb` 与 `solutions/03_exercises_solutions.ipynb`

---

## 数据集说明
- `data/solubility.csv`：AqSolDB 单组分有机分子库（8,438 分子 × 17 维物理化学描述符）；
- `data/LKB_P.csv`（348 个膦配体 × 28 维通用 DFT 描述符）与 `data/Dimer_LKB_P.csv`（66 个候选配体 × 36 维二聚体专属 DFT 描述符），源自 Hueffel et al., *Science* **374**, 1134–1140 (2021)。
