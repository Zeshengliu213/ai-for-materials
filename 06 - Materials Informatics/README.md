# 06 — 无机晶体与工程材料信息学（Materials Informatics）

在第五讲完整建立**分子信息学与三维局部几何不变性**的基础上，第六讲正式迈入**无限周期性晶体与真实工程材料**的世界（全面对齐林雪平大学 LiU 2026 Lecture 11 体系）。

本讲由 3 个层层递进的讲义分册 + 1 套综合习题组成，贯穿从原子晶胞、量子电子结构一直到工业热机械工艺的完整链条：
1. **晶体与点缺陷怎么在计算机里表示？（`06a`）**——晶格 + 基元 + 分数坐标、周期性最小镜像约定、空间群搭建多晶型、`SpacegroupAnalyzer` 原始胞 $O(N^3)$ 算力加速与 `symprec` 容差纪律、超胞氧空位/异价掺杂对称性破缺，以及 **CIF / COD / Materials Project (`mp-api`)** 数据生态；
2. **算出来的结构是什么相？在真空和酸碱电解液里能不能活？电子基因是什么？（`06b`）**——模拟粉末 XRD 与系统消光、稳健剔除 AFLOW 脏单质参考态（`S8 / Ta8`）与 0 K 热力学凸包（$E_{\text{hull}}$）、**零 API Key 构建完整水系电化学 Pourbaix（$\text{pH}$–$E$）相图**（免疫/腐蚀/钝化与 $1.23\text{ V}$ 水分解窗口），以及从电子态密度（DOS/PDOS）定量提取 **带隙 $E_g$、$g(E_F)$ 与 Hammer–Nørskov 催化 $d$ 带中心 $\varepsilon_d$**；
3. **怎样从百万级组合空间筛出新材料，又怎样跨过“理想单晶”鸿沟建模真实工程材料？（`06c`）**——15 行透明 Python 实现 **`SMACT` 氧化态电中性与鲍林电负性过滤器**（毫秒级砍掉 $>90\%$ 废案）、`Magpie` 110 维组成特征与触目惊心的**留出整类化学外推悬崖（$R^2: 0.83 \to 0.19$）**、NOMAD 透明导电氧化物晶胞几何与 **Behler–Parrinello $G^2$ 局部径向对称指纹**，最后用铝合金热机械处理实战证明：**“晶体结构不是材料的全部——纯成分模型彻底失效（$R^2 < 0.35$），唯有多尺度融合‘成分 + 工艺历史’才能实现 $R^2 > 0.90$ 并捕获 T6 峰值时效与过时效软化！”**

---

## 课程模块结构

