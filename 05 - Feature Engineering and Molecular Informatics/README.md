# 05 — 化学信息学、特征工程与可解释 AI（Feature Engineering & Molecular Informatics）

在前四讲（`01`–`04`）完成 Python 科学计算与经典表格机器学习的基础上，**第五讲是整门课程的分子信息学（Cheminformatics）、物理特征工程与可解释人工智能（XAI）中枢**（深度对齐林雪平大学 LiU 2026 Lecture 09 & Lecture 10）。

本讲回答从真实化学分子通往可靠科学发现的四个核心问题：
1. **怎样把烧瓶里的分子无歧义地变成计算机能读懂的数字？**——从化学标识符层级（俗名 $\to$ 分子式同分异构歧义 $\to$ IUPAC $\to$ **InChI / InChIKey** 跨库主键 $\to$ **Canonical SMILES** $\to$ **SMARTS**），到 RDKit 分子图清洗（剥离 `AqSolDB` 中 **1,044 条多组分盐**），再到物理化学描述符、`MACCS` 字典指纹与 `Morgan / ECFP` 环形哈希指纹（修复二值指纹在并苯/齐聚物上的 `Tanimoto = 1.0` 盲区！）；
2. **怎样用物理直觉造特征、在无泄漏流水线里删冗余？**——用自定义 `TransformerMixin` 构造无量纲强度比值（极性表面占比、芳香原子占比、氢键密度与环密度），在严格的 `Pipeline` 内对比准常量过滤、Pearson 共线性剪枝、捕捉非单调火山曲线的 **互信息（Mutual Information）**、`LassoCV` 与 `RFE`（**34 维 $\to$ 10 维精度零损失**）；
3. **模型凭什么判这一个具体分子难溶或有毒？**——从合作博弈论四条公理出发，手写 16 个子集模型的**精确 Shapley 值**，再用 `shap.TreeExplainer` 给出全局蜂群图与单分子瀑布图，揭示共线性下 MDI、置换重要性与 SHAP 的本质分野；
4. **怎样跨入三维空间、遵守物理对称性并补齐固态晶格拼图？**——从 ETKDGv3 + Boltzmann 构象系综与 PMI 形状三角，进一步推导**为什么直接喂 $(x,y,z)$ 坐标必然失败**，亲手实现严格满足平移/旋转/置换不变性的 **库仑矩阵（Coulomb Matrix）** 与 **原子中心对称函数（ACSF 径向 $G^2$ / 角向 $G^4$）及 SOAP 直观**（直通第 06 讲晶体与第 10 讲机器学习势函数！），最后用 PubChem API 抓回真实实验熔点 $T_m$，将 Yalkowsky 溶解度方程预测误差压低 **~31%**。

---

## 课程模块结构

| 序号 | Notebook | 核心内容 | 建议课时 |
|---|---|---|---|
| **05a** | `05a_molecular_representations_and_rdkit.ipynb` | **化学标识符、RDKit 分子图与分子指纹**：标识符层级与 `InChIKey` / `Canonical SMILES` 跨库去重、`SMARTS` 子结构高亮检索、`AqSolDB` 清洗（拦截非法 SMILES 与 1,044 条多组分盐）、0D–2D 描述符 vs. `MACCSkeys`（166 bits）vs. `Morgan / ECFP`（位碰撞可视化、二值 vs. 计数指纹修复并四苯/并五苯 `Tanimoto=1.0` 盲区）、**XGBoost 四套表征大考**、**Bemis–Murcko 骨架划分（Scaffold Split）** 与 **Taylor–Butina 指纹聚类** | 75–90 min |
| **05b** | `05b_feature_engineering_and_shap.ipynb` | **领域特征构造、无泄漏筛选与 SHAP 归因**：强度比值特征构造（`PolarSurfaceFrac`、`AromaticAtomFrac`、`HBondRatio`、`RingDensity`）及预测增益检验、无泄漏 `Pipeline` 特征选择三部曲（准常量筛查、Pearson 共线性剪枝、捕捉倒 U 型窗口的 **`mutual_info_regression` 互信息**、`LassoCV` 与 `RFE/RFECV` 34 $\to$ 10 维）、小样本高维选择性泄漏警示、Shapley 四公理与 **16 模型手写精确 Shapley 值**、`TreeExplainer` 蜂群图/并苯瀑布图、强共线性下 MDI vs. 置换重要性 vs. SHAP 正面对比 | 75–90 min |
| **05c** | `05c_3d_conformers_geometry_and_databases.ipynb` | **三维构象、几何不变性表征与分子数据库**：ETKDGv3 + MMFF94 构象系综、Boltzmann 加权与 RMSD 去重、PMI 形状三角（`NPR1/NPR2`、`Asphericity`、`PBF`）、**三维笛卡尔坐标失效证明**、**距离矩阵与库仑矩阵（$C_{ij}$ 特征值谱/行范数排序区分异构体与构象）**、**ACSF（径向 $G^2$ 与角向 $G^4$ 分辨 $sp/sp^2/sp^3$）与 SOAP 局部环境直观**、分子数据生态全景（PubChem / QM9 / ZINC / ChEMBL / MoleculeNet）、PubChem PUG-REST & PUG-View（含离线自动回退）兑现 **Yalkowsky 熔点 $T_m$ 伏笔（RMSE 降低 ~31%）** | 75–90 min |
| **05d** | `05d_exercises.ipynb` | **第五讲综合巩固与实战习题（10 题）**：覆盖 `InChIKey` 去重、`MACCS` vs. `Count Morgan`、`Murcko Scaffold Split`、物理比值 + 互信息筛选、无泄漏 `Pipeline RFE`、两特征精确 Shapley 手算、ETKDG + NPR/PBF、**库仑矩阵旋转/平移/置换不变性验证**，以及 **`ApisTox`（2024 蜜蜂急性毒性库）时间外推（Temporal Split）与 SHAP 毒理归因** | 60–75 min |
| **参考答案** | `solutions/05_feature_solutions.ipynb`<br>`solutions/05_exercises_solutions.ipynb` | 分别汇总 `05a`–`05c` 正文内嵌随堂练习（9 道）与 `05d` 综合习题（10 道）的完整已运行输出、图表与物理解析 | 课后自查 |

---

## 数据集说明

- `data/solubility.csv`：AqSolDB 水溶解度基准数据集（9,482 条原始记录；经 `05a` 清洗后分离出 8,436 条单组分有机分子与 1,044 条多组分离子盐/水合物）；
- `data/melting_points.csv`：79 个代表性有机分子（并苯、杂环、酚类、羧酸、农药、甾体激素）的 PubChem PUG-View 实验熔点 `Tm_C` 与 AqSolDB `logS` 跨库规范化对齐表（确保无外网环境下 `05c` 完整可跑）；
- `data/apistox.csv`：农用化学品蜜蜂急性毒性数据集（Adamczyk et al., *Sci. Data* **11**, 1094, 2024；1,035 个除草剂/杀菌剂/杀虫剂分子，含首次报道年份 `year` 与二分类毒性标签 `label`）。

---

## 依赖说明

本讲全部代码与参考答案在离线环境下均可零报错完整跑通（无需任何 API Key）：

```bash
pip install rdkit xgboost shap scikit-learn pandas matplotlib requests
```
