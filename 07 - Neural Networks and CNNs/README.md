# 第七讲：多层感知机、深层训练动力学与显微视觉语义分割（Neural Networks, CNNs & Microstructure Segmentation）

本讲是课程下半场（深度学习与前沿生成/图模型）的基石模块，完整对标林雪平大学（LiU 2026）第 12–14 讲内容，全部使用纯 PyTorch 从底层原理贯通至定量材料表征。我们从感知机的几何边界与 XOR 空间折叠出发，拆解反向传播矩阵导数、深层梯度消失、权重初始化与不确定性校准，最终进入深度学习真正展现压倒性优势的材料计算机视觉——利用残差连接（ResNet）与轻量级 U-Net 完成小样本金相相貌鉴定及像素级析出相体视学语义分割。

## 课件与习题结构

| Notebook | 对标模块与核心内容 |
| :--- | :--- |
| `07a_mlp_foundations_and_multitask.ipynb` | **MLP 基础、空间折叠与多任务表征（LiU L12）**：生物神经元与感知机局限；**XOR 线性不可分与 2 单元 ReLU 隐藏层二维空间折叠可视化**；万能逼近定理（一维 ReLU 折线铰链基合成 Morse 势能面）；PyTorch 张量、动态计算图、`zero_grad()` 累加陷阱与手写梯度下降拟合 Yalkowsky $\log S$–$\log P$；`nn.Module` 宽度 vs. 深度参数核算与 AqSolDB `80/10/10` 基准对比（测试 RMSE $\approx 1.18$）；**共享表征多任务网络（Multi-Task TCO MLP 同时预测带隙 $E_g$ 与形成能 $\Delta E_f$）** |
| `07b_deep_training_dynamics_and_uncertainty.ipynb` | **深层网络训练动力学与不确定性校准（LiU L13）**：**15 行纯 NumPy 手推双层 MLP 前反向传播并与 PyTorch `autograd` 精确对拍（误差 $<10^{-7}$）**；`Sigmoid` / `Tanh` / `ReLU`（含神经元死亡）/ `GELU` / `SiLU` 在 8 层深网中的逐层梯度范数定量对比；朴素初始化 vs. **Xavier (Glorot)** vs. **Kaiming (He)** 逐层激活尺度演化与 `nn.BatchNorm1d`（谨记 `train()` vs. `eval()`）；病态峡谷曲面上 `SGD`、`Momentum` 与 `Adam` 的轨迹对决及 `clip_grad_norm_`；大容量网络过拟合诊断、早停/权重衰减/Dropout、**过参数化双下降（Double Descent）直觉**与 **MC Dropout 认知不确定性校准及分布外（OOD）分子预警** |
| `07c_cnn_resnet_and_microstructure_segmentation.ipynb` | **卷积网络、残差连接与显微语义分割（LiU L14）**：全连接展平的参数灾难与平移失配；二维离散卷积、高斯/Sobel/拉普拉斯相界核、`Conv2d`/`MaxPool2d`/`AdaptiveAvgPool2d`；四类合成金相组织分类（1.4 万参数 CNN 完胜 15 万参数 MLP）、物理合规的 $D_4$ 旋转/镜像增强与特征图解剖；**残差跳跃连接（`ResBlock`: $\mathbf{y}=\mathcal{F}(\mathbf{x})+\mathbf{x}$）与极小样本（9–15 张图）两阶段迁移微调**；**轻量级 Mini U-Net 显微图像像素级语义分割**（攻克强背景照明渐变下经典 Otsu 阈值崩溃难题，自动提取体视学第二相面积分数 $A_A$ 与等效析出相半径分布 $R_{\text{eq}}$） |
| `07d_exercises.ipynb` | **第七讲基础巩固习题（8 道自包含编程练习）**：涵盖 XOR 空间折叠、Autograd 固溶体自由能求导与梯度清零、手写反向传播对拍、Kaiming He 初始化、含 BatchNorm 的安全单样本 MC Dropout、编码器–转置卷积尺寸匹配、残差块恒等梯度高速公路及分割 **IoU / Dice** 计算 |
| `solutions/07_nn_solutions.ipynb` | `07a`、`07b`、`07c` 全部 9 道课堂内嵌练习（`07a-1`～`07c-3`，含 U-Net 跳跃连接消融实验与拒绝预测曲线）的完整参考实现与讨论 |
| `solutions/07_exercises_solutions.ipynb` | `07d_exercises.ipynb` 全部 8 道基础巩固习题的完整参考答案 |

## 建议学习顺序

建议按 `07a` $\to$ `07b` $\to$ `07c` $\to$ `07d_exercises` 的顺序阅读与动手运行。全部实验均针对普通笔记本 CPU 环境做过精细计算量优化，单本主讲 Notebook 全程运行时间约 20～50 秒。
