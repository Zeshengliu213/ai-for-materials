# Lecture 05b 视频配音逐字稿（ElevenLabs TTS 专用版）

- **对应课件**：`course/slides/05b_feature_engineering_and_shap/index.html`（共 15 页）
- **主讲人信息**：Zesheng Liu · Laboratory of Organic Electronics, Linköping University
- **语言风格**：中文学术科普讲解，关键专业术语保留英文
- **ElevenLabs 使用建议**：
  1. **模型选择**：推荐 `Eleven Multilingual v2`（中英混读最自然，且原生支持 `<break time="..."/>` 停顿标签）。
  2. **分段合成**：建议按 Slide 逐页（或按 Part 1–4 分模块）复制正文合成音频，方便后续在剪辑软件中与课件翻页精确对齐。
  3. **停顿标签**：文中 `<break time="0.5s"/>`、`<break time="0.8s"/>`、`<break time="1.2s"/>` 为 ElevenLabs 标准 SSML 停顿标签；如果使用不支持 SSML 的接口，可直接替换为 `...` 或换行。
  4. **常见缩写读法提示**（已在正文中尽量顺口化）：
     - `QED`：按字母读作 "Q-E-D"
     - `PAINS`：按英文单词 "pains" 读
     - `TPSA` / `MI` / `RFE` / `MDI`：按字母读作 "T-P-S-A" / "M-I" / "R-F-E" / "M-D-I"
     - `SHAP` / `TreeSHAP`：读作 "shap" / "tree-shap"
     - `log S`：读作 "log S"

---

## Slide 1 · Feature Engineering, Selection & SHAP

**[画面提示]** 停留封面页，展示标题《Feature Engineering, Selection & SHAP》及配对 Notebook 名称。

大家好，欢迎来到《材料科学中的人工智能》第五章第二节 05b：特征工程、特征选择与 SHAP 博弈论可解释性。<break time="0.8s"/>
在材料科学的小样本数据集里，有一条黄金法则：1 个切中物理本质的好特征，往往胜过 100 个盲目堆砌的冗余列。<break time="0.6s"/>
同时，今天顶刊审稿人除了看 RMSE 和 R 方，一定会追问一句：你的模型究竟凭什么做出这个预测？让我们一起揭开答案。<break time="1.2s"/>

---

## Slide 2 · Lecture 05b Roadmap: From Raw Descriptors to Explainable AI

**[画面提示]** 依次展示 Part 01 到 Part 04 四张路线图卡片，落在底部 GOAL。

本节围绕 3,000 个抽样清洗后的 AqSolDB 单组分分子，串起一个完整的四步工程闭环：<break time="0.5s"/>
第一部分是理化描述符、类药性经验规则和结构警报器体检；<break time="0.5s"/>
第二部分学习如何用 ChemRatioTransformer 把 29 维广延特征拓展为 34 维无量纲物理比率，并用互信息捕捉火山曲线；<break time="0.5s"/>
第三部分对比三大特征选择流派，并揭示为什么 34 到 10 维 RFE 筛选必须放进 4 阶段 Pipeline 防泄漏；<break time="0.5s"/>
第四部分用合作博弈论和 TreeSHAP，完成单分子级的精确归因与共线性审计。<break time="1.2s"/>

---

## Slide 3 · PART 01 · Descriptors, Ro5 & MedChem Filters

**[画面提示]** 进入第一部分过渡页，展示关键词 MolLogP、TPSA、Fsp3、QED、PAINS 与共线性。

第一部分我们先给候选分子库和特征列做一次“化学体检”。<break time="0.6s"/>
在把两百多列描述符一股脑喂给 XGBoost 之前，先看懂核心理化指标、反应性假阳性结构，以及描述符内部严重的共线性抱团问题。<break time="1.2s"/>

---

## Slide 4 · Physicochemical Descriptors, Lipinski Ro5 & QED

**[画面提示]** 上方并排展示对乙酰氨基酚、阿司匹林、布洛芬与并五苯的结构及数值；下方展示 Lipinski 五规则与 QED 进度条。

