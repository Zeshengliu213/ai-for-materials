# 09 · 生成模型与材料逆向设计（Generative Models: From Molecular Design to Microscopy Diffusion）

本模块从连续潜空间建模出发，系统讲解分子变分自编码器（SELFIES VAE）、面向目标性质的分子逆向设计、代理模型欺骗（Reward Hacking）与适用域防御，以及面向材料显微图像（SEM/TEM）的残差超分辨率网络与条件去噪扩散概率模型（DDPM）。

## 课程文件结构

| 文件 | 内容定位 | 核心知识点 |
| :--- | :--- | :--- |
| `09a_vae_selfies.ipynb` | 分子的连续潜空间：SELFIES 与变分自编码器 | SELFIES 形式语法与 100% 价态合法性实验、重参数化技巧与 $\beta$-VAE 损失、重构误差剖析、高维球壳直线插值范数塌陷与球面插值（Slerp）、先验空洞（Prior Hole）与局部邻域采样 |
| `09b_goal_directed_generation.ipynb` | 目标导向逆向设计：微调、代理模型欺骗与可合成性 | 随机森林 PCE 代理模型构建、Top-10% 精英子集迁移微调、吸电子受体单元（噻二唑）的自主富集、代理模型欺骗探针实验（水分子假阳性与二值指纹比特饱和）、适用域约束爬山搜索与 SA Score 评估 |
| `09c_microscopy_diffusion_sr.ipynb` | 电镜图像超分辨率与去噪扩散概率模型（DDPM） | 低剂量快扫电镜物理退化模型、峰值信噪比（PSNR）、残差超分辨率卷积网络（`MicrostructureSRNet`）、DDPM 前向闭合加噪公式与无先验空洞证明、条件去噪 U-Net（`ConditionalMicroUNet`）按目标相体积分数 $\phi$ 定向生成双相微结构、**真实低碳钢韧窝断口 SEM 超分幻觉审计**、潜扩散与流匹配（Flow Matching / MatterGen）前沿 |
| `09d_exercises.ipynb` | 第 09 讲基础习题集（8 道自包含练习） | SELFIES 单点突变、重参数化与对角高斯 KL、Lerp vs. Slerp 范数、先验空洞高维球壳半径、二值指纹比特饱和、适用域 + LCB 筛选、PSNR 计算、DDPM 前向加噪与信噪比 |
| `solutions/09_generative_solutions.ipynb` | 课堂练习参考解答（`09a` + `09b` + `09c`） | 主讲 Notebook 中全部课堂练习（`09a-1`~`09a-3`、`09b-1`~`09b-3`、`09c-1`~`09c-3`）的完整参考代码与结果讨论 |
| `solutions/09_exercises_solutions.ipynb` | 基础习题集参考解答（`09d`） | `09d_exercises.ipynb` 中 8 道基础编程练习的参考解答 |

## 建议学习顺序

1. 依次阅读并运行 `09a` $\to$ `09b` $\to$ `09c`，动手完成内嵌于各小节后的课堂练习，再对照 `solutions/09_generative_solutions.ipynb` 检查；
2. 完成 `09d_exercises.ipynb` 中的 8 道基础编程题，巩固连续潜空间几何、代理模型安全边界与扩散模型的核心数学实现。
