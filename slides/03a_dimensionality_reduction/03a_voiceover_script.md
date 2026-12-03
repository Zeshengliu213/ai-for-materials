# Lecture 03a 视频配音逐字稿（ElevenLabs TTS 专用版）

- **对应课件**：`course/slides/03a_dimensionality_reduction/index.html`（共 14 页）
- **主讲人信息**：Zesheng Liu · Laboratory of Organic Electronics, Linköping University
- **语言风格**：中文学术科普讲解，关键专业术语保留英文
- **ElevenLabs 使用建议**：
  1. **模型选择**：推荐 `Eleven Multilingual v2`（中英混读最自然，且原生支持 `<break time="..."/>` 停顿标签）。
  2. **分段合成**：建议按 Slide 逐页（或按 Part 1–4 分模块）复制正文合成音频，方便后续在剪辑软件中与课件翻页精确对齐。
  3. **停顿标签**：文中 `<break time="0.4s"/>`、`<break time="0.6s"/>`、`<break time="0.8s"/>`、`<break time="1.2s"/>` 为 ElevenLabs 标准 SSML 停顿标签。
  4. **常见缩写读法提示**：
     - `PCA` / `t-SNE` / `SVD`：按英文习惯拼读，t-SNE 读作 "t-sne"
     - `AqSolDB` / `LKB-P`：按英文拼读或读作 "AqSolDB"、"L-K-B-P"
     - `log S`：读作 "log S"
     - `TPSA` / `MolLogP`：按英文术语自然拼读

---

## Slide 1 · Dimensionality Reduction & Chemical Space Maps

**[画面提示]** 停留标题页，展示课程名称、Module 03a 编号与讲师单位。

大家好，欢迎来到《材料科学中的人工智能》第三讲《无监督学习》的第一节：降维与化学空间地图。<break time="0.8s"/>
我是林雪平大学有机电子实验室的刘泽生。<break time="0.6s"/>
在前两讲的监督学习里，我们一直有“标准答案”也就是标签 y 牵着走。<break time="0.5s"/>
但真实的材料科研开局，往往一个实验标签都没有，手里只有几千个候选分子的十几维甚至上百维描述符。<break time="0.6s"/>
今天这一讲，我们就从零开始，带大家认识高维空间的“维数灾难”，并用 PCA 主成分分析和非线性 t-SNE，给无标签分子库画出一张清晰的化学空间星图。<break time="1.2s"/>

---

## Slide 2 · Lecture 03a Roadmap: Mapping High-D Chemical Space

**[画面提示]** 展示四个 Part 卡片与底部的课程目标。

我们先来看一下 03a 的四段式学习路线图。<break time="0.6s"/>
第一部分，我们用 5 行代码亲眼见证“维数灾难”，理解 PCA 旋转找最大方差的几何与 SVD 数学原理，并拆穿一个不标准化直接降维的陷阱；<break time="0.5s"/>
第二部分，把 PCA 放到 8,438 个纯净 AqSolDB 分子上，看看机器在完全不知道溶解度标签的情况下，能不能自己拆出物理意义；<break time="0.5s"/>
第三部分，突破线性限制，引入非线性流形展开算法 t-SNE，在 28 维膦配体库 LKB-P 上划出化学岛屿，并立下三条读图铁律；<break time="0.5s"/>
第四部分，结合随堂练习串联方法选型，为下一节的自动聚类铺路。让我们正式开始！<break time="1.2s"/>

---

## Slide 3 · PART 01 · Curse of Dimensionality & Linear PCA

**[画面提示]** 过渡到 Part 01 分隔页。

首先进入第一部分：高维空间的维数灾难，以及线性降维基石 PCA。<break time="1.2s"/>

---

## Slide 4 · The Curse of Dimensionality: Distance Collapse in High-D

**[画面提示]** 左侧展示 2 维致密点云 vs 200 维稀疏球壳及最远/最近距离比对数条形图，右侧展示 5 行实验代码。

