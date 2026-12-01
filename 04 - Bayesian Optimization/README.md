# 04 — 贝叶斯推断、贝叶斯优化与自动驾驶实验室（Bayesian Optimization & Self-Driving Labs）

在前三讲中，我们学习的监督学习与无监督流形分析大多建立在“已经拥有成百上千条静态数据”的前提之上。然而在真实的材料工艺开发（如氧化物/钙钛矿薄膜沉积温度与氧分压调控）与有机催化合成条件筛选（如配体、添加剂、碱与底物组合寻优）中，每一次实验都耗费宝贵的时间与试剂，课题起步阶段往往只有寥寥几个带噪实验点。

本讲对齐 **Linköping University (LiU) Lecture 08**，从**贝叶斯定理（Bayes' Theorem）与序贯信念更新**出发，系统讲授小样本不确定性量化引擎——**高斯过程回归（Gaussian Process Regression, GPR）**，以及主动实验设计、**多目标帕累托贝叶斯优化（Multi-Objective Pareto BO）**与**闭环自动驾驶实验室（Self-Driving Labs, SDL）**！

> **特征体系说明**：本模块全程采用预计算物理化学表格描述符（AqSolDB 单组分分子库 17 维特征）与无标签化学式/官能团统计描述符（Buchwald–Hartwig 偶联反应库），零外部化学结构解析包依赖；离散分子结构指纹与 Tanimoto 分子核将在第五讲（`05`）专门展开。

---

## 课程模块结构

| 序号 | Notebook | 核心算法原理（对齐 LiU L08） | 材料与化学实战案例 | 建议课时 |
|---|---|---|---|---|
| **04a** | `04a_bayesian_inference_and_gpr.ipynb` | **贝叶斯定理**（先验、似然、后验与序贯信念更新）、**高斯朴素贝叶斯（`GaussianNB`）**、二维条件正态方差收缩、**`RBF` / `Matern` / `WhiteKernel`**、10 行 NumPy 手写 GPR 后验解析解与异方差误差棒 | 发光量子产率连续复测信念收敛、AqSolDB 快速概率筛查基线、17 维表格 GPR 不确定性校准与有机半导体（`C8-BTBT`、`rubrene`）**原生适用域（AD）自动预警** | 65–80 min |
| **04b** | `04b_bayesian_optimization_and_sdl.ipynb` | 四步主动学习闭环、手写三大采集函数（**`PI` / `EI` / `UCB`**）、贝叶斯超参数调优（Bayesian HPO）、**多目标帕累托前沿（Pareto Front & Hypervolume）**、**`Kriging Believer` 并行批次推荐** | 1D/2D 退火温度–前驱体配比寻优、**Buchwald–Hartwig 3,955 催化偶联反应**（25 次实验 <0.7% 预算找到 >95% 产率）、调优 `XGBRegressor`、透明导电薄膜（电导率 vs 光学带隙）双目标寻优与 4 通道机器人孔板闭环 SDL | 75–90 min |
| **04c** | `04c_exercises.ipynb` | 覆盖贝叶斯公式与 `GaussianNB`、RBF 核矩阵、GPR 拟合与置信带、`WhiteKernel` 噪声剥离、`PI`/`EI`/`UCB` 对比、Buchwald–Hartwig 10 步寻优及**帕累托非支配前沿识别**的 8 道巩固练习 | 附预期输出提示，循序渐进自测 | 35–45 min |
| **参考答案** | `solutions/04_bo_solutions.ipynb`<br>`solutions/04_exercises_solutions.ipynb` | 分别汇总 `04a`–`04b` 全部 **6 道随堂练习**与 `04c` 全部 **8 道基础习题**的完整可运行代码、图表与物理化学解析 | 课后自查 | — |

---

## 与前三讲的前后呼应

| 前序模块伏笔与痛点 | 本讲在何处兑现与升华 |
|---|---|
| `02b`：高通量稀有正例筛查中的基础概率陷阱（Base-Rate Neglect） | **`04a` 第 1 节 & 练习 `04a-1`**：用序贯贝叶斯更新定量证明单次阳性仅 19% 真阳性，而独立二次复测即可将后验置信度推升至 >72% |
| `02b` / `03a`：传统回归器在外推时盲目自信，需额外写 kNN 适用域检查 | **`04a` 第 5 节**：多维 Matérn-GPR 将“远离训练支撑集”原生转化为后验标准差 $\sigma(\mathbf{x})$ 自动退回先验上限报警 |
| `02d`：多超参数网格搜索（`GridSearchCV`）遭遇指数级组合爆炸 | **`04b` 第 4 节**：以 GP-EI 驱动 Bayesian HPO，仅探索 18 / 270（6.7%）配置即可找到显著优于随机搜索的 `XGBRegressor` 超参数 |
| `03b`：K-means Medoid 静态首轮冷启动铺点之后如何继续动态迭代 | **`04b` 第 3 & 5 节**：从初始少量实验出发，结合单目标/多目标采集函数与 `Kriging Believer` 并行孔板策略实现闭环自动驾驶实验 |

---

## 数据集说明

- `data/solubility.csv`：AqSolDB 水溶解度数据集（过滤含 `.` 的多组分盐类后含 **8,438 个单组分分子**及预计算的 **17 个物理化学描述符**），用于 `04a` 的 `GaussianNB` 筛查与多维 GPR 适用域自检，以及 `04b` 的 Bayesian HPO；
- `data/bh-reactions.csv`：Buchwald–Hartwig 钯催化碳氮偶联高通量实验数据集（Ahneman et al., *Science* **360**, 186–190, 2018），共 **3,955 个反应配方**及实测产率 `yield`，用于 `04b` 单步主动寻优、并行 4 孔板自驾驶实验室模拟及 `04c` 巩固习题。
