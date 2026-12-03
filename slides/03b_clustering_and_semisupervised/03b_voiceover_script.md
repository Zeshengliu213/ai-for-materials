# Lecture 03b 视频配音逐字稿（ElevenLabs TTS 专用版）

- **对应课件**：`course/slides/03b_clustering_and_semisupervised/index.html`（共 15 页）
- **主讲人信息**：Zesheng Liu · Laboratory of Organic Electronics, Linköping University
- **语言风格**：中文学术科普讲解，关键专业术语保留英文
- **ElevenLabs 使用建议**：
  1. **模型选择**：推荐 `Eleven Multilingual v2`（中英混读最自然，且原生支持 `<break time="..."/>` 停顿标签）。
  2. **分段合成**：建议按 Slide 逐页（或按 Part 1–4 分模块）复制正文合成音频，方便后续在剪辑软件中与课件翻页精确对齐。
  3. **停顿标签**：文中 `<break time="0.4s"/>`、`<break time="0.6s"/>`、`<break time="0.8s"/>`、`<break time="1.2s"/>` 为 ElevenLabs 标准 SSML 停顿标签。
  4. **常见缩写读法提示**：
     - `K-means` / `DBSCAN` / `GMM` / `ARI`：按英文习惯拼读
     - `LabelSpreading` / `GroupKFold`：按英文词组自然读出
     - `eps`：读作 "epsilon" 或 "e-p-s"

---

## Slide 1 · Clustering, Family Trees & Semi-Supervised Learning

**[画面提示]** 停留标题页，展示课程名称、Module 03b 编号与讲师单位。

大家好，欢迎回到《材料科学中的人工智能》第三讲第二节：聚类、家族树与图半监督学习。<break time="0.8s"/>
我是林雪平大学有机电子实验室的刘泽生。<break time="0.6s"/>
上一节我们用降维画出了无标签化学空间地图。今天，我们要把工具箱再升一级：<break time="0.5s"/>
第一，如何让机器自动把上千个材料划分成不同的结构家族；<break time="0.4s"/>
第二，如何用聚类反过来为监督学习筑起一道防数据泄漏的测试墙；<break time="0.4s"/>
第三，当经费只够测 50 个实验标签时，如何利用图半监督学习把剩下的 950 个无标签分子也利用起来。<break time="1.2s"/>

---

## Slide 2 · Lecture 03b Roadmap: Four Unsupervised & Graph Engines

**[画面提示]** 展示四个 Part 卡片与底部的课程目标。

先浏览一下 03b 的四段式路线图：<break time="0.6s"/>
第一部分，最经典的质心聚类 K-means，拆解它的两步迭代舞以及怎么用轮廓系数挑选簇数 k；<break time="0.5s"/>
第二部分，超越圆球硬边界，介绍按密度连片的 DBSCAN，以及能给出软概率的椭圆高斯混合模型 GMM；<break time="0.5s"/>
第三部分，不用提前猜 k 的凝聚层次家族树，以及用 Cluster Split 暴露真实跨家族外推误差；<break time="0.5s"/>
第四部分，实战小预算图半监督 LabelSpreading，对比弯月流形与 17 维化学空间里的真实外推及标签泄漏陷阱，并串联三道随堂练习。让我们出发！<break time="1.2s"/>

---

## Slide 3 · PART 01 · K-means: The Assign–Update Two-Step Dance

**[画面提示]** 过渡到 Part 01 分隔页。

首先进入第一部分：K-means 聚类，一场“认大哥、移中心”的优雅两步舞。<break time="1.2s"/>

---

## Slide 4 · K-means Mechanics: k-means++ Initialization & Convergence

**[画面提示]** 上方展示三步迭代流程图，下方展示最小化簇内平方和目标与 k-means++、n_init=10 的防局部最优策略。

K-means 是材料大数据分簇里最快、最经典的起点。<break time="0.6s"/>
它的运行机制只需要记住三步：<break time="0.4s"/>
第一步，用 k-means++ 初始化策略，尽量把 k 个种子质心在化学空间里撒得彼此远离；<break time="0.5s"/>
第二步，分配阶段，每个分子测量到所有质心的距离，归顺最近的那个质心；<break time="0.5s"/>
第三步，更新阶段，把每个簇的质心移动到簇内所有成员的几何均值处。<break time="0.6s"/>
反复重复二、三两步，目标函数“簇内平方和 Inertia”每一步都会单调下降，通常十几步就稳稳收敛。<break time="0.5s"/>
另外记得在 scikit-learn 里保留 n_init=10，让它换十次初始种子选惯性最低的那组结果，避开糟糕的局部最优。<break time="1.2s"/>

---

## Slide 5 · Choosing k: Inertia Elbow vs. Silhouette Score on LKB-P

**[画面提示]** 上方双轴图对比 LKB-P 数据集 k=2..7 的 Inertia 下降曲线与 Silhouette 轮廓系数柱状图，下方展示轮廓系数公式。

