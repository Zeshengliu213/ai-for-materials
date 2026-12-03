# AI for Materials Science（零基础材料研究生 · 一学期实战课程）

本课程面向**零编程基础的材料、化学、物理相关专业研究生**，融合了林雪平大学（LiU）*AI for Materials Science* 的宏观教学脉络与 EPFL CH-457 的互动实战设计，全程使用 **Python + Scikit-Learn + RDKit + Pymatgen + PyTorch**，纯 CPU 即可在本地或 Google Colab 流畅运行。

---

## 课程总目录（共 11 大模块 · 上/下半学期平滑进阶）

### 上半学期：科学计算、经典机器学习与分子/材料信息学

| 模块 | 主题 | 核心内容与实战 Notebook | 状态 |
| :--- | :--- | :--- | :--- |
| **01** | **课程导论、Python 与科学计算基础** | `01a` AI 与物理边界导论 · `01b` Python 基础速成 · `01c` NumPy/Pandas 数据清洗 · `01d` 科研可视化与 `SciPy` 曲线拟合/谱图寻峰 · `01e` 习题 | ✅ 已完成 |
| **02** | **监督学习：回归、分类与验证防坑** | `02a` 线性回归与正则化 · `02b` 二分类/Softmax 多分类 · `02c` kNN/SVM · `02d` 决策树/RF/XGBoost · `02e` 防泄漏流水线、交叉验证与适用域 | ✅ 已完成 |
| **03** | **无监督学习：高维降维、聚类与发现** | `03a` 维数灾难、手算 PCA/SVD 与流形降维（t-SNE/Isomap） · `03b` K-means/DBSCAN/层次聚类/GMM 与半监督标签传播 · `03c` *Science* 钯二聚体催化剂发现 · `03d` 习题 | ✅ 已完成 |
| **04** | **贝叶斯学习与自驱动实验设计** | `04a` 贝叶斯定理、朴素贝叶斯与高斯过程回归（GPR） · `04b` PI/EI/UCB 采集函数、Buchwald–Hartwig 寻优、多目标帕累托 BO 与自驱动实验室 · `04c` 习题 | ✅ 已完成 |
| **05** | **分子信息学、特征工程与可解释 AI** | `05a` 化学标识符、RDKit 分子图、MACCS/Morgan 指纹、Butina 与 Scaffold Split · `05b` 物理特征构造、互信息/RFECV 与 SHAP 归因 · `05c` 3D 构象、库仑矩阵/ACSF 与 PubChem 熔点破案 · `05d` 习题 | ✅ 已完成 |
| **06** | **无机晶体与实验材料信息学** | `06a` Pymatgen 晶体对称性、点缺陷与三维视图 · `06b` 模拟 XRD、热力学凸包、电化学 Pourbaix 相图与电子态密度（DOS） · `06c` SMACT 筛选、NOMAD TCO 与“成分+工艺历史”建模 · `06d` 习题 | ✅ 已完成 |

### 下半学期：材料深度学习、科学大模型、生成设计与等变图网络（全 PyTorch）

| 模块 | 主题 | 核心内容与实战 Notebook | 状态 |
| :--- | :--- | :--- | :--- |
| **07** | **神经网络、训练动力学与显微视觉分割** | `07a` XOR 空间折叠与多任务双头 MLP · `07b` 手推反向传播、梯度消失、He 初始化、BatchNorm 与 MC Dropout · `07c` CNN、ResNet 残差块、小样本迁移微调与 U-Net 显微语义分割 · `07d` 习题 | ✅ 已完成 |
| **08** | **序列注意力、Transformer 与科研大模型** | `08a` 正则/BPE 分词、Mat2Vec 词向量代数与序列 NLL 异常探针 · `08b` 手写多头自注意力、GPT KV-Cache 与反应预测 Transformer · `08c` 现代大模型四阶段、PERLA 零幻觉文献抽取、RAG 与科研智能体 · `08d` 习题 | ✅ 已完成 |
| **09** | **生成模型：从分子、微结构到三维晶体** | `09a` 降噪自编码器（DAE）谱学异常检测与 SELFIES 分子 VAE · `09b` 定向逆向设计与代理模型欺骗防御 · `09c` 电镜超分幻觉审计、条件扩散（DDPM）、流匹配与三维周期性晶体生成 · `09d` 习题 | ✅ 已完成 |
| **10** | **图神经网络、等变几何与机器学习势函数** | `10a` 手写消息传递、GCN/MPNN/GAT 横评与过平滑诊断 · `10b` Chemprop 全课程大比拼与 Halicin 发现复盘 · `10c` 晶体 CGCNN、三维键角盲区与 $E(3)$ 等变几何直观及保守力 MLIP · `10d` 习题 | ✅ 已完成 |
| **11** | **综合科研实战与论文发表工作流** | `11a` 湿实验贝叶斯寻优闭环 · `11b` MLIP 微调与分子动力学 · `11c` 分子逆向发现与适用域审计 · `11d` 审稿硬伤与可复现性清单 | ✅ 已完成 |