| 序号 | Notebook | 核心内容 | 建议课时 |
|---|---|---|---|
| **06a** | `06a_crystal_structures_defects_and_databases.ipynb` | **晶体结构、对称性、点缺陷与数据库**：PBC 与最小镜像约定、`Structure.from_spacegroup`（岩盐、钙钛矿、金刚石、锐钛矿/金红石多晶型）、`SpacegroupAnalyzer`（原始胞 vs. 常规胞、Wyckoff 位点、`BaTiO3` 铁电微畸变 `symprec` 陷阱）、$2\times 2\times 2$ 超胞氧空位 $V_{\text{O}}^{\bullet\bullet}$ 与 La 掺杂、CIF 无损往返、COD 与 `mp-api`（均离线安全）、三维局部配位诊断与 `py3Dmol` 视图 | 65–80 min |
| **06b** | `06b_xrd_thermodynamics_and_electronic.ipynb` | **模拟 XRD、热力学凸包、Pourbaix 图与电子态密度**：布拉格定律与结构因子系统消光（`NaCl / KCl / Si`）、锐钛矿 vs. 金红石多晶型 XRD 指纹、AFLOW 单质参考态稳健清洗（揪出 `S8 / Ta8`）、`Ti-O` 0 K 凸包与 Magnéli 亚稳相、1,929 个钙钛矿 Goldschmidt 容差因子、**Nernst 方程推导与水系 `Zn-H2O` Pourbaix（$\text{pH}$–$E$）相图及 $\Delta G_{\text{pbx}}$ 热图**、**DOS / PDOS 提取 $E_g, g(E_F), \varepsilon_d, W_d$ 与过渡金属催化吸附线性标度律** | 80–95 min |
| **06c** | `06c_materials_screening_and_process_ml.ipynb` | **高通量虚拟筛选与真实工艺信息学**：**15 行纯 Python + Pymatgen 实现 `SMACT` 电中性与鲍林电负性过滤器**、`Magpie` 110 维 CBFV、AFLOW 带隙回归/金属分类、**留出整类化学外推悬崖**、光伏筛选漏斗 PBE 尺度健全性校准、NOMAD $(\text{Al,Ga,In})_2\text{O}_3$ 多晶型基准与 **Behler–Parrinello $G^2$ 超胞不变径向指纹**、**铝合金成分 vs. 热机械工艺历史机器学习（$R^2 < 0.30 \to R^2 > 0.92$，精准复现 T6 峰值与过时效软化）** | 80–95 min |
| **06d** | `06d_exercises.ipynb` | **第六讲综合巩固与实战习题（9 题）**：覆盖闪锌矿 `GaAs`、模拟 XRD 与 `bcc` 铁系统消光、`Cu-O` 凸包、Pourbaix Nernst 斜率、DOS $d$ 带中心积分、**SMACT 电荷平衡筛选器**、CBFV 外推、NOMAD 形成能与铝合金成分–工艺建模对比 | 55–70 min |
| **参考答案** | `solutions/06_materials_solutions.ipynb`<br>`solutions/06_exercises_solutions.ipynb` | 分别汇总 `06a`–`06c` 随堂练习（9 道）与 `06d` 综合习题（9 道）的完整已运行代码、图表与材料学深度解析 | 课后自查 |

---

## 数据集说明

| 文件 | 规模 | 内容与来源 | 用于 |
|---|---|---|---|
| `data/bandgap_aflow.csv` | 27,767 行 | AFLOW 数据库 DFT（PBE）带隙（Wang et al., *Chem. Mater.* **32**, 4954, 2020） | `06c`、`06d` |
| `data/energy_per_atom_aflow.csv` | 27,770 行 | 同源 DFT 每原子总能（含 `S8`、`Ta8` 异常单质清洗教学案例） | `06b`、`06c`、`06d` |
| `data/magpie_element_properties.csv` | 97 元素 × 22 属性 | Magpie 元素基础物性表（Ward et al., *npj Comput. Mater.* **2**, 16028, 2016） | `06c`、`06d` |
| `data/perovskite_stability.csv` | 1,929 行 | 氧化物钙钛矿 DFT $E_{\text{hull}}$ 与形成能基准表 | `06b` |
| `data/tco_algaino_nomad.csv` | 2,400 行 | NOMAD 透明导电氧化物 $(\text{Al,Ga,In})_2\text{O}_3$ 多晶型基准（Sutton et al., *npj Comput. Mater.* **5**, 85, 2019） | `06c`、`06d` |
| `data/al_alloy_processing.csv` | 360 行 × 12 列 | **本讲新增**：2xxx / 6xxx / 7xxx 变形铝合金化学成分（`Mg, Si, Cu, Zn wt%`）+ 五维热机械工艺历史（固溶温度、淬火速率、时效温度、时效时间、冷形变量）$\to$ 屈服强度与延伸率数据集（基于 Shercliff–Ashby 析出动力学与真实实验噪声标定） | `06c` 第 4 节、`06d` 习题 9 |

> **零密钥、零外网强依赖承诺**：本讲所有讲义与参考答案均无需 Materials Project API Key 或外网连接即可 100% 离线跑通。