来看四个经典分子的理化画像：对乙酰氨基酚、阿司匹林、布洛芬和有机半导体并五苯。<break time="0.6s"/>
在药物和分子设计中，最经典的启发式经验是 Lipinski 五规则，它用分子量不超过 500、LogP 不超过 5 等硬阈值筛选口服候选物。<break time="0.6s"/>
但硬阈值太粗糙了，所以我们更常用连续的定量类药性指标 QED，把多种理化参数融合成 0 到 1 之间的综合评分：你看布洛芬高达 0.822，而完全刚性疏水的并五苯只有 0.292。<break time="0.8s"/>
同时注意 FractionCSP3 这个指标，它衡量 sp3 杂化碳的比例——并五苯是全共轭平面，Fsp3 等于 0，与它极难溶解、合成与加工受限的特征高度吻合。<break time="1.2s"/>

---

## Slide 5 · PAINS / Brenk Alerts & Collinear Descriptor Clusters

**[画面提示]** 上方对比罗丹宁 PAINS 警报结构与干净的布洛芬；下方展示相关性超过 0.90 的分子尺寸孪生矩阵。

第二步体检是结构警报与冗余列清理。<break time="0.5s"/>
看上方左侧的罗丹宁衍生物：用 RDKit 的 FilterCatalog 扫描 PAINS 和 Brenk 规则库，立刻抓出了三个反应性警示标签。<break time="0.5s"/>这类结构在湿实验里极易发生非特异性反应制造假阳性，高通量筛选前必须先标红拦截；而右侧的布洛芬则是零警报。<break time="0.8s"/>

再看下方这张相关性矩阵：在 RDKit 217 个描述符里，分子量、摩尔折射率、重原子数、价电子数和 LabuteASA 表面积，彼此之间的皮尔逊相关系数全部在 0.92 到 0.990 之间！<break time="0.5s"/>同时像自由基电子数这类特征几乎全为 0，方差接近零。<break time="0.5s"/>如果不先剔除零方差列并处理这些“孪生兄弟”，模型的重要性归因就会严重失真。<break time="1.2s"/>

---

## Slide 6 · PART 02 · Domain Ratios & Mutual Information

**[画面提示]** 进入第二部分过渡页，提示 PolarSurfaceFrac、HBondDensity 与火山曲线互信息。

清理完垃圾，第二部分进入特征工程最激动人心的环节：用物理直觉造特征，并用信息论找非线性信号。<break time="1.2s"/>

---

## Slide 7 · Extensive Counts → Intensive Physical Ratios

**[画面提示]** 上方展示三个除以表面积或重原子数的无量纲变换；下方条形图对比变换前后相关系数与互信息的暴涨。

为什么原始的极性表面积 TPSA 和溶解度的线性相关系数只有微弱的 +0.124？<break time="0.6s"/>
因为 TPSA 和氢键数目都属于“广延量”——分子本身越大，它的绝对极性面积和原子数往往一起变大，大的疏水骨架会把极性基团的助溶效应彻底淹没。<break time="0.8s"/>
解决办法就是物理里最经典的无量纲化：我们在 ChemRatioTransformer 中构造 5 个强度比值，把 29 维原始矩阵拓展到 34 维。<break time="0.5s"/>用 TPSA 除以总表面积 LabuteASA 得到极性表面占比 PolarSurfaceFrac；用氢键供受体总数除以重原子数得到氢键密度 HBondDensity。<break time="0.6s"/>看下方在 3,000 个 AqSolDB 样本上的真实结果：PolarSurfaceFrac 的线性相关系数跃升 3.9 倍到正 0.480（互信息从 0.102 升到 0.194），HBondDensity 的互信息更飙升 4.7 倍达到 0.281！同时 5 折 RidgeCV 误差也稳定从 1.3072 降到 1.2982。<break time="1.2s"/>

---

## Slide 8 · Why Mutual Information Catches the Sabatier Volcano

**[画面提示]** 左侧画出抛物线形火山曲线和几乎水平的红色线性拟合线；右侧对比 Pearson r = +0.049 与 MI = 1.531。