为什么我们非要降维不可？很多人以为只是为了画图好看，其实背后藏着一个致命的几何现象，叫“维数灾难”。<break time="0.6s"/>
来看右侧这段只有几行的实验代码：我们在 d 维单位超立方体里随机撒 200 个点，然后用 scipy 的 pdist 算所有点对之间的距离，看看最远距离除以最近距离的比值。<break time="0.8s"/>
在二维平面里，这个比值高达 290.74，亲疏远近一目了然；<break time="0.5s"/>
升到 10 维，比值骤降到 6.56；<break time="0.4s"/>
升到 50 维，只剩 1.99；<break time="0.4s"/>
而到了 200 维，最远点对居然只比最近点对远 1.37 倍！<break time="0.6s"/>
也就是说，在高维空间里，所有分子几乎均匀地退到外围角落里，彼此之间的距离变得差不多远。<break time="0.5s"/>
一旦距离失去了区分度，任何依赖“找最近邻”的算法都会失灵，这就是我们必须先做降维的物理和几何根源。<break time="1.2s"/>

---

## Slide 5 · PCA Geometry & SVD: Projecting onto Maximum Variance

**[画面提示]** 左侧上方展示二维相关点云中正交旋转出的 PC1 和 PC2 轴，下方展示协方差特征分解与 SVD 公式。

既然要降维，怎么压才能保留最多信息？主成分分析 PCA 的思路非常直观：<break time="0.6s"/>
想象手里有一团高维分子点云，PCA 就像拿着相机绕着点云转，寻找一个“铺得最开、信息量最大”的拍照角度。<break time="0.6s"/>
第一根新坐标轴 PC1，对准整个点云方差最大的方向；第二根新坐标轴 PC2，则在严格垂直于 PC1 的正交方向里，再挑出次大方差的方向。<break time="0.8s"/>
从数学上看，这就是对标准化后的特征协方差矩阵做特征值分解，或者直接做奇异值分解 SVD。<break time="0.5s"/>
正交性带来了一个巨大的额外福利：原来高度相关的特征，比如分子量和分子表面积，投影到 PC1 和 PC2 后点积严格为零，彻底消除了多重共线性。<break time="1.2s"/>

---

## Slide 6 · Mandatory Preprocessing: Unscaled vs. Scaled PCA

**[画面提示]** 左右对比未缩放（PC1=94.5% 被 BertzCT 垄断）与 StandardScaler 后（PC1=50.6%, PC2=15.9%）的载荷条形图。

这里一定要敲响第一记警钟，这也是第 2.2 节反例实验的核心坑点：做 PCA 之前，必须先做 StandardScaler 标准化！<break time="0.8s"/>
来看左侧的对比实验：如果不做缩放，直接把原始描述符丢进 PCA，你会惊讶地发现 PC1 的解释方差比居然高达 94.5%！<break time="0.5s"/>
是不是说明数据完美压缩成一维了？大错特错！查看 PC1 的载荷权重，拓扑复杂度指数 BertzCT 独占 0.938，分子量占 0.291，而极性、氢键这些数值只有零点几到几十的特征，权重几乎归零。<break time="0.6s"/>
因为 PCA 最大化的是绝对方差，谁的数值单位跨度大、平方后方差大，谁就绑架了第一主轴。<break time="0.6s"/>
只有先用 StandardScaler 把每一列拉齐到均值为 0、标准差为 1，我们才能得到右侧健康的 50.6% 和 15.9%，让所有化学特征站在同一起跑线上。<break time="1.2s"/>

---

## Slide 7 · PART 02 · Decoding 17D AqSolDB Without Labels

**[画面提示]** 过渡到 Part 02 分隔页。

记住标准化这条铁律，我们进入第二部分：用 17 维 PCA 无监督解码 8,438 个真实 AqSolDB 分子。<break time="1.2s"/>

