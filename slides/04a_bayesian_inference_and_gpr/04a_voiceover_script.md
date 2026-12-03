# Lecture 04a 视频配音逐字稿（ElevenLabs TTS 专用版）

- **对应课件**：`course/slides/04a_bayesian_inference_and_gpr/index.html`（共 14 页）
- **配套代码**：`course/04 - Bayesian Optimization/04a_bayesian_inference_and_gpr.ipynb`
- **主讲人信息**：Zesheng Liu · Laboratory of Organic Electronics, Linköping University
- **语言风格**：中文学术科普讲解，关键专业术语保留英文
- **ElevenLabs 使用建议**：
  1. **模型选择**：推荐 `Eleven Multilingual v2`（中英混读最自然，且原生支持 `<break time="..."/>` 停顿标签）。
  2. **分段合成**：建议按 Slide 逐页（或按 Part 1–4 分模块）复制正文合成音频，方便后续在剪辑软件中与课件翻页精确对齐。
  3. **停顿标签**：文中 `<break time="0.4s"/>`、`<break time="0.6s"/>`、`<break time="0.8s"/>`、`<break time="1.2s"/>` 为 ElevenLabs 标准 SSML 停顿标签；如果使用不支持 SSML 的模型，可直接替换为 `...` 或换行。
  4. **常见缩写与符号读法提示**：
     - `GPR`：按英文逐字母读作 "G-P-R" 或中文“高斯过程回归”
     - `GaussianNB`：读作 "Gaussian N-B" 或“高斯朴素贝叶斯”
     - `Matérn`：读作 "Ma-tern" 核
     - `WhiteKernel`：读作 "White Kernel"
     - `LML`：读作 "L-M-L" 或“对数边缘似然”
     - `log S`：读作 "log S"

---

## Slide 1 · Bayesian Inference & Gaussian Processes

**[画面提示]** 停留标题页，展示课程名称《Bayesian Inference & Gaussian Processes》、副标题与配套 Notebook 编号。

大家好，欢迎来到《材料科学中的人工智能》第四讲第一节 04a：贝叶斯推断与高斯过程回归。<break time="0.8s"/>
在前面三讲里，我们训练的随机森林、XGBoost 和支持向量机预测都很准，但它们有一个共同的痛点：只输出一个孤零零的点预测值，从来不告诉你“我对这个预测到底有几成把握”。<break time="0.6s"/>
而在真实的材料实验室里，每合成一个新样品都要花费几天时间和昂贵的试剂。<break time="0.5s"/>
今天，我们就从最底层的贝叶斯定理出发，一步步构建起自带不确定度误差棒的小样本神器——高斯过程回归，也就是 GPR。<break time="1.2s"/>

---

## Slide 2 · Lecture 04a Roadmap: From Prior Beliefs to Calibrated Uncertainty

**[画面提示]** 依次亮出四张 Part 卡片，最后聚焦底部 GOAL 总结条。

我们先来看一下 04a 节的整体学习路线图，一共分为四个部分：<break time="0.6s"/>
第一部分，我们先搞清楚为什么小样本材料发现急需不确定度，用贝叶斯序贯复测打破稀有好材料的假阳性陷阱，并诊断 GaussianNB 因特征共线性导致的极端过度自信；<break time="0.5s"/>
第二部分，正式引入高斯过程先验，用 Cholesky 分解算出稳健后验，并在带相变折角的曲线上对比 RBF、Matérn 和 WhiteKernel；<break time="0.5s"/>
第三部分，打开 GPR 引擎盖，对比带噪数据不加 WhiteKernel 的崩溃现场，以及长度尺度 ell 过小过大的经典陷阱；<break time="0.5s"/>
第四部分，我们在 8,438 个 AqSolDB 分子上实战 17 维 Matérn-GPR，亲眼见证它不用额外写雷达就能对有机半导体自动触发适用域报警。准备好了吗？让我们开始第一部分。<break time="1.2s"/>

---

## Slide 3 · PART 01 · Small Data, Bayes' Theorem & GaussianNB

**[画面提示]** 展示 Part 1 章节页，高亮底部四阶段进度条的第一格 `01 · Bayes & Naive Bayes`。