在工程筛选特征时，还有一个非常危险的盲区：很多人习惯只用皮尔逊相关系数 r 来筛选特征。<break time="0.6s"/>
看左侧这张催化领域著名的萨巴蒂尔火山曲线：当吸附能过弱或过强时活性都很低，只有在中间最优位置达到峰值，形状是一条对称的倒 U 抛物线。<break time="0.6s"/>如果强行做线性相关，左右两翼正负斜率刚好互相抵消，算出 Pearson r 只有可怜的 0.049——相当于直接把最核心的物理特征给漏掉了！<break time="0.8s"/>
右侧展示的互信息 Mutual Information 则衡量两个变量的联合分布偏离独立分布的程度，只要存在任何非线性依赖就一定大于零，在这组火山数据上稳稳给出了 1.531 的高分。<break time="1.2s"/>

---

## Slide 9 · PART 03 · Feature Selection & Zero-Leakage Pipelines

**[画面提示]** 进入第三部分过渡页，突出 Filter、LassoCV、RFE 与 sklearn Pipeline。

特征多了以后，怎么删繁就简，又怎么保证筛选过程不偷偷泄露测试集答案？第三部分给出完整工程答案。<break time="1.2s"/>

---

## Slide 10 · Three Selection Families: 34 → 10 Features Without Loss

**[画面提示]** 上方展示 Filter、Embedded、Wrapper 三类方法；下方条形图对比 34 维全量、RFE 10 维与 LassoCV 的误差，并列出保留的 10 个特征。

特征选择共有三大流派：不看下游模型的过滤法 Filter、训练过程中通过 L1 正则化把 34 维压零到 15 维的嵌入法 LassoCV（测试集 RMSE 1.258），以及让模型反复打分剔除最弱特征的包装法 RFE。<break time="0.8s"/>
看下方我们在 AqSolDB 上的实测对比：34 维全量特征训练 XGBoost 的测试 RMSE 是 1.026；而把方差过滤、标准化和随机森林 RFE 装进 4 阶段 Pipeline，狂砍百分之七十一的特征、只保留最核心的 10 个特征后，测试 RMSE 为 1.099，依然保持紧凑与高精度！<break time="0.6s"/>
更令人欣喜的是，RFE 自动保留的 10 个特征里，赫然包含我们刚才亲手构造的 PolarSurfaceFrac 和 HBondDensity。<break time="1.2s"/>

---

## Slide 11 · The Leakage Trap: Scaling & Selection Inside Pipeline

**[画面提示]** 上半部分对比错误的先筛选后 CV 与正确的 Pipeline 内筛选；下半部分展示纯随机白噪声实验从 +0.433 跌回 -0.184 的铁证。

接下来是材料 AI 论文审稿最容易直接拒稿的一条红线：特征选择和数据标准化引起的交叉验证泄漏。<break time="0.6s"/>
看右侧这个极其震撼的反例实验：我们用随机数生成器造了 80 行、500 列的纯高斯白噪声，X 和 y 之间没有任何物理关联，真实 R 方应该等于零甚至为负。<break time="0.6s"/>
但如果你在交叉验证切分之前，先在全数据集上偷看标签挑出相关度最高的前 10 列，5 折交叉验证竟然会骗你算出正的 +0.433！这就是验证集标签信息提前偷跑进了筛选器。<break time="0.8s"/>
只要把 SelectKBest 和 Ridge 回归严密锁进 scikit-learn 的 Pipeline，保证每个折只在训练集内部 fit，同样的数据立刻原形毕露跌回负 0.184。再配合上一节学的骨架划分，才能守住零泄漏底线。<break time="1.2s"/>

---

## Slide 12 · PART 04 · Game Theory & SHAP Explainability

**[画面提示]** 进入第四部分过渡页，突出 Shapley 四条公理、TreeSHAP 瀑布图与共线性归因对比。

模型训练完、误差达标了，最后一步是回答审稿人和实验合作者的灵魂拷问：到底哪个官能团或描述符主导了这个分子的预测结果？<break time="1.2s"/>