---

## Notebook 互动标记说明

| 标记 | 含义 | 学习动作 |
|---|---|---|
| 📘 | 讲解 | 仔细阅读物理/化学背景与原理 |
| 🤔 | 先猜一猜 | **运行代码之前**先思考会输出什么 |
| ▶️ | 运行看看 | 选中代码格，按 `Shift + Enter` |
| ✏️ | 改一改 | 修改标有 `# ✏️` 的参数后重新运行 |
| 🏋️ | 练习 | 独立编写代码（参考答案在各章 `solutions/` 文件夹） |
| 💡 | 小贴士 | 实用的工程技巧或伏笔提示 |

## 🎨 统一科研绘图风格（ai4m.mplstyle）

课程自带一套与[课程网站](website/)同源的 Matplotlib 风格，让每份 Notebook 跑出来的图
直接是可投稿的版式：配色为深海蓝 `#16324f` / 学院暗红 `#8c2d19` / 青绿 `#0f766e` /
金棕 `#b45309`，去掉上、右边框，只保留横向浅灰网格，标题左对齐加粗，图例无边框，
`savefig` 默认 300 dpi。

在任意 Notebook 的 import 之后加两行即可（本地与 Colab 通用）：

```python
import pathlib, sys
sys.path.insert(0, str(pathlib.Path.cwd().parent))   # course/ 根目录
import ai4m_style as ai4m

C = ai4m.use()        # 应用风格，返回课程配色
```

之后：

- 多条曲线自动按课程色序上色，不用手动指定；
- 需要点名某个颜色时写 `color=C.crimson`（可用 `navy / navy_light / crimson / gold /
  teal / steel / taupe / sage / slate / ink / muted`）；
- 三个课程色图可直接用名字取：`cmap="ai4m"`（顺序，适合密度/概率）、
  `cmap="ai4m_div"`（发散，适合残差与 SHAP）、`cmap="ai4m_heat"`（密度/计数），
  每个都有对应的 `_r` 反序版本；
- 坐标轴标签统一用英文（投稿、组会直接可用）；课堂演示要写中文时调用
  `ai4m.use(chinese=True)`，它会在系统里挑一个真实存在的中文字体，
  找不到就明确提示而不是画出一堆豆腐块。

只想要版式、不想 import 模块时，也可以直接 `plt.style.use("../ai4m.mplstyle")`。

### 批量注入到所有 Notebook

```bash
python apply_style.py            # 预演：列出会改哪些文件
python apply_style.py --write    # 真正写入（幂等，可重复运行）
```

脚本会把上面那两行放到每份 Notebook 的 import 之后。注意：**已保存的旧图仍是旧风格**，
需要 Restart & Run All 重跑一遍才会刷新。

## ☁️ 在线运行（Google Colab）

零基础同学无需在本地安装 Python，点击下方任意章节的 **Open in Colab** 徽章即可直接在浏览器运行：