进入第一部分：小样本困境、贝叶斯定理与高斯朴素贝叶斯。<break time="0.6s"/>
我们要解决三个核心问题：为什么不确定度估计对材料科学家来说和预测均值一样值钱？当高通量初筛命中率只有百分之二时，一次阳性结果到底能不能直接相信？以及为什么朴素贝叶斯在相关分子描述符上会产生“盲目自信”？<break time="1.2s"/>

---

## Slide 4 · Why Materials Experiments Demand Uncertainty σ(x)

**[画面提示]** 对比上方纯点预测的无误差棒外推盲区、下方 Xue 等人 22 样本发现低热滞后合金流程图，以及右侧 C8-BTBT 的 95% 置信区间输出。

请看左上方这张图。传统随机森林或 XGBoost 等点预测模型在训练集内部表现很好，但一旦把配方推向右边粉色的未知外推区，它依然会顺着趋势吐出一个单一标量，却没有任何风险提示。<break time="0.6s"/>
相反，在材料科学中，真正顶刊级别的做法是让代理模型同时输出预测均值 mu 和不确定度 sigma。<break time="0.6s"/>
最经典的例子来自 2016 年《自然·通讯》关于镍钛基形状记忆合金的研究：Xue 等人手里一开始只有 22 个初始样品，靠带不确定度估计的代理模型再补测 36 个新合金，就找到了热滞后低至 1.84 开尔文的创纪录材料。<break time="0.5s"/>
右侧代码以越界有机半导体 C8-BTBT 为例：GPR 一行 predict 就直接输出 log S 等于负 7.68 加减 1.83，对应 95% 置信区间负 11.27 到负 4.09，当场触发越界报警。<break time="1.2s"/>

---

## Slide 5 · Bayes' Theorem & Sequential Belief Updating

**[画面提示]** 指向贝叶斯公式三要素，再沿箭头追踪 2.0% → 18.7% → 72.1% → 96.7% 的序贯收敛链条。

那么，概率信念到底是怎么随着新实验一步步更新的呢？答案就是贝叶斯定理，精髓只有一句话：“把昨天的后验，当成今天的先验”。<break time="0.6s"/>
来看一个材料筛选中最容易踩中的“基础概率陷阱”。假设某高通量筛选体系里，真正的高性能材料先验占比只有百分之二。<break time="0.5s"/>
哪怕你的筛选仪器灵敏度高达百分之九十，误报率低至百分之八，第一次测出阳性时，用贝叶斯公式一算，真实好材料的后验概率其实只有百分之 18.7！也就是说，超过八成依然是假警报。<break time="0.6s"/>
但神奇的事情发生在复测环节：把百分之 18.7 当成第二次的先验，独立复测一次阳性后，后验把握立刻跃升到百分之 72.1；第三次独立阳性后，直接达到百分之 96.7，板上钉钉！这就是科学证据驱动信念收敛的数学力量。<break time="1.2s"/>

---

## Slide 6 · Gaussian Naïve Bayes: Fast Screening vs. Overconfidence

**[画面提示]** 展示上方 8,438×17 数据清洗流水线，左下 GaussianNB 密度与 AUC=0.881，以及右下角概率直方图在 0.0 和 1.0 两端的珊瑚色尖峰（87.1% 极端值）。

把贝叶斯定理推广到多维特征分类，我们就得到了高斯朴素贝叶斯，也就是 GaussianNB。<break time="0.6s"/>
我们对 AqSolDB 剔除含点号的离子盐后留下 8,438 个干净单组分分子。GaussianNB 零迭代毫秒级完成训练，在测试集上拿到 0.881 的 ROC-AUC 和 0.809 准确率，作为粗筛排序基线非常快。<break time="0.6s"/>
但请把目光移到右下角的共线性诊断直方图：尽管两类分子明明有重叠，GaussianNB 预测出的概率竟然有百分之 87.1 全挤在小于 0.05 或大于 0.95 的极端两端！<break time="0.6s"/>
原因正是名字里的“朴素条件独立假设”：分子量 MolWt、重原子数 HeavyAtomCount 和分子表面积 LabuteASA 在化学上高度正相关，GaussianNB 却把同一份“分子大小”证据重复计票了四五次，把后验推向极端！这也告诉我们，必须引入严格刻画输入相关性的高斯过程回归。<break time="1.2s"/>

---

## Slide 7 · PART 02 · Gaussian Process Priors & Kernel Functions

**[画面提示]** 展示 Part 2 章节页，高亮底部进度条第二格 `02 · GP & Kernels`。

