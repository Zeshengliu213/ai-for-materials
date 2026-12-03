# Lecture 04b 视频配音逐字稿（ElevenLabs TTS 专用版）

- **对应课件**：`course/slides/04b_bayesian_optimization_and_sdl/index.html`（共 15 页）
- **配套代码**：`course/04 - Bayesian Optimization/04b_bayesian_optimization_and_sdl.ipynb`
- **主讲人信息**：Zesheng Liu · Laboratory of Organic Electronics, Linköping University
- **语言风格**：中文学术科普讲解，关键专业术语保留英文
- **ElevenLabs 使用建议**：
  1. **模型选择**：推荐 `Eleven Multilingual v2`（中英混读最自然，且原生支持 `<break time="..."/>` 停顿标签）。
  2. **分段合成**：建议按 Slide 逐页（或按 Part 1–4 分模块）复制正文合成音频，方便后续在剪辑软件中与课件翻页精确对齐。
  3. **停顿标签**：文中 `<break time="0.4s"/>`、`<break time="0.6s"/>`、`<break time="0.8s"/>`、`<break time="1.2s"/>` 为 ElevenLabs 标准 SSML 停顿标签；如果使用不支持 SSML 的模型，可直接替换为 `...` 或换行。
  4. **常见缩写与符号读法提示**：
     - `BO`：读作 "B-O" 或“贝叶斯优化”
     - `PI` / `EI` / `UCB`：逐字母拼读 "P-I"、"E-I"、"U-C-B"
     - `HPO`：读作 "H-P-O" 或“超参数调优”
     - `SDL`：读作 "S-D-L" 或“自动驾驶实验室”
     - `EDBO`：读作 "E-D-B-O"
     - `ITO` / `FTO` / `IZO`：逐字母拼读

---

## Slide 1 · Bayesian Optimization & Self-Driving Labs

**[画面提示]** 停留标题页，展示课程标题《Bayesian Optimization & Self-Driving Labs》与机构标识。

大家好，欢迎回到《材料科学中的人工智能》第四讲下半部分 04b：贝叶斯优化与自动驾驶实验室。<break time="0.8s"/>
在上一节 04a 里，我们打造了一颗能够同时给出预测均值 mu 和不确定度 sigma 的高斯过程大脑；<break time="0.5s"/>
今天，我们要给这颗大脑装上决策神经，用它指挥催化反应寻优、机器学习超参数调优、帕累托多目标超体积优化，并最终跑通二维自动驾驶机器人实验室闭环。<break time="1.2s"/>

---

## Slide 2 · 04b Roadmap: From GPR Uncertainty to Autonomous Discovery

**[画面提示]** 依次亮出四个 Part 卡片，最后聚焦底部核心科学问题。

我们先梳理一下 04b 节的四步学习路线图：<break time="0.6s"/>
第一部分，学习贝叶斯优化四步闭环与 PI、EI、UCB 采集函数，并通过五策略反例实验看清纯利用为什么会锁死在局部陷阱；<break time="0.5s"/>
第二部分，挑战 3,955 个 Buchwald–Hartwig 真实钯催化偶联反应五种子基准测试、梳理工程防坑清单，并拓展到 XGBoost 贝叶斯超参数调优；<break time="0.5s"/>
第三部分，用帕累托前沿与二维超体积指标量化 12 种透明导电薄膜的权衡边界；<break time="0.5s"/>
第四部分，用 Kriging Believer 跑通 1D 多孔并行与 2D 自动驾驶实验室闭环。让我们从第一部分出发！<break time="1.2s"/>

---

## Slide 3 · PART 01 · BO Loop & Acquisition Functions

**[画面提示]** 展示 Part 1 过渡页，高亮底部进度条第一格 `01 · BO Loop & Acq`。

进入第一部分：贝叶斯优化闭环与采集函数。<break time="0.6s"/>
传统网格搜索或随机盲试不会从刚做完的实验里吸取教训；而贝叶斯优化每测出一个新样品，都会实时刷新代理模型并用采集函数决策下一个最值得做的实验。<break time="1.2s"/>

