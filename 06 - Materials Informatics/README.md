# 06 — 无机与晶体材料信息学（Materials Informatics）

前五讲的研究对象都是**分子**：一个 SMILES 唯一确定一个有边界的原子团。但 $\text{SrTiO}_3$、$\text{TiO}_2$、$\text{CsPbI}_3$ 这样的无机晶体**没有分子**，只有无限重复的周期性点阵；同一个化学式 $\text{TiO}_2$ 还对应着金红石、锐钛矿、板钛矿三种性质迥异的材料——**组成不足以确定材料**。

本讲换一套工具：用 **pymatgen** 表示晶体结构、做对称性分析、构建超胞与点缺陷；打通 **CIF / COD / Materials Project** 三个数据源；再回答材料信息学最实际的三个问题——**合成出来的是什么相（模拟 XRD）、这个化合物能不能存在（热力学凸包）、怎么从几万个候选里挑出值得做的（组成描述符 + 高通量筛选）**。

贯穿全讲的一条主线是**诚实**：一条脏数据能污染上千条形成能；一个随机划分下 $R^2 = 0.83$ 的模型外推到氟化物只剩 $0.19$；一个照搬教科书带隙窗口的筛选漏斗，会把已知的光伏材料全部筛掉。

---

## 课程模块结构

| 序号 | Notebook | 核心内容 | 建议课时 |
|---|---|---|---|
| **06a** | `06a_crystal_structures_and_databases.ipynb` | **晶体结构、对称性与数据库**：晶格 + 基元与分数坐标、周期性边界与最小镜像约定、`Structure.from_spacegroup` 搭建岩盐/钙钛矿/金刚石、`SpacegroupAnalyzer` 原始胞 vs 常规胞与 Wyckoff 位置、`symprec` 的陷阱、超胞与点缺陷（氧空位、La 掺杂）即对称性破缺、CIF 读写往返、**COD 在线检索**（带离线回退）、Materials Project API 用法及**三维晶胞/氧空位局部配位检视（含 `py3Dmol` 交互视图）** | 65–80 min |
| **06b** | `06b_xrd_phase_diagram_screening.ipynb` | **XRD、凸包、高通量筛选与局部几何表征**：布拉格定律与结构因子、系统消光、锐钛矿 vs 金红石物相鉴别、**元素参考态脏数据**（`S8 = -23.6 eV/atom`）稳健剔除、Ti–O 热力学凸包、Goldschmidt 容差因子、Magpie 组成特征向量（CBFV）、**外推悬崖**、光伏筛选漏斗，以及 **NOMAD $(\text{Al,Ga,In})_2\text{O}_3$ 透明导电氧化物基准（组成 vs 晶胞几何破除多晶型天花板）与局部径向对称函数（$G^2$/ACSF 思想）** | 90–105 min |
| **06c** | `06c_exercises.ipynb` | **第六讲基础与实战习题（9 题）**：闪锌矿 GaAs 建模与键长、对称性与原始胞、碘铅钙钛矿容差因子、模拟 XRD 与布拉格反算、bcc 铁系统消光、稳健形成能计算、Cu–O 凸包、CBFV 外推测试及 **NOMAD 透明导电氧化物形成能组成 vs 晶胞几何预测** | 45–60 min |
| **参考答案** | `solutions/06_materials_solutions.ipynb`<br>`solutions/06_exercises_solutions.ipynb` | 分别汇总 `06a`–`06b` 随堂练习（6 道）与 `06c` 基础巩固习题（8 道）的完整可运行代码、图表与解析 | 课后自查 |

---

## 与前几讲的前后呼应