---

## Slide 8 · AqSolDB Scree Plot: 5 PCs Retain 93.2% Information

**[画面提示]** 展示碎石图柱状占比与珊瑚色累计方差折线，突出前 2 轴 66.5% 和前 5 轴 93.2%。

动手前先做一行常规数据清洗：用正则表达式检查 SMILES 中是否包含点号，剔除掉一千多个离子盐和混合物，留下 8,438 个纯净的单组分中性分子，每个分子有 17 个 RDKit 理化描述符。<break time="0.8s"/>
把标准化后的 17 维矩阵送进 PCA，得到左侧这张碎石图。<break time="0.6s"/>
蓝色柱子是每个主成分单独解释的方差比例：PC1 占 50.6%，PC2 占 15.9%，PC3 占 13.7%。<break time="0.5s"/>
看上面那条珊瑚色的累计方差折线：仅仅前两个主成分就已经保住了 66.5% 的信息；到第 5 个主成分时，累计保留信息高达 93.2%！<break time="0.6s"/>
这意味着我们把 17 维压缩到 5 维，信息损失还不到百分之七。<break time="1.2s"/>

---

## Slide 9 · PCA Loadings: Machine Rediscovers Size & Polarity

**[画面提示]** 上半部分展示 PC1 载荷柱状图（四个尺寸特征均为 +0.32~+0.33），下半部分展示 PC2 双向载荷条形图。

更令人拍案叫绝的在后面。请注意，到目前为止，我们从来没有把水溶解度 log S 告诉过 PCA。<break time="0.6s"/>
但当我们把前两个主成分的载荷，也就是原始 17 个特征的线性权重画出来时，化学规律自己浮出了水面。<break time="0.6s"/>
看上方 PC1 的前四大权重：重原子数 0.333、表面积 LabuteASA 0.329、价电子数 0.327、分子量 0.321——四个尺寸特征几乎齐步走，机器自动总结出了一根“分子尺寸轴”。<break time="0.8s"/>
再看下方 PC2 的双向柱状图：负方向最极端的是氢键供体数负 0.397 和极性表面积 TPSA 负 0.379；正方向最极端的是可旋转键正 0.199 和脂水分配系数 MolLogP 正 0.513。<break time="0.6s"/>
机器学习在没有任何标签提示下，独立重现了决定溶液热力学的两大核心物理主轴：分子大小，以及亲水极性对抗疏水脂溶性。<break time="1.2s"/>

---

## Slide 10 · Auditing PC2 Extremes: Cyclodextrins vs. Long Diamines

**[画面提示]** 左侧展示 AqSolDB 化学空间分布示意，右侧上下两张卡片通过 RDKit 结构对比 γ-环糊精与长链二胺。

做完载荷分析，我们来对照随堂练习 03a-1 做一个非常关键的“正负号核查”。<break time="0.6s"/>
因为主成分特征向量的整体符号在不同算力平台或库版本下可能翻转，千万不要想当然地给坐标轴贴正负标签。<break time="0.6s"/>
在当前数据中，我们用 nlargest 和 nsmallest 分别把 PC2 最高和最低的极端分子揪出来：<break time="0.6s"/>
PC2 最高、达到正 12.91 的，是一条 36 碳长链二烯二胺，MolLogP 高达 26.25，极性表面积只有 12.03，实测水溶解度低至负 9.71；<break time="0.6s"/>
而 PC2 最低、降到负 36.52 的，则是满身羟基的 γ-环糊精，MolLogP 低至负 17.41，TPSA 高达 633.2，水溶解度达到负 0.75。<break time="0.6s"/>
先查极端分子验证物理方向，再画图讲故事，这是计算化学家必备的严谨习惯。<break time="1.2s"/>

---

## Slide 11 · PART 03 · Nonlinear Manifold Unfolding with t-SNE

**[画面提示]** 过渡到 Part 03 分隔页。