---

## Slide 13 · Shapley Values: 4 Axioms & Exact 16-Subset Coalitions

**[画面提示]** 上半部分展示 Shapley 四条公理和加权边际贡献公式；下半部分展示测试集第 0 号样本在 Ridge(1.0) 上的 4 特征精确瀑布平衡校验。

1953 年经济学家 Lloyd Shapley 在合作博弈论中提出了公平分账的数学解，并证明它是唯一同时满足四条公理的归因方式：效率性（所有贡献加起来严丝合缝等于总收益）、对称性、哑元性和可加性。<break time="0.8s"/>
看下方我们在测试集第 0 号样本和 Ridge 回归上的 4 特征精确枚举验证：4 个特征共有 2 的 4 次方等于 16 个子集联盟。<break time="0.5s"/>从训练集均值基准负 2.9856 出发，加上 MolLogP 的 +0.1914、TPSA 的 +0.1662、分子量的 +0.7168 以及环密度 RingDensity 的 +0.4286，最后加和精确等于模型完整预测值负 1.482479，残差小于十的负十二次方；同时对称孪生特征给出完全相同的 +0.4846，哑元噪声列的贡献仅有 7.40e-17！<break time="1.2s"/>

---

## Slide 14 · TreeSHAP: Global Beeswarm, Waterfall & Collinearity Audit

**[画面提示]** 左侧展示样本 #423 向左推进的 TreeSHAP 瀑布拆账与样本 #423（八氯二苯醚）疏水结构提示；右侧柱状图对比注入 MolLogP_noisy 后 MDI、Permutation 与 TreeSHAP 的份额分裂。

当特征有几十个时，指数级子集枚举就算不动了。好在对于 XGBoost 等树模型，Lundberg 等人发明了多项式时间精确算法 TreeSHAP。<break time="0.6s"/>
在 xgb_10 模型上，TreeSHAP 算出的全局平均绝对贡献前五名分别是 MolLogP（1.311）、BertzCT（0.250）、HallKierAlpha（0.168）、PolarSurfaceFrac（0.145）和 MolWt（0.141）。<break time="0.6s"/>
看左侧的单分子瀑布图：对于最难溶样本 #423（真实溶解度负 10.10，模型预测负 10.624），负向条带从基准负 2.985 严格向左推进，TreeSHAP 清楚指出最大推手就是贡献负 5.198 的 MolLogP，接着是 BertzCT 负 0.957 和 PolarSurfaceFrac 负 0.816。<break time="0.8s"/>
再看右侧反例 3 的共线性审计：当我们在数据集里注入一个只加了极微小高斯噪声的孪生列 MolLogP_noisy 后，无论 MDI、置换重要性还是 TreeSHAP 都会把原本属于 MolLogP 的功劳分走一大半（噪声列抢走 43.9% 到 60.8% 份额），甚至把 BalabanJ 的置换重要性压成 0.0%！所以解译 XAI 之前，必须先清理共线冗余列。<break time="1.2s"/>

---

## Slide 15 · Summary: Feature Engineering & Explainable AI (05b)

**[画面提示]** 展示四张总结卡片与下一节 05c 桥接预告。

总结今天 05b 节的四大收获：<break time="0.5s"/>
第一，先做 Ro5、QED、PAINS 与共线性体检；<break time="0.4s"/>
第二，用无量纲强度比值和互信息释放物理信号；<break time="0.4s"/>
第三，把 34 到 10 维筛选封装进 4 阶段 Pipeline，在精简维度的同时守住零泄漏红线；<break time="0.4s"/>
第四，用基于公理的 TreeSHAP 实现可解释归因。<break time="0.8s"/>

但哪怕把 2D 特征做到极致，水溶解度的误差依然停在 1.0 上下，因为二维拓扑看不见三维立体构象，更看不见破坏晶体所需的晶格能！下一节 05c，让我们正式跨入三维空间、物理对称性与实验熔点。我们 05c 再见！<break time="1.2s"/>