现在进入第二部分：高斯过程先验、Cholesky 稳健求解与核函数家族。<break time="0.6s"/>
高斯过程回归是怎么把“无穷多条曲线”装进概率分布里的？又为什么在真实材料相变曲线上，Matérn 核能击败无限光滑的 RBF 核？我们翻到下一页。<break time="1.2s"/>

---

## Slide 8 · GP Prior to Posterior: Cholesky Conditioning & Variance

**[画面提示]** 先看上方先验曲线族，再沿珊瑚色箭头聚焦下方真实计算的香肠带在 x=2.0、5.2、12.0 三处的宽窄变化，右侧高亮 `cho_factor` 与 `cho_solve`。

如果说线性回归是在猜一条固定的直线，那么高斯过程就是把所有可能的光滑曲线看成一个联合高斯分布。<break time="0.6s"/>
工程实现上，我们不用数值不稳定的直接矩阵求逆，而是用 scipy.linalg 的 cho_factor 和 cho_solve 做 Cholesky 下三角分解来稳健求解后验均值和方差。<break time="0.6s"/>
一旦塞入五个真实观测点，不经过这些点的曲线就被淘汰，剩下的合法曲线形成了一条经典的“不确定度香肠带”。<break time="0.6s"/>
看右侧运行结果：在已测点 x 等于 2.0 处，香肠带被紧紧捏扁，标准差降到 0.135；在空白窗口 x 等于 5.2 处，标准差自然鼓起到 0.949；而当你跑到 x 等于 12.0 的远方外推区时，核相似度归零，均值退回先验 0，标准差恢复最大值 1.000 自动发出警告。<break time="1.2s"/>

---

## Slide 9 · Kernels k(x, x'): Phase-Transition Kinks & WhiteKernel

**[画面提示]** 对比上方三张核函数在 `x=5.0` 相变折角上的真实拟合图与 RMSE，再看下方 3×3 协方差矩阵和材料科学默认复合核配方。