线性 PCA 虽然好解释，但如果高维分子分布在一个弯曲折叠的曲面上，PCA 就会“拍糊”。接下来进入第三部分：非线性流形展开算法 t-SNE。<break time="1.2s"/>

---

## Slide 12 · Linear PCA vs. Nonlinear t-SNE on 28D Phosphine Ligands

**[画面提示]** 上方对比弯曲弧线被 PCA 压扁重影 vs t-SNE 展开成三座清晰岛屿，下方展示高斯 p_ij 到学生 t 分布 q_ij 的三步数学内核。

为了理解 t-SNE 的威力，我们换上真实催化数据集 LKB-P：包含 348 个膦配体和 28 维量子化学 DFT 描述符。<break time="0.6s"/>
在这个 28 维空间里，二维 PCA 只保留了 65.1% 的方差，许多不同配体家族叠在了一起。<break time="0.6s"/>
而 t-SNE 换了一套完全不同的玩法：<break time="0.5s"/>
第一步，在高维空间用高斯分布度量相似度，把距离近的邻居赋予很高的条件概率 p_j|i；<break time="0.5s"/>
第二步，在二维画布上不用高斯分布，而是换用尾巴更肥厚的学生 t 分布来计算 q_ij，给原本挤在一起的远邻留出充足的退让空间，防止“拥挤效应”；<break time="0.5s"/>
第三步，最小化两者之间的非对称 KL 散度。<break time="0.6s"/>
结果就是，28 维膦配体库在二维平面上自动展开成一座座边界分明的化学岛屿。<break time="1.2s"/>

---

## Slide 13 · Three Iron Rules for Reading t-SNE & Method Selection

**[画面提示]** 上方展示三条红蓝警告卡片，下方对比 PCA 与 t-SNE 的选用指南及 .transform() API 差异。

画出漂亮的 t-SNE 岛屿图之后，请一定背下这三条读图铁律，否则发文章审稿人一问一个准：<break time="0.6s"/>
第一条，不要量岛屿之间的距离！看 KL 散度公式，高维本来很远的两个配体 p_ij 接近于零，哪怕二维里把它们隔十万八千里，损失函数也几乎不扣分，所以岛间空白没有任何定量含义；<break time="0.6s"/>
第二条，岛屿面积大不代表化学多样性高，因为困惑度 perplexity 会自动调整局部带宽，把疏的、密的簇画成差不多大小的视觉直径；<break time="0.6s"/>
第三条，t-SNE 没有 .transform() 方法！它是纯直推式坐标优化，新合成一个测试分子时不能直接投影进来，必须用 PCA，或者把新旧分子拼成一张表重新跑。<break time="1.2s"/>

---

## Slide 14 · Summary: Lecture 03a — Dimensionality Reduction

**[画面提示]** 展示四张总结卡片与下一节 03b 预告条。

我们来总结一下 03a 的全部收获：<break time="0.5s"/>
第一，200 维空间的距离比会坍缩到 1.37，降维势在必行；<break time="0.4s"/>
第二，PCA 之前必须先 StandardScaler，这样 5 个主成分就能留住 AqSolDB 百分之九十三点二的信息，并自然拆出尺寸与亲疏水双轴；<break time="0.4s"/>
第三，t-SNE 擅长展开局部邻域岛屿，但严禁量岛间距离、也不支持新样本 .transform()；<break time="0.4s"/>
第四，做分析时务必用载荷和极端分子核对轴的正负号。<break time="0.8s"/>
请大家课后亲手跑通练习 03a-1（PC2 极端分子）、03a-2（perplexity 90 与未缩放 LKB-P）以及 03a-3（7 个有机半导体联合 t-SNE）。下一节 03b，我们将从“画地图”升级到“自动划家族”：学习 K-means、DBSCAN、GMM、层次家族树与图半监督学习。我们下节见！<break time="1.2s"/>
