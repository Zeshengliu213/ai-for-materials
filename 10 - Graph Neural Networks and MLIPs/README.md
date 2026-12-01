# 10 · 图神经网络与机器学习原子间势函数（Graph Neural Networks & Machine-Learning Interatomic Potentials）

本模块（对标 EPFL CH-457 *AI for Chemistry* 图网络单元与林雪平大学 LiU 2026 第 17 讲 *Graph Neural Networks*）是整门十讲课程的收官模块：从二维有机分子拓扑图出发，系统打通无向图卷积（`GCN`）、边特征消息传递（`MPNN`）、图注意力网络（`GAT`）、有向消息传递（`Chemprop D-MPNN`）、周期性晶体图卷积（`CGCNN`）、**三体键角与 $E(3)$ 几何等变图网络（`PaiNN` / `MACE`）**，直至驱动原子尺度分子动力学的**自动微分保守力机器学习势函数（MLIP）**。

## 课程文件结构

| 文件 | 内容定位 | 核心知识点 |
| :--- | :--- | :--- |
| `10a_graph_neural_networks.ipynb` | 分子图神经网络：手算消息传递与 `GCN / MPNN / GAT` 对比 | 归纳偏置、分子图（`x`, `edge_index`, `edge_attr`）、2,2'-联噻吩手算感受野、**节点置换等变性 vs. 图读出置换不变性实测**、50 行纯 PyTorch `index_add_` 消息传递与 `collate` 批处理、**`GCN` vs. `MPNN` vs. `GAT` 同集训练对比与给体–受体分子化学键注意力 $\alpha_{ij}$ 可视化**、并苯外推、**深层 GNN 过平滑（Oversmoothing）与残差连接诊断** |
| `10b_chemprop.ipynb` | Chemprop 有向消息传递（D-MPNN）与十讲课程模型总决算 | 有向键消息传递消除无向图原路折返（Tottering $\text{Tr}(B^2)=0$）、`chemprop train` / `chemprop predict`、`--splits-file` 严格锁定同一批 1,896 个 AqSolDB 测试分子、**横跨第 `02`–`10` 讲的全课程模型总排行榜**、有机半导体溶解度预测、***Cell* 2020 新型广谱抗生素 Halicin 亿级跨骨架虚拟筛选全课程技术复盘** |
| `10c_crystal_gnn_and_mlips.ipynb` | 晶体图神经网络（CGCNN）、$E(3)$ 等变性与保守力 MLIP | 周期性晶体多图与高斯径向基（GBF）、40 行纯 PyTorch `MiniCGCNN`、平移/旋转/置换/超胞四大不变性体检、金属与有序合金状态方程拟合、**平面四方 $D_{4h}$ vs. 正四面体 $T_d$ 两体距离几何简并反例与三体键角/$SO(3)$ 等变向量网络破简并实测**、**自动微分保守力 $\mathbf{F}_i = -\nabla_{\mathbf{R}_i} E$（$\nabla\times\mathbf{F}=0$）vs. 非保守直接力预测 NVE MD 能量漂移对比**、`MACE-MP` 通用基础势工作流 |
| `10d_exercises.ipynb` | 第 10 讲基础习题集（8 道自包含编程题） | 分子图双向 `edge_index`、置换等变/不变性、GAT 稀疏邻居 Softmax 注意力、`sum` vs. `mean` 读出、晶体周期近邻配位数、高斯径向基 GBF、三体键角余弦 $\cos\theta_{jik}$ 区分四面体与平面四方、三维多原子自动微分保守力与牛顿第三定律验证 |
| `solutions/10_gnn_solutions.ipynb` | 课堂练习完整参考解答（`10a` + `10b` + `10c`） | 主讲 Notebook 中全部课堂练习（`10a-1`~`10a-4`、`10b-1`~`10b-2`、`10c-1`~`10c-3`）的完整可运行代码与物理讨论 |
| `solutions/10_exercises_solutions.ipynb` | 基础习题集完整参考解答（`10d`） | `10d_exercises.ipynb` 中全部 8 道基础编程题的完整参考答案与断言检验 |

## 十讲课程同一测试集（AqSolDB，1,896 个分子）总榜单

| 模型 | 所属模块 | 输入特征 | 测试集 RMSE ($\log S$) |
| :--- | :---: | :--- | :---: |
| 均值基线 Dummy | `02a` | — | `2.42` |
| 线性回归 / 岭回归 | `02a` | 17 个 RDKit 描述符 | `1.64` |
| 标准化 kNN / RBF-SVR | `02b` | 17 个 RDKit 描述符 | `1.24` |
| 随机森林 / XGBoost | `02c` | 17 个 RDKit 描述符 | `1.17` |
| 前馈全连接网络 MLP | `07a` | 17 个 RDKit 描述符 | `1.17` |
| 随机森林 + 计数指纹 | `05a` | 17 个描述符 + 计数 Morgan 指纹 | `1.11` |
| **手写分子图网络 MPNN / GAT** | `10a` | **分子图（仅原子与化学键）** | **`1.04`** |
| **Chemprop 有向图网络 D-MPNN** | `10b` | **有向键分子图（30 轮默认配置）** | **`1.05`（$R^2 = 0.81$）** |

## 建议学习顺序

1. 依次阅读并运行 `10a` $\to$ `10b` $\to$ `10c`（前置基础：`02`、`06`、`07a`），动手完成穿插在正文中的 `🏋️` 课堂练习，再对照 `solutions/10_gnn_solutions.ipynb` 检验；
2. 独立完成 `10d_exercises.ipynb` 中的 8 道基础编程题，彻底掌握分子/晶体图张量构造、稀疏注意力聚合、三体几何角度与自动微分保守力场的核心代码实现。
