# 09 · 生成模型与材料逆向设计（Generative Models: Molecules, Micrographs & 3D Crystals）

本模块（对标林雪平大学 LiU 2026 第 16 讲 *Generative Models* 与现代生成式材料设计前沿）从无监督自编码器出发，系统贯通**一维分子序列**、**二维电镜显微图像**与**三维周期性无机晶体**的生成建模与安全逆向设计。

## 课程文件结构

| 文件 | 内容定位 | 核心知识点 |
| :--- | :--- | :--- |
| `09a_autoencoders_and_molecular_vae.ipynb` | 自编码器去噪异常检测、SELFIES 与分子连续潜空间（VAE） | 判别式 vs. 生成式建模、一维卷积去噪自编码器（DAE）用于快扫 XRD 降噪与**零标签杂相/缺陷异常检测（ROC-AUC > 0.99）**、普通 AE“瑞士奶酪”潜空间缺陷、SELFIES 100% 价态合法语法、重参数化与 $\beta$-VAE、高维高斯球壳直线插值范数塌陷与球面插值（Slerp）、先验空洞（Prior Hole）与种子邻域采样 |
| `09b_inverse_design_and_reward_hacking.ipynb` | 目标导向逆向设计：序列精英微调、潜空间搜索与代理模型欺骗防御 | 随机森林 PCE 代理模型、自回归 `SmilesRNN` 温度采样与 Top-10% 精英微调（自主富集苯并噻二唑吸电子受体单元）vs. `MolecularVAE` 潜空间超球壳梯度引导、**代理模型欺骗（水分子假阳性与二值指纹比特饱和）**、**Tanimoto 适用域 + 集成悲观置信下界（$\text{LCB} = \mu - \kappa\sigma$）**安全优化、`SA Score` 与 6 步核查清单 |
| `09c_diffusion_flow_and_crystal_generation.ipynb` | 电镜超分辨率、对抗幻觉审计、去噪扩散（DDPM）与三维晶体流匹配 | 低剂量电镜退化与残差超分网络（`SR-ResCNN`）、**GAN 极小极大博弈与模式坍缩（Mode Collapse）实测**、**真实低碳钢韧窝断口 SEM 超分“锐利幻觉”审计**、DDPM 前向闭合加噪与条件微结构生成（`ConditionalMicroUNet`）、**条件流匹配（Flow Matching 12 步直线 ODE）**与**三维周期性晶体环面 $\mathbb{T}^3$ 最小镜像流匹配生成器（`DiffCSP` / `MatterGen` 范式）** |
| `09d_exercises.ipynb` | 第 09 讲基础习题集（8 道自包含编程题） | DAE 异常检测 ROC-AUC、SELFIES 单点突变、重参数化与 KL 散度、Lerp vs. Slerp 范数、指纹饱和与 LCB 安全筛选、DDPM 信噪比与 PSNR、三维环面最小镜像位移、流匹配周期性 Euler 积分 |
| `solutions/09_generative_solutions.ipynb` | 课堂练习完整参考解答（`09a` + `09b` + `09c`） | 主讲 Notebook 中全部课堂练习（`09a-1`~`09a-3`、`09b-1`~`09b-3`、`09c-1`~`09c-4`）的可运行参考代码与结果讨论 |
| `solutions/09_exercises_solutions.ipynb` | 基础习题集完整参考解答（`09d`） | `09d_exercises.ipynb` 中 8 道基础编程题的完整参考实现与断言自检 |

## 建议学习顺序

1. 依次阅读并运行 `09a` $\to$ `09b` $\to$ `09c`，动手完成各节后的 `🏋️` 课堂练习，再对照 `solutions/09_generative_solutions.ipynb` 核对；
2. 独立完成 `09d_exercises.ipynb` 中的 8 道基础编程题，巩固无监督异常检测、连续潜空间几何、安全代理筛选以及扩散与周期性流匹配的核心数学实现。