---

## Slide 4 · Exploration vs. Exploitation & The 4-Step BO Loop

**[画面提示]** 指向左侧四步循环框图与底部“纯利用 vs 纯探索 vs 贝叶斯平衡”对比，随后扫过右侧闭环代码。

请看左侧的贝叶斯优化四步闭环：<break time="0.5s"/>
第一步，用拉丁超立方或 K-means Medoid 铺出五到十个初始冷启动样品；<break time="0.4s"/>
第二步，在已测数据上拟合 GPR，预测所有未测候选池的均值 mu 和不确定度 sigma；<break time="0.4s"/>
第三步，用采集函数给每个候选配方打分，挑出最高分 x_next；<break time="0.4s"/>
第四步，进实验室实测后把新数据塞回数据库，重新回到第二步闭环迭代。<break time="0.6s"/>
如果只看 mu 做纯利用会困死在局部小峰，只看 sigma 做纯探索则会浪费预算在边角，唯有采集函数能高效平衡两者。<break time="1.2s"/>

---

## Slide 5 · Acquisition Functions: PI, EI & UCB Math & Intuition

**[画面提示]** 上半部分对比 GPR 均值与置信带，下半部分对比真实计算的三条 Step 0 采集函数曲线；右侧高亮 `np.divide(..., where=std > 1e-9)`。

面对成千上万个候选点，采集函数到底怎么打分？我们来看三大核心公式：<break time="0.5s"/>
最直观的是 UCB，置信上界，直接算 mu 加上 kappa 倍的 sigma；<break time="0.5s"/>
第二种是 PI，提升概率，只计算超过当前冠军 f_star 的概率 Phi(Z)。看图里 Step 0 曲线，PI 的峰值停在局部峰 2.11 附近，相当保守；<break time="0.5s"/>
而材料科学最常用的黄金标准是珊瑚色实线的期望提升 EI：它把利用项和探索项相加，和 UCB 一起果断把第一步投向高不确定度盲区！代码里用 np.divide 配合 where 条件严格屏蔽了零方差，防止除以零报错。<break time="1.2s"/>

---

## Slide 6 · 1D Bimodal Escape & 5-Strategy Exploitation Trap

**[画面提示]** 上图追踪 GP-EI 第 1 至第 6 轮从 `0.00`/`10.00` 跳向全局峰 `8.14 (1.718)` 的轨迹；下图对比 Cell 12 五种策略 10 轮寻优收敛曲线。

来看 1D 双峰退火曲线上的真实闭环战况：真峰在右侧 8.2（性能 1.72），三个初始点却全挤在左侧 2.1 局部假峰附近。<break time="0.6s"/>
上方是 GP-EI 的 6 轮轨迹：第 1、3 轮先探左右边界 0.00 和 10.00 压低方差，紧接着第 4 轮一跃飞到 8.14，直接拿下 1.718 的全局高分！<break time="0.6s"/>
下方则是 Cell 12 的五策略 10 轮反例实验：纯利用 UCB(kappa=0.0) 和零裕度 PI(xi=0.0) 连续十轮死磕在 x 等于 2.11 附近，成绩卡死在 1.180；纯探索 std-only 虽然碰巧扫过主峰，却把大量轮次浪费在 10.0 和 0.0 边角；唯有平衡的 EI 和 UCB(kappa=2.0) 稳健跳出陷阱达到 1.719 和 1.720。<break time="1.2s"/>

---

## Slide 7 · PART 02 · Real Catalysis & Bayesian HPO

**[画面提示]** 展示 Part 2 过渡页，高亮进度条第二格 `02 · Catalysis & HPO`。

现在进入第二部分：把贝叶斯优化搬上真实的 3,955 个 Buchwald–Hartwig 钯催化偶联反应库做多种子测试，盘点工程防坑清单，并拓展到机器学习贝叶斯超参数调优。<break time="1.2s"/>

