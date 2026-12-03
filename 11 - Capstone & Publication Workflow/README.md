# 11 · 综合科研实战与论文发表工作流（Capstone & Publication Workflow）

本模块是《AI for Materials Science》从“课堂作业”迈向“可投稿科研闭环与工业级工具链”的综合收官实战：贯通**小样本湿实验贝叶斯寻优闭环**、**通用原子间势大模型微调与分子动力学验证**、**有机光电/电解液分子安全逆向发现**，以及**顶刊审稿人视角下的十大常见拒稿硬伤与投稿前自查清单**。

## 学习目标

1. 掌握真实科研场景下“脏实验表格清洗 → 化学分组防泄漏验证（`GroupKFold`）→ SHAP 物理机制归因 → 多目标帕累托贝叶斯优化（BO）”的湿实验闭环工作流；
2. 掌握基于通用原子间势大模型（`MACE-MP-0` / `CHGNet`）与 `ASE` 的 DFT 小样本微调、结构弛豫及 NVE/NVT 分子动力学稳定性诊断；
3. 掌握有机分子数据去重、活性悬崖（Activity Cliffs）检测、随机森林 vs. `Chemprop D-MPNN` 基准对决、适用域（AD）拦截与 `SELFIES + SA Score` 逆向筛选；
4. 系统排查材料 AI 论文投稿前最致命的 10 类方法学与物理一致性硬伤，形成可复现的审稿级自查清单。

## 课程文件结构

| 文件 | 内容定位 | 核心知识点 | 在线运行 |
| :--- | :--- | :--- | :--- |
| `11a_wet_lab_bo_loop.ipynb` | 湿实验小样本寻优闭环（全流程端到端实战） | 30 条含缺失/离群/重复/混杂单位的原始配方清洗、**化学分组 `GroupKFold` vs. 随机划分数据泄漏实测**、**`SHAP`（`TreeExplainer`）物理机制归因**、**GPR 后验不确定性与多目标帕累托 BO（精确解析 2D EHVI + Kriging Believer）输出下一轮实验配方单** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11a_wet_lab_bo_loop.ipynb) |
| `11b_mlip_finetune_and_md.ipynb` | 通用原子势大模型微调与 MD 实战 | 对接 `MACE-MP-0` / `CHGNet` 与 `ASE` 工作流、DFT 小样本微调与能量/力 Parity 诊断、结构弛豫、**径向分布函数 $g(r)$ 与 NVE/NVT 能量漂移稳定性验证** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11b_mlip_finetune_and_md.ipynb) |
| `11c_inverse_molecule_discovery.ipynb` | 有机光电/电解液分子逆向发现闭环 | Canonical SMILES / InChIKey 去重与**活性悬崖（MMP/Tanimoto + $\Delta y$）检测**、**RF vs. `Chemprop` D-MPNN 同划分打榜**、适用域拦截、**`SELFIES` 变异生成与 `SA Score` / `QED` 可合成性筛选** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11c_inverse_molecule_discovery.ipynb) |
| `11d_reviewer_pitfalls_and_checklist.ipynb` | 审稿人视角：材料 AI 论文十大常见拒稿硬伤与投稿前自查清单 | **十大致命拒稿硬伤**（预处理泄漏、随机划分同分异构/晶型、OOD 盲目外推、目标泄漏、逆向 Reward Hacking、不公平基线对比、缺不确定度/误差棒、物理不合理生成结构、MD 能量漂移、不可复现实验）可运行正反对比 + **投稿前可复现自查表** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Zeshengliu213/ai-for-materials/blob/main/11%20-%20Capstone%20%26%20Publication%20Workflow/11d_reviewer_pitfalls_and_checklist.ipynb) |

## 前置知识与环境依赖

- **前置课程**：建议已完成 `02`（防泄漏流水线）、`04`（GPR 与贝叶斯优化）、`05`（RDKit/SHAP/适用域）、`09`（SELFIES 与安全逆向设计）及 `10`（GNN/Chemprop/MLIP）。
- **核心依赖**：纯 CPU 环境即可完整运行本模块全部 Notebook 与轻量回退路径：
  ```bash
  pip install numpy pandas scipy scikit-learn matplotlib seaborn shap rdkit selfies chemprop ase pymatgen e3nn torch
  ```

## 目录结构

```text
11 - Capstone & Publication Workflow/
├── README.md
├── 11a_wet_lab_bo_loop.ipynb
├── 11b_mlip_finetune_and_md.ipynb
├── 11c_inverse_molecule_discovery.ipynb
├── 11d_reviewer_pitfalls_and_checklist.ipynb
├── data/                                # 原始湿实验记录、基准分子与微调轨迹数据
└── img/                                 # oe_11*.svg 教学原理矢量图
```

## 建议学习顺序

1. 按研究方向或完整流程依次运行 **`11a`（湿实验 BO） $\to$ `11b`（MLIP 与 MD） $\to$ `11c`（分子逆向发现）**，重点体会各环节“真实脏数据 $\to$ 严格验证 $\to$ 物理诊断 $\to$ 下一步行动建议”的科研闭环；
2. 论文写作与投稿前通读并运行 **`11d_reviewer_pitfalls_and_checklist.ipynb`**，逐条核对十大审稿硬伤与自查清单。