| 前序模块埋下的伏笔 | 本讲在何处兑现与深化 |
|---|---|
| `01d`：SMILES 唯一描述一个分子 | **`06a` 第 1 节**：晶体需要“晶格 + 基元 + 空间群”三件套；$\text{TiO}_2$ 一个化学式对应三种多晶型，CIF 才是晶体世界的 SMILES |
| `02b`：随机划分 vs Scaffold Split，随机划分会高估外推能力 | **`06b` 第 8 节**：材料版的同一教训——留出整类化学后 $R^2$ 从 0.83 崩到 0.19（氟化物）、0.32（氧化物） |
| `02b` / `04a`：适用域检查与高斯过程不确定性 $\sigma(x)$ | **`06c` 习题 8**：外推难度取决于留出的化学离训练分布多远（氯化物 0.76 → 0.51，跌幅远小于氟化物） |
| `05a`：描述符要有物理意义，SHAP 告诉我们模型在用什么 | **`06b` 第 6–7 节**：Magpie CBFV 是分子描述符思想在无机材料上的平移；随机森林自己学到“元素带隙与电负性最重要” |
| `05b`：PubChem 自由文本要自己写解析器，数据工程是主体 | **`06b` 第 4 节**：公开 DFT 数据库里一条 `S8 = -23.6 eV/atom` 会把含硫化合物的形成能带偏约 10 eV/atom；中位数 + 2 eV 容差的稳健参考态 |
| `05b`：Yalkowsky 方程揭示熔点（晶格能）不在 2D 描述符里 | **`06b` 第 4–5 节**：晶格稳定性的正式判据——热力学凸包与 $E_{\text{hull}}$；以及纯几何的 Goldschmidt 容差因子为何只是窗口型判据（$r = 0.07$） |
| 本讲 → `10`：DFT 计算量随原子数三次方增长 | **`06a` 练习 06a-2**：模拟 1% 掺杂需要 625 原子超胞、约 $2\times10^6$ 倍计算量——这正是第十讲机器学习势函数（MACE）要解决的问题 |

---

## 数据集说明

| 文件 | 规模 | 内容与来源 | 用于 |
|---|---|---|---|
| `data/bandgap_aflow.csv` | 27,767 行（`formula, band_gap`） | AFLOW 数据库 DFT（PBE）带隙，经 Wang 等人 *Chem. Mater.* **32**, 4954 (2020) 整理去重 | `06b` 第 7–9 节、`06c` 习题 8 |
| `data/energy_per_atom_aflow.csv` | 27,770 行（`formula, energy_per_atom`） | 同一来源的 DFT 每原子总能（eV/atom），含 144 条单质参考态；**其中 `S8`、`Ta8` 两条为异常值**，本讲用作数据清洗案例 | `06b` 第 4、9 节，`06c` 习题 6–7 |
| `data/magpie_element_properties.csv` | 97 个元素 × 22 个属性 | Magpie 元素属性表（Ward et al., *npj Comput. Mater.* **2**, 16028, 2016） | `06b` 第 6 节、`06c` 习题 8 |
| `data/perovskite_stability.csv` | 1,929 行（`formula, e_above_hull_meV, formation_energy_eV_atom, citation`） | 已发表的氧化物钙钛矿 DFT 稳定性数据（每行保留原始文献 DOI） | `06b` 第 5 节 |
| `data/tco_algaino_nomad.csv` | 2,400 行（组分、空间群、晶胞长度与夹角、DFT 带隙与形成能） | NOMAD 2018 透明导电氧化物基准数据集（Sutton et al., *npj Comput. Mater.* **5**, 85, 2019；源自 LiU 2026 新版案例） | `06b` 第 10 节、`06c` 习题 9 |

> 所有数据都已打包在 `data/` 中，**本讲不需要任何 API Key、也不依赖网络即可完整跑通**。`06a` 的 COD 在线检索与 Materials Project 查询均为可选加餐，网络不通或没有密钥时会自动跳过并改用内置的文献晶胞参数。

---

## 依赖说明

本讲依赖 `pymatgen`（已在课程 `requirements.txt` 中）：

```bash
pip install pymatgen
```

`pymatgen` 对 `numpy` / `scipy` / `spglib` 的版本比较敏感，建议在干净的虚拟环境或 Colab 中运行。Materials Project 查询需要另装 `mp-api` 并把密钥放进环境变量 `MP_API_KEY`——**不要把密钥写进 Notebook**。