---

## Slide 8 · Buchwald–Hartwig (N = 3,955): 5-Seed BO & Guardrails

**[画面提示]** 上方展示 44 维 One-Hot 反应空间，左下对比 5 组随机种子收敛曲线（GP-EI 90.6% vs Random 82.9%），右下展示 EDBO 与四大工程护栏。

这是一个来自《科学》杂志的 3,955 个钯催化碳氮偶联反应库，产率超过 90% 的优秀配方仅占全库的百分之 1.8。<break time="0.6s"/>
我们在 5 个不同随机种子下做严谨基准测试，每次只抽 5 个初始点加 20 轮 BO——共 25 次实验、仅占全库百分之 0.63：GP-EI 平均拿到 90.6% 加减 6.9%，GP-UCB 为 88.9% 加减 8.9%，显著战胜随机搜索的 82.9% 加减 7.7%！<break time="0.6s"/>
记住四个工程护栏：第一，离散反应池务必用 sc[obs_idx] = -np.inf 屏蔽已测样本（即使 UCB 为负也能严防重复）；第二，冷启动用 LHS 或 Medoid；第三，加 WhiteKernel 抗噪；第四，控制维度在 20 维以下并做 StandardScaler 缩放。<break time="1.2s"/>

---

## Slide 9 · Bayesian HPO (18 / 270 = 6.7%): Beating GridSearchCV

**[画面提示]** 左上对比 Random Search 与 GP-EI 在 18 次试验内的验证集 RMSE 收敛曲线，右上展示探索的超参数分布，下方总结骨架复用三步法。

除了优化实验配方，第三节我们展示一个每位科研工作者都能立刻用上的神技：贝叶斯超参数调优（HPO）。<break time="0.6s"/>
面对 XGBRegressor 4 个超参数构成的 270 组网格，全量 GridSearchCV 要训练几百次；但只要把输入特征换成超参数向量（学习率做 log10 缩放），把优化目标换成最大化负的验证集 RMSE，就能零改造直接复用同一套 GP-EI 框架！<break time="0.6s"/>
在 AqSolDB 600 训练、300 验证集上，仅仅允许尝试 18 组配置、也就是全网格的百分之 6.7，GP-EI 就以 1.2618 的验证集 RMSE 战胜了随机搜索的 1.2765，并锁定了最优配置。<break time="1.2s"/>

---

## Slide 10 · PART 03 · Multi-Objective Pareto & Hypervolume

**[画面提示]** 展示 Part 3 过渡页，高亮进度条第三格 `03 · Pareto & HV`。

进入第三部分：多目标帕累托优化与二维超体积指标。当材料的多项物理性能互相矛盾时，我们需要一套严格的数学工具来评估整个前沿集合的优劣。<break time="1.2s"/>

---

## Slide 11 · Pareto Dominance & 2D Hypervolume: 12 TCO Films

**[画面提示]** 聚焦 12 种薄膜散点、5 个红色帕累托冠军与蓝色阶梯状超体积阴影区域（HV = 4927.0），右侧高亮 `hypervolume_2d` 代码与不变量输出。

看这 12 种透明导电氧化物薄膜的权衡：横轴电导率 sigma，纵轴光学带隙 Eg，两者都越大越好。<break time="0.6s"/>
代码用向量化支配判据从 12 个候选里筛出 5 个谁也替代不了谁的帕累托冠军：FTO、SnO2-F2、In2O3-C、IZO-E 和 ITO。<break time="0.6s"/>
为了定量比较两条前沿谁更好，我们用 hypervolume_2d 计算它们相对最差参考点 [1000, 3.10] 所围成的阶梯面积，得到超体积 HV 等于 4927.0。<break time="0.5s"/>
注意这个极简却极其严谨的不变量检验：往库里加一个被现有冠军支配的平庸点，HV 严格保持 4927.0 一动不动；唯有真正向外推进前沿的新冠军，才能把 HV 扩大到 5240.0！<break time="1.2s"/>