面对 348 个 LKB-P 膦配体、28 维 DFT 描述符，怎么知道该分成几簇最合适？<break time="0.6s"/>
请注意，簇数 k 越大，簇内平方和 Inertia 必然单调下降，从 k=2 的 7141.2 一路掉到 k=7 的 4075.6，所以绝不能光挑 Inertia 最小的。<break time="0.8s"/>
我们引入样本级轮廓系数 Silhouette Score：分子 i 的轮廓系数等于外簇最近距离 b_i 减去同簇平均距离 a_i，再除以两者最大值，取值在负 1 到正 1 之间。<break time="0.6s"/>
在 LKB-P 上扫描 k=2 到 7，轮廓系数在 k=2 达到 0.249 峰值，在 k=5 出现一个 0.219 的局部小峰。<break time="0.5s"/>
结合弯折肘部位置和化学领域常识，就能稳健定下候选簇数。<break time="1.2s"/>

---

## Slide 6 · PART 02 · Beyond Spheres: DBSCAN & Gaussian Mixtures

**[画面提示]** 过渡到 Part 02 分隔页。

K-means 天生假设每簇都是圆球且没有噪点。第二部分我们请出密度聚类 DBSCAN 和软概率 GMM，打破圆球限制。<break time="1.2s"/>

---

## Slide 7 · DBSCAN vs. K-means: Non-Convex Crescents & Outliers

**[画面提示]** 左右对比双半月加 5 个噪点测试：左侧 K-means (ARI=0.247) 竖直劈歪，右侧 DBSCAN (ARI=1.000) 完美还原并标出 5 个 -1 噪点。

来看这个非常经典的压力测试：两个弯月形流形簇，外加 5 个离群实验噪点。<break time="0.6s"/>
左侧是 K-means：因为只能沿着 Voronoi 垂直平分线切硬边界，它一刀把两个弯月全劈乱了，还原率 ARI 只有 0.247，而且还把 5 个孤立噪点强行拉进簇里。<break time="0.8s"/>
右侧换上 DBSCAN：只要邻居在半径 eps=0.22 内聚集不少于 5 个点，就一路接力连成片。<break time="0.5s"/>
不需要提前告诉它有几个簇，DBSCAN 以 ARI 等于 1.000 满分还原了两条弯月，同时把那 5 个稀疏噪点全部自动打上了 -1 标签。<break time="1.2s"/>

---

## Slide 8 · DBSCAN Sensitivity: Tuning Neighborhood Radius eps

**[画面提示]** 展示第 2.3 节三个 eps 诊断卡片（0.08 碎片、0.22 恰好、0.80 合并）及核心点/边界点/噪点说明。

在第 2.3 节参数扫描中，我们来测试 DBSCAN 最敏感的半径参数 eps：<break time="0.6s"/>
当 eps 设得太小，比如 0.08，邻域球太小，连不到一起，弯月立刻碎成 22 个碎片，多达 99 个点被打成噪声；<break time="0.6s"/>
当 eps 设得太大，比如 0.80，邻域球一口气跨过两条弯月之间的空白沟壑，把两个家族强行融成 1 大坨；<break time="0.6s"/>
只有落在密度尺度恰当的 0.22 区间，核心点、边界点和 -1 噪声才能界限分明。<break time="1.2s"/>

---

## Slide 9 · GMM: 5D PCA + BIC Selection & Soft Boundary Probabilities

**[画面提示]** 上方展示 5D PCA 压缩与带方向椭圆高斯等高线，下方展示 BIC 扫描曲线（k=4 极小值 6680.0）与 58 个过渡区配体软概率提示。

如果很多化学家族在特征空间里呈倾斜的椭圆形，而且边界有重叠，这时候就轮到高斯混合模型 GMM 登场了。<break time="0.6s"/>
但请注意一个致命的维度陷阱：如果在 28 维原空间直接拟合全协方差 GMM，每个簇光协方差矩阵就要估计 406 个参数，面对仅 348 个配体极易严重过拟合！<break time="0.8s"/>
所以正确流程是先用 PCA 把 LKB-P 降到保留 93% 以上信息的 5 维，再用 BIC 准则从 k=2 到 8 扫描，在 k=4 处找到极小值 6680.0。<break time="0.6s"/>
调用 predict_proba() 后，我们揪出了 58 个最大归属概率低于 80% 的过渡区配体——例如 302 号配体在四个簇上的后验概率大约是 17%、49%、35% 和 0%。这种“不非黑即白”的软概率思维，对挑过渡区分子做实验极有价值。<break time="1.2s"/>

---

## Slide 10 · PART 03 · Hierarchical Family Trees & Cluster Split

**[画面提示]** 过渡到 Part 03 分隔页。

第三部分我们来看不用预设簇数的凝聚层次家族树，以及聚类怎么直接帮助监督学习防止过拟合。<break time="1.2s"/>

---

## Slide 11 · Agglomerative Clustering: Ward-Linkage Ligand Dendrogram

**[画面提示]** 展示 348 个 LKB-P 配体的 Ward 层次树状图、合并高度代价与珊瑚色横切线，右侧附上 PMe3 和 PPh3 的 RDKit 结构示意。