决定香肠带性格的核心部件是核函数 k(x, x')。过去很多教程默认推荐无限阶可导的 RBF 核，但真实材料往往存在晶体相变或者陡峭的性能折角。<break time="0.6s"/>
请看上方根据 Cell 25 真实计算的三组对比：曲线在 x 等于 5.0 处发生斜率突变的相变折角。太粗糙的 Matérn 0.5 误差棒偏大，RMSE 为 0.077；无限光滑的 RBF 在折角处强行抹平，RMSE 为 0.053；只有允许一阶导数折角的 Matérn 1.5 拿到最低真实误差 0.049！<break time="0.6s"/>
因此，在材料科学中我们推荐将 ConstantKernel 乘以 Matérn 1.5 再加上 WhiteKernel 作为默认配方；下方 3×3 矩阵也直观展示出，距离近的样本互借信息（0.607），距离远的自动解耦（0.000）。<break time="1.2s"/>

---

## Slide 10 · PART 03 · Exact GPR Posterior, MLE & Pitfalls

**[画面提示]** 展示 Part 3 章节页，高亮底部进度条第三格 `03 · Exact GPR & MLE`。

第三部分我们掀开 GPR 的引擎盖，重点剖析对数边缘似然（LML）自动调噪，以及不加 WhiteKernel 和长度尺度设错时最致命的两类翻车现场。<break time="1.2s"/>

---

## Slide 11 · MLE Noise Separation: Without vs. With WhiteKernel

**[画面提示]** 上方对照均值与方差解析公式，下方左右并排对比 `Without WhiteKernel`（尖刺过拟合、RMSE=0.689）与 `With WhiteKernel`（平滑去噪、RMSE=0.145）。

跟神经网络不同，给定噪声方差后，GPR 的后验全都有精确矩阵闭式解；sklearn 在调用 fit 时还会自动最大化对数边缘似然（LML），帮你平衡拟合精度与复杂度。<break time="0.6s"/>
但请看下方这组惊人的对比反例：我们在 25 个正弦点上人为注入了 0.200 的实验噪声。<break time="0.6s"/>
左下红图是不加 WhiteKernel 的灾难现场：模型以为所有实验点零误差，MLE 把长度尺度一路压到 0.000，画出一条剧烈抖动的锯齿线硬穿过每一个噪点，真实曲线 RMSE 飙升到 0.689，还给出虚假的零误差棒！<break time="0.6s"/>
而右下蓝图加上 WhiteKernel 后，模型自动学出了 0.126 的噪声地板，真实曲线 RMSE 骤降到 0.145，平滑还原了物理信号。<break time="1.2s"/>

---

## Slide 12 · Pitfalls: Bad Lengthscale ℓ, Extrapolation & O(n³)

**[画面提示]** 并排对比 `ell=0.15`、`1.20`、`8.00` 三条真实拟合带与 LML/RMSE 得分，强调 `ell=8.00` 在空白区虚假收窄到 `0.087` 的风险。

除了漏掉 WhiteKernel，工程上还有三个经典陷阱，请看 Cell 22 的三张真实对比：<break time="0.5s"/>
第一，长度尺度 ell 设成 0.15 太短视，模型退化成针尖记忆，刚离开样本均值就掉回零，真实 RMSE 为 0.574，LML 为负 6.14。<break time="0.5s"/>
第二，更危险的是 ell 设成 8.00 过度僵硬！它不但把波形全抹平导致 RMSE 恶化到 0.818、LML 跌到负 16.70，还会让空白窗口 x 等于 5.2 的标准差虚假收窄到 0.087——这会骗你以为自己预测极准，其实完全在瞎猜！<break time="0.6s"/>
第三，因为 Cholesky 分解复杂度是 O(n 的立方)，GPR 最适合两千条以内的小中样本，且务必做好特征缩放与 normalize_y 等于 True。<break time="1.2s"/>

---

## Slide 13 · 17D Tabular GPR & Native Applicability Domain

**[画面提示]** 聚焦上方阿司匹林 vs C8-BTBT、Rubrene 的不确定度柱状图，以及下方 `Calibration & Exercise 04a-3` 校准对比（1.003 vs 1.637，MAE 0.609 vs 0.844）。

最后我们进入第四部分实战：把 GPR 搬上 17 维 AqSolDB 理化特征表。<break time="0.5s"/>
随机抽取 500 个训练分子，用 StandardScaler 缩放后训练 Matérn 加 WhiteKernel，在 100 个测试分子上拿到 1.358 的 RMSE，并且 GPR 后验不确定度与 17 维最近邻距离的相关系数高达 0.972！<break time="0.6s"/>
探针分子自检中，常规小分子药阿司匹林完全落在训练域内，sigma 只有 0.86；而一旦喂入长链有机半导体 C8-BTBT 和红荧烯 Rubrene，我们一行额外的 k-NN 雷达代码都没写，GPR 自带的 sigma 就自动飙红到 1.83 和 2.57 发出越界预警！<break time="0.6s"/>
下方校准与随堂练习 04a-3 的不确定性拒识曲线检验也证明：低 sigma 半数样本真实 RMSE 只有 1.003，高 sigma 半数高达 1.637；在 600 对 300 划分下只保留最自信的前百分之二十分子，MAE 更是从 0.844 降到 0.609，误差棒诚实可靠。<break time="1.2s"/>

---

## Slide 14 · Summary: Core Takeaways from Lecture 04a

**[画面提示]** 依次扫过四张总结卡片与底部练习及 04b 预告条，提示完成 `04a-1`、`04a-2` 和 `04a-3`。

总结一下今天 04a 节的四大收获：<break time="0.5s"/>
第一，贝叶斯定理通过序贯复测打破基础概率陷阱，GaussianNB 可做毫秒排序但谨防共线性带来的 87.1% 极端概率过自信；<break time="0.4s"/>
第二，GPR 用 Cholesky 分解求解函数分布，材料曲面推荐 Matérn 1.5 搭配 WhiteKernel；<break time="0.4s"/>
第三，通过最大边缘似然自动剥离噪声，严防不加 WhiteKernel 与长度尺度失调，并牢记 O(n 的立方) 算力边界；<break time="0.4s"/>
第四，17 维 GPR 自带 r 等于 0.972 的原生适用域预警，不确定度越高真实误差越大。<break time="0.8s"/>
课后请大家依次完成 Notebook 里的 04a-1（序贯 95% 阈值）、04a-2（核函数对比与补测方差坍缩）以及 04a-3（不确定性拒识曲线）三道随堂练习。下一节 04b，我们就给这个 GPR 大脑装上采集函数决策神经，开启贝叶斯优化与自动驾驶实验室实战！<break time="1.2s"/>
