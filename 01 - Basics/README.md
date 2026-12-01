# 01 — 材料 AI 导论与科学计算基础（Basics & Scientific Python）

本模块面向材料科学与化学背景的学习者（无需先修编程经验），从**“AI vs. 物理定律的应用边界”与材料数据专属陷阱**出发，循序渐进掌握 Python 核心语法、NumPy/Pandas 数据表清洗、Matplotlib/Seaborn 统计绘图以及 **SciPy 实验曲线拟合与谱图信号解析**。

> **📌 课程编排说明**：为了先打牢通用科学计算、监督/无监督学习与贝叶斯优化的主干方法论，涉及分子结构解析、分子指纹与子结构检索的**化学信息学（Cheminformatics）内容专门汇聚在第五模块（Module 05：特征工程、分子信息学与可解释性）**深度展开。本模块统一使用 `data/solubility.csv` 中预计算好的 **17 个物理化学分子描述符**即可完成全部练习。

---

## 模块结构（`01a`–`01e`）

| 序号 | Notebook | 核心内容与科学实例 | 建议课时 |
| :--- | :--- | :--- | :--- |
| **01a** | `01a_ai_for_materials_intro.ipynb` | 四大科研范式与化学空间爆炸；**AI vs. Physics 三象限判据**；AI $\supset$ ML $\supset$ DL；材料科学**六大 ML 问题类型**；**五大材料数据专属陷阱**（小样本、噪声、选择偏差、共线性/泄漏、外推失效）与六步标准闭环 | 40–50 min |
| **01b** | `01b_python_crash_course.ipynb` | Jupyter 操作，变量/字符串/容器（`list`/`tuple`/`dict`），条件与循环，列表推导式与函数封装，`numpy` 初探与 Traceback 排错指南 | 50–65 min |
| **01c** | `01c_numpy_and_pandas.ipynb` | NumPy 向量化批量换算与二维特征矩阵切片；Pandas 读入 **AqSolDB**、三步快速体检（`head`/`shape`/`describe`）、选列/`iloc` 选行与布尔条件筛选、排序、`groupby` 分组统计与缺失值清理导出 | 45–55 min |
| **01d** | `01d_plotting_and_scipy.ipynb` | Matplotlib & Seaborn 论文级可视化（`subplots`、`histplot`、`boxplot`、`regplot`、相关性 `heatmap`）；**SciPy 实验数据科学计算**：`curve_fit` 阿伦尼乌斯活化能拟合与协方差误差提取、`savgol_filter` + `find_peaks` 带噪 XRD/拉曼谱图自动寻峰与半高宽提取、`trapezoid` 谱带积分 | 60–75 min |
| **01e** | `01e_exercises.ipynb` | **9 道实战通关习题**：覆盖漏斗筛选加速比、Python 容器与函数、NumPy 矩阵切片、AqSolDB 多条件筛选与聚合、Arrhenius 活化能拟合与 XRD 衍射峰晶面间距标定 | 40–55 min |

### 参考答案（`solutions/`）
- `solutions/01_basics_solutions.ipynb`：`01a`–`01d` 全部随堂练习（`🏋️ 练习`）的完整可执行解答；
- `solutions/01_exercises_solutions.ipynb`：`01e_exercises.ipynb` 全部 9 道综合习题的完整可执行解答。