如果你一开始完全不知道数据有几大类，凝聚层次聚类是最好的探索工具。<break time="0.6s"/>
它从每个分子自成一簇开始，每一步合并“引起簇内总方差增量最小”的那一对，也就是 Ward 准则，一步步长成左侧这棵化学家族谱系树。<break time="0.8s"/>
树状图的纵轴记录了每次合并的化学差异代价 Δ。<break time="0.5s"/>
注意看 30.53 到 36.98 之间突然拉长的一截竖线，在此横切一刀，348 个配体干净利落地分成了 121、115、96 和 16 个配体四大化学分支。<break time="1.2s"/>

---

## Slide 12 · Cluster Split (GroupKFold): Exposing Extrapolation Error

**[画面提示]** 对比 AqSolDB 上随机 5 折交叉验证 (RMSE=0.998) 与 KMeans(10)+GroupKFold(5) (RMSE=1.287)，下方用乙苯/丁苯示意图展示同系物泄漏。

学完聚类，我们来揭示一个它对监督学习的反哺绝招：Cluster Split。<break time="0.6s"/>
在 AqSolDB 上训练随机森林预测溶解度，如果按传统随机 5 折交叉验证切分，像乙苯和丁苯这样的同系物近亲会被随机拆进训练集和验证集，模型靠“认近亲”轻轻松松拿到 0.998 的 RMSE。<break time="0.8s"/>
但如果先用 K-means 把 8,438 个分子聚成 10 个结构簇，再用 GroupKFold 按整簇留出测试，验证集面对的是从未见过的全新化学家族，RMSE 立刻跳升到 1.287，足足高出百分之二十九。<break time="0.6s"/>
这再次印证了第二章的信条：跨家族外推永远比簇内插值更难、也更真实。<break time="1.2s"/>

---

## Slide 13 · PART 04 · Graph Semi-Supervised Learning (LabelSpreading)

**[画面提示]** 过渡到 Part 04 分隔页。

最后进入第四部分：在标签极度匮乏的科研初期，如何用图半监督学习让无标签分子也开口说话。<break time="1.2s"/>

---

## Slide 14 · LabelSpreading: Manifold Wins vs. 17D Inductive & Leakage Traps

**[画面提示]** 上方展示弯曲双半月 6 个锚点扩散至 294 个无标签分子（1.000 vs LogReg 0.847），下方对比 17D AqSolDB 严格盲测（LogReg 0.810 vs LS 0.780）与标签泄漏假高分（0.865）。

LabelSpreading 到底什么时候封神、什么时候翻车？我们来看两组对照实验。<break time="0.6s"/>
首先在弯曲的双半月流形上，每条弯月只测 3 个点、总共仅仅 6 个标签，其余 294 个全部标为 -1。<break time="0.5s"/>
纯线性逻辑回归只能画一条直线，准确率只有 0.847；而 LabelSpreading(k=7, alpha=0.8) 顺着高密度邻域桥梁迭代染色，直接拿到了 1.000 的满分！同时注意调参边界：k=3 太小图会断裂（0.541），k=100 太大又会跨月过平滑（0.507）。<break time="0.8s"/>
但换到 17 维真实 AqSolDB 严格诱导盲测——50 个已标、750 个无标池、外加 200 个绝不参与构图的盲测分子时，由于溶解度边界偏线性，干净的 LabelSpreading(k=15) 准确率是 0.780，反而不如逻辑回归的 0.810。<break time="0.6s"/>
更要严防死守的是右边的泄漏陷阱：如果不小心把 30% 测试集真值提前混进图里，准确率会虚假飙升到 0.865！做科研一定要做干净的诱导式测试，并拿简单监督基线诚实对照。<break time="1.2s"/>

---

## Slide 15 · Summary: Lecture 03b — Clustering & Semi-Supervised

**[画面提示]** 展示四张总结卡片与下一节 03c 预告条。

我们来快速复盘 03b 的工具选型手册：<break time="0.5s"/>
球状快速分簇用 K-means，配合 k-means++ 和轮廓系数；<break time="0.4s"/>
弯月形状或需要剔除实验噪点用 DBSCAN，小心调好 eps 半径；<break time="0.4s"/>
需要软归属概率查过渡态用 GMM；<break time="0.4s"/>
画家族谱系树用 Ward 层次聚类，别忘了把聚类簇送进 GroupKFold 防泄漏；<break time="0.4s"/>
预算极少时可用 LabelSpreading 利用无标签几何结构，但务必拿简单监督基线对照。<break time="0.8s"/>
做完练习 03b-1（eps 与 GMM）、03b-2（LKB-P 四大家族无监督 ARI）以及 03b-3（Cluster Split 聚类粒度），下一节 03c 我们将直接挑战 Science 2021 顶刊实战：看科学家如何仅凭 4 个已知正例、零个负例，用 1,000 次共识聚类发现 8 个全新双核钯催化剂！我们下节见。<break time="1.2s"/>