| 章节 | Notebook | 在线运行 |
| :--- | :--- | :--- |
| `01 - Basics` | `01a_ai_for_materials_intro.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/01%20-%20Basics/01a_ai_for_materials_intro.ipynb) |
| `01 - Basics` | `01b_python_crash_course.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/01%20-%20Basics/01b_python_crash_course.ipynb) |
| `01 - Basics` | `01c_numpy_and_pandas.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/01%20-%20Basics/01c_numpy_and_pandas.ipynb) |
| `01 - Basics` | `01d_plotting_and_scipy.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/01%20-%20Basics/01d_plotting_and_scipy.ipynb) |
| `01 - Basics` | `01e_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/01%20-%20Basics/01e_exercises.ipynb) |
| `02 - Supervised Learning` | `02a_regression_and_regularization.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/02%20-%20Supervised%20Learning/02a_regression_and_regularization.ipynb) |
| `02 - Supervised Learning` | `02b_linear_classification.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/02%20-%20Supervised%20Learning/02b_linear_classification.ipynb) |
| `02 - Supervised Learning` | `02c_knn_and_svm.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/02%20-%20Supervised%20Learning/02c_knn_and_svm.ipynb) |
| `02 - Supervised Learning` | `02d_trees_and_ensembles.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/02%20-%20Supervised%20Learning/02d_trees_and_ensembles.ipynb) |
| `02 - Supervised Learning` | `02e_pipelines_validation_and_ad.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/02%20-%20Supervised%20Learning/02e_pipelines_validation_and_ad.ipynb) |
| `03 - Unsupervised Learning` | `03a_dimensionality_reduction.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/03%20-%20Unsupervised%20Learning/03a_dimensionality_reduction.ipynb) |
| `03 - Unsupervised Learning` | `03b_clustering_and_semisupervised.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/03%20-%20Unsupervised%20Learning/03b_clustering_and_semisupervised.ipynb) |
| `03 - Unsupervised Learning` | `03c_pd_dimer_discovery.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/03%20-%20Unsupervised%20Learning/03c_pd_dimer_discovery.ipynb) |
| `03 - Unsupervised Learning` | `03d_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/03%20-%20Unsupervised%20Learning/03d_exercises.ipynb) |
| `04 - Bayesian Optimization` | `04a_bayesian_inference_and_gpr.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/04%20-%20Bayesian%20Optimization/04a_bayesian_inference_and_gpr.ipynb) |
| `04 - Bayesian Optimization` | `04b_bayesian_optimization_and_sdl.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/04%20-%20Bayesian%20Optimization/04b_bayesian_optimization_and_sdl.ipynb) |
| `04 - Bayesian Optimization` | `04c_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/04%20-%20Bayesian%20Optimization/04c_exercises.ipynb) |
| `05 - Feature Engineering and Molecular Informatics` | `05a_molecular_representations_and_rdkit.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/05%20-%20Feature%20Engineering%20and%20Molecular%20Informatics/05a_molecular_representations_and_rdkit.ipynb) |
| `05 - Feature Engineering and Molecular Informatics` | `05b_feature_engineering_and_shap.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/05%20-%20Feature%20Engineering%20and%20Molecular%20Informatics/05b_feature_engineering_and_shap.ipynb) |
| `05 - Feature Engineering and Molecular Informatics` | `05c_3d_conformers_geometry_and_databases.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/05%20-%20Feature%20Engineering%20and%20Molecular%20Informatics/05c_3d_conformers_geometry_and_databases.ipynb) |
| `05 - Feature Engineering and Molecular Informatics` | `05d_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/05%20-%20Feature%20Engineering%20and%20Molecular%20Informatics/05d_exercises.ipynb) |
| `06 - Materials Informatics` | `06a_crystal_structures_defects_and_databases.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/06%20-%20Materials%20Informatics/06a_crystal_structures_defects_and_databases.ipynb) |
| `06 - Materials Informatics` | `06b_xrd_thermodynamics_and_electronic.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/06%20-%20Materials%20Informatics/06b_xrd_thermodynamics_and_electronic.ipynb) |
| `06 - Materials Informatics` | `06c_materials_screening_and_process_ml.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/06%20-%20Materials%20Informatics/06c_materials_screening_and_process_ml.ipynb) |
| `06 - Materials Informatics` | `06d_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/06%20-%20Materials%20Informatics/06d_exercises.ipynb) |
| `07 - Neural Networks and CNNs` | `07a_mlp_foundations_and_multitask.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/07%20-%20Neural%20Networks%20and%20CNNs/07a_mlp_foundations_and_multitask.ipynb) |
| `07 - Neural Networks and CNNs` | `07b_deep_training_dynamics_and_uncertainty.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/07%20-%20Neural%20Networks%20and%20CNNs/07b_deep_training_dynamics_and_uncertainty.ipynb) |
| `07 - Neural Networks and CNNs` | `07c_cnn_resnet_and_microstructure_segmentation.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/07%20-%20Neural%20Networks%20and%20CNNs/07c_cnn_resnet_and_microstructure_segmentation.ipynb) |
| `07 - Neural Networks and CNNs` | `07d_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/07%20-%20Neural%20Networks%20and%20CNNs/07d_exercises.ipynb) |
| `08 - Sequence Models and Transformers` | `08a_tokenization_embeddings_and_seq_probe.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/08%20-%20Sequence%20Models%20and%20Transformers/08a_tokenization_embeddings_and_seq_probe.ipynb) |
| `08 - Sequence Models and Transformers` | `08b_attention_and_transformers.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/08%20-%20Sequence%20Models%20and%20Transformers/08b_attention_and_transformers.ipynb) |
| `08 - Sequence Models and Transformers` | `08c_scientific_llms_rag_and_agents.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/08%20-%20Sequence%20Models%20and%20Transformers/08c_scientific_llms_rag_and_agents.ipynb) |
| `08 - Sequence Models and Transformers` | `08d_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/08%20-%20Sequence%20Models%20and%20Transformers/08d_exercises.ipynb) |
| `09 - Generative Models` | `09a_autoencoders_and_molecular_vae.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/09%20-%20Generative%20Models/09a_autoencoders_and_molecular_vae.ipynb) |
| `09 - Generative Models` | `09b_inverse_design_and_reward_hacking.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/09%20-%20Generative%20Models/09b_inverse_design_and_reward_hacking.ipynb) |
| `09 - Generative Models` | `09c_diffusion_flow_and_crystal_generation.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/09%20-%20Generative%20Models/09c_diffusion_flow_and_crystal_generation.ipynb) |
| `09 - Generative Models` | `09d_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/09%20-%20Generative%20Models/09d_exercises.ipynb) |
| `10 - Graph Neural Networks and MLIPs` | `10a_graph_neural_networks.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/10%20-%20Graph%20Neural%20Networks%20and%20MLIPs/10a_graph_neural_networks.ipynb) |
| `10 - Graph Neural Networks and MLIPs` | `10b_chemprop.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/10%20-%20Graph%20Neural%20Networks%20and%20MLIPs/10b_chemprop.ipynb) |
| `10 - Graph Neural Networks and MLIPs` | `10c_crystal_gnn_and_mlips.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/10%20-%20Graph%20Neural%20Networks%20and%20MLIPs/10c_crystal_gnn_and_mlips.ipynb) |
| `10 - Graph Neural Networks and MLIPs` | `10d_exercises.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/10%20-%20Graph%20Neural%20Networks%20and%20MLIPs/10d_exercises.ipynb) |
| `11 - Capstone & Publication Workflow` | `11a_wet_lab_bo_loop.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11a_wet_lab_bo_loop.ipynb) |
| `11 - Capstone & Publication Workflow` | `11b_mlip_finetune_and_md.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11b_mlip_finetune_and_md.ipynb) |
| `11 - Capstone & Publication Workflow` | `11c_inverse_molecule_discovery.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11c_inverse_molecule_discovery.ipynb) |
| `11 - Capstone & Publication Workflow` | `11d_reviewer_pitfalls_and_checklist.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11d_reviewer_pitfalls_and_checklist.ipynb) |

> **教师发布提示**：上传到 GitHub 前，在 `course/` 目录执行 `python configure_colab.py <你的GitHub用户名> <仓库名>` 即可一键更新所有链接。