---

## Slide 12 · PART 04 · Parallel Batch BO & Self-Driving Labs

**[画面提示]** 展示 Part 4 过渡页，高亮进度条第四格 `04 · Parallel SDL`。

终于来到第四讲的压轴部分：并行批次优化与自动驾驶实验室（SDL）。当多通道机器人一次要合成整块多孔板时，算法该如何同步或异步协同推荐？<break time="1.2s"/>

---

## Slide 13 · Parallel SDL: Kriging Believer & Robotic Chemists

**[画面提示]** 上下对比朴素 Top-4 扎堆 `[0, 0.05, 0.1, 0.15]` 与 `Kriging Believer` 分散到 `[0, 2.11, 8.19, 10]`，最后聚焦底部 *Nature* 2020 移动化学机器人案例。

如果机器人一次能配 4 个孔位，千万不能偷懒直接取 EI 得分前 4 名——算出来是 0.00、0.05、0.10、0.15，最小间距只有 0.05，四个孔全挤在一起浪费试剂！<break time="0.6s"/>
工业界经典的 Kriging Believer 幻想占位法每挑出第 1 孔，先假设已经测完且数值等于预测均值 μ，临时塞回 GPR 压扁那一点的局部方差；于是 4 个孔位自动分散到 0.00、2.11、8.19 和 10.00，最小间距放大 36 倍达到 1.81！<break time="0.6s"/>
底部正是英国 Cooper 团队 2020 年 Nature 封面的移动机器人化学家：由 BO 连续工作 8 天完成 688 次实验，在 10 维空间里发现产氢活性暴增 6 倍的新型光催化剂。<break time="1.2s"/>

---

## Slide 14 · 2D Closed-Loop SDL (30×30 T×t): 4-Well × 3 Cycles & Async

**[画面提示]** 左上方展示 30×30 退火温度×沉积时间热力图与 3 轮四孔板轨迹，右上展示最优效率从 `0.2099` 攀升至 `0.6431` 的收敛曲线，底部对比同步与异步 SDL。

最后看一个真实的二维自动驾驶实验室闭环模拟：退火温度 T 乘沉积时间 t 组成 30×30 共 900 个工艺网格。<break time="0.6s"/>
从第 0 轮初始 4 孔板最高效率 0.2099 出发，机器人按每板 4 孔并行合成、整板测完再更新模型的节拍连续跑 3 轮：只测了 900 个点里的 16 个点，最高效率就一路跃升到 0.3219、0.5571 和 0.6431！<break time="0.6s"/>
更进一步看底部对比：刚才演示的是等整板出结果的同步批次策略；在实际表征耗时不一的自动化平台里，只要把“正在测试中的在途孔位”也用预测均值 μ 临时占位，就能无缝升级为异步多保真 SDL 调度器。<break time="1.2s"/>

---

## Slide 15 · Summary: Core Takeaways from Lecture 04b

**[画面提示]** 依次扫过四张总结卡片与底部通往 `04b-1..3`、`04c` 和第五讲的衔接栏。

让我们一起总结整个第四章的知识闭环：<break time="0.5s"/>
04a 用贝叶斯推断与高斯过程回归打造了感知不确定度与越界风险的智能大脑；<break time="0.4s"/>
04b 用 PI/EI/UCB 采集函数、5 种子催化寻优、18/270 贝叶斯超参数调优、帕累托超体积与 2D Kriging Believer，让大脑真正指挥实验与自动化机器人。<break time="0.8s"/>
课后请大家完成 Notebook 里的 04b-1、04b-2、04b-3 三道随堂练习，以及 04c 全部八道巩固习题。下一讲 Module 05，我们将把分子结构 SMILES 变成 2048 维 Morgan 指纹，并用 SHAP 打开机器学习黑箱！<break time="1.2s"/>
