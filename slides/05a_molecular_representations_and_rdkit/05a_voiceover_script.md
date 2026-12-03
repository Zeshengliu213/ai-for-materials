# Lecture 05a 视频配音逐字稿（ElevenLabs TTS 专用版）

- **对应课件**：`course/slides/05a_molecular_representations_and_rdkit/index.html`（共 15 页）
- **主讲人信息**：Zesheng Liu · Laboratory of Organic Electronics, Linköping University
- **语言风格**：中文学术科普讲解，关键专业术语保留英文
- **ElevenLabs 使用建议**：
  1. **模型选择**：推荐 `Eleven Multilingual v2`（中英混读最自然，且原生支持 `<break time="..."/>` 停顿标签）。
  2. **分段合成**：建议按 Slide 逐页（或按 Part 1–4 分模块）复制正文合成音频，方便后续在剪辑软件中与课件翻页精确对齐。
  3. **停顿标签**：文中 `<break time="0.5s"/>`、`<break time="0.8s"/>`、`<break time="1.2s"/>` 为 ElevenLabs 标准 SSML 停顿标签；如果使用不支持 SSML 的接口，可直接替换为 `...` 或换行。
  4. **常见缩写读法提示**（已在正文中尽量顺口化）：
     - `SMILES`：按英文单词 "smiles" 读
     - `SMARTS`：按英文单词 "smarts" 读
     - `InChIKey`：读作 "InChIKey"（音近 "因奇-凯"）
     - `ECFP4`：按字母数字读作 "E-C-F-P-4"
     - `TPSA` / `MACCS`：按字母读作 "T-P-S-A" / "M-A-C-C-S"
     - `Tanimoto`：读作 "Tanimoto"
     - `log S`：读作 "log S"

---

## Slide 1 · Molecular Representations & RDKit

**[画面提示]** 停留封面页，展示标题《Molecular Representations & RDKit》及配对 Notebook 名称。

大家好，欢迎来到《材料科学中的人工智能》第五章第一节 05a：分子表征与 RDKit 化学信息学。<break time="0.8s"/>
我是林雪平大学有机电子实验室的刘泽生。<break time="0.6s"/>
机器学习模型只认识数字矩阵，不认识烧瓶里的分子，也不懂化学式。<break time="0.5s"/>所以今天我们要解决一个最底层、也最关键的问题：怎样把分子结构无歧义地转化成计算机可读的数学向量，同时防止同系物泄题？<break time="1.2s"/>

---

## Slide 2 · Lecture 05a Roadmap: From Flasks to Feature Vectors

**[画面提示]** 依次点亮 Part 01 到 Part 04 四张卡片，最后落在底部 GOAL 总结条。

先来看一下 05a 节的四步路线图。<break time="0.6s"/>
第一部分是标识符与数据卫生：解决同分异构体、字符串重名和盐类杂质问题；<break time="0.5s"/>
第二部分是全局理化描述符与 MACCS 字典指纹，认识最经典的基线表征及其饱和上限；<break time="0.5s"/>
第三部分深入 Morgan 环形指纹，揭开位碰撞与二值 Tanimoto 相似度等于 1.000 的著名盲区，并用计数指纹破解它，同时完成四套分子表征的 XGBoost 同台大考；<break time="0.5s"/>
第四部分则用确定性 Bemis–Murcko 骨架划分与 Taylor–Butina 聚类，守住训练集和测试集不泄漏的防线。让我们进入第一部分。<break time="1.2s"/>

---

## Slide 3 · PART 01 · Chemical Identifiers & AqSolDB Hygiene

**[画面提示]** 进入第一部分过渡页，展示关键词 Canonical SMILES、InChIKey、SMARTS 与数据清洗。

第一部分的主题是“化学标识符与数据卫生”。<break time="0.6s"/>
很多同学拿到公开数据库就急着跑模型，却忽略了数据库入口往往藏着大量同物异名、混合离子盐甚至化合价报错的脏数据。<break time="0.6s"/>
如果不先把身份证核对清楚，后面模型精度再高也只是建立在流沙之上。<break time="1.2s"/>

---

## Slide 4 · Identifier Hierarchy: Canonical SMILES & 27-Char InChIKey

**[画面提示]** 左侧上半部分对比正丁醇与乙醚同分异构体以及乙醇三种 SMILES 归一化；下半部分突出 27 位 InChIKey 的 14-10-1 分层。

先看上方左图：为什么不能用俗名或分子式做索引？因为正丁醇和乙醚的分子式都是 C4H10O，但一个沸点 118 度、一个只有 35 度，物理性质天差地别。<break time="0.6s"/>
而看上方右图，就算改用 SMILES 字符串，同一个乙醇也能合法写成 CCO、OCC 或者带括号的写法。<break time="0.5s"/>如果不经处理，同一分子会被当成三个不同样本同时落入训练集和测试集！<break time="0.5s"/>在 RDKit 里，调用 MolToSmiles 就能把它们全部归一化为唯一的 Canonical SMILES。<break time="0.8s"/>

如果要跨数据库合并数据，工业界还有一张更硬核的身份证——下方展示的 27 位 InChIKey。<break time="0.5s"/>它严格分为 14、10、1 三段：前 14 个字符编码原子连接图骨架；中间 10 个字符编码双键顺反与手性立体构型；最后 1 个字符表示质子化状态。<break time="0.5s"/>你看顺反二氟乙烯的对比：前 14 位完全一致，而中间 10 位立刻把反式和顺式清楚地区分开来。<break time="1.2s"/>

---

## Slide 5 · SMARTS Queries & Cleaning AqSolDB (9,482 → 8,436)

**[画面提示]** 上半部分对比阿司匹林与咖啡因的 SMARTS 羧基匹配；下半部分展示 AqSolDB 从 9,482 清洗到 8,436 的四步漏斗。

搞定了唯一标识，再看如何按化学官能团检索分子。<break time="0.5s"/>SMILES 用来描述具体分子，而 SMARTS 则是化学结构界的正则表达式。<break time="0.6s"/>右侧代码中，我们定义羧基模式 C(=O)[OH]，阿司匹林准确命中，而只含酰胺羰基的咖啡因则返回不匹配。<break time="0.8s"/>

下方是我们对真实 AqSolDB 水溶解度库做的数据卫生流水线：<break time="0.5s"/>原始表格共有 9,482 条记录；第一步，通过检测 SMILES 里是否带点号，剔除 1,044 条多组分离子盐和混合物；<break time="0.5s"/>第二步，调用 RDKit 解析剩下的结构，直接抓出 2 条存在五价氮超价错误的非法字符串（MolFromSmiles 返回空值 None，而不会让程序崩溃）；<break time="0.5s"/>最终留下的 8,436 个干净单组分分子，经校验拥有 8,436 个互不重复的 InChIKey，这才是可以放心建模的数据池。<break time="1.2s"/>

---

## Slide 6 · PART 02 · 0D–2D Descriptors & MACCS Dictionary Keys

**[画面提示]** 进入第二部分过渡页，提示 217 个 RDKit 描述符与 166 位 MACCS 字典键。

在讲解哈希环形指纹之前，第二部分我们先认识两类最经典、可解释性最强的基线表征：<break time="0.5s"/>一类是全局理化描述符，另一类是基于专家字典的 MACCS 分子指纹。<break time="1.2s"/>

---

## Slide 7 · Global 0D–2D Descriptors vs. 166-Bit MACCS Keys

**[画面提示]** 上方展示阿司匹林与咖啡因的 MW/LogP/TPSA 数值及 0D–2D 分类；下方展示 166 位 MACCS 比特条与 Tanimoto=1.000 警告。

上方展示了 RDKit 内置的 217 个全局零维到二维描述符，涵盖了原子计数、极性表面积 TPSA、脂水分配系数 MolLogP 和拓扑指数。<break time="0.6s"/>阿司匹林和咖啡因分子量相近，但极性截然不同：阿司匹林 LogP 为正 1.31，咖啡因为负 1.03。<break time="0.6s"/>这些描述符物理意义极其直观，不过缺点也很明显：它们把局部拓扑结构压缩成了少数几个宏观标量，而且彼此高度共线。<break time="0.8s"/>

下方则是著名的 166 位 MACCS 密钥，它就像一份包含 166 道固定化学题的问卷——比如第 163 位问有没有六元环，第 154 位问有没有羰基，第 139 位问有没有羟基。<break time="0.5s"/>但请注意底部的饱和陷阱：MACCS 字典不仅数量固定，而且只记录“有还是没有”。<break time="0.5s"/>对于有机半导体里常见的并四苯和并五苯，两者含有的官能团种类完全相同，导致 MACCS 算出的 Tanimoto 相似度直接卡死在 1.000！<break time="1.2s"/>

---

## Slide 8 · PART 03 · Morgan / ECFP Circular Fingerprints

**[画面提示]** 进入第三部分过渡页，突出半径 r=0→2 扩展与 Count Morgan。

怎么摆脱固定字典的束缚，又能分辨长短不同的共轭链呢？<break time="0.5s"/>第三部分我们请出化学信息学的主力武器：Morgan 环形指纹，也就是文献中常说的 ECFP。<break time="1.2s"/>

---

## Slide 9 · Morgan (ECFP4) Mechanism: Radial Shells to 2048 Bits

**[画面提示]** 左侧阿司匹林上标出 r=0、r=1、r=2 同心圆扫描，箭头指向右侧 2048 维 Binary 与 Count 向量条；下方解释超参数权衡。

Morgan 指纹的工作方式就像雷达扫描：<break time="0.5s"/>半径 r 等于 0 时，记录中心重原子的元素、电荷和成环属性；<break time="0.4s"/>接着向外扩展 1 键、2 键半径，把局部片段拓扑通过哈希模 2048 映射到固定长度的向量槽位里。<break time="0.6s"/>半径等于 2 对应直径 4 条化学键，这就是文献中最标准的 ECFP4 指纹。<break time="0.8s"/>

这里有两个工程细节要记住：<break time="0.5s"/>第一，向量的维度 fpSize 通常取 2,048 甚至更高。我们在抗癌药伊马替尼（含 66 个独特局部子结构）上做过定量位碰撞实验：如果把 fpSize 设成 64，碰撞次数多达 27 次，碰撞率高达 40.9%；而升到 2,048 维后，碰撞骤降到仅 1 次，碰撞率压低到 1.5%！<break time="0.5s"/>第二，新版 RDKit 推荐统一使用右侧代码中的 rdFingerprintGenerator.GetMorganGenerator 接口。以阿司匹林为例，它激活了 24 个比特位，而这些片段的总出现次数达到 35 次。<break time="1.2s"/>

---

## Slide 10 · The Binary Tanimoto = 1.000 Blind Spot & Count Fix

**[画面提示]** 左侧并排展示并四苯与并五苯分子结构，中间对比珊瑚色警告 Binary Tanimoto = 1.000 与深蓝色 Count Tanimoto = 0.818。

来看这一页最核心的破案现场：为什么很多材料 AI 初学者用指纹做回归效果很差？<break time="0.6s"/>观察并四苯和并五苯：它们的分子尺寸明明不同，带隙和溶解度也差很远，但在半径 r 等于 2 的局部视角下，两者拥有的局部分子环境种类完全一致——都是 11 个激活位！<break time="0.6s"/>因此，如果你调用默认的二值指纹 GetFingerprint，算出的 Tanimoto 相似度竟然是 1.000，相当于告诉模型“这两个分子一模一样”。<break time="0.8s"/>

解决办法非常简单，只需换成右侧代码中的 GetCountFingerprint。<break time="0.5s"/>计数指纹保留了每个片段出现的频次——并四苯总计 54 次，并五苯 66 次。代回下方统一的向量 Tanimoto 公式后，并四苯和并五苯的相似度立刻恢复到合理的 0.818；在三联噻吩和四联噻吩的对比中，也能从盲目的 1.000 精准降至 0.750。<break time="0.5s"/>记住：做材料物性回归时，优先选用计数指纹。<break time="1.2s"/>

---

## Slide 11 · 4-Way Benchmark: Descriptors vs. MACCS vs. Morgan

**[画面提示]** 左侧上方横向柱状图对比四套表征在 2,000 个 AqSolDB 分子上的 Test RMSE 与 R2；下方展示矩阵维度与稀疏度卡片。

光讲原理不够，我们把四套分子表征放到同一套 2,000 个 AqSolDB 干净样本、完全相同的 8 比 2 划分上，用同一个 XGBoost 模型同台打榜。<break time="0.6s"/>
先看第一名：17 维全局 0D-2D 理化描述符仅含 17.7% 的零元素，凭借最直接的极性与疏水物理信号，拿下了最低的 1.091 测试集 RMSE 和最高的 0.772 R 方。<break time="0.6s"/>
再看指纹内部的内战：2048 维的二值与计数 Morgan 稀疏度同样高达 98.7%，但保留了重复频次的 Count Morgan 跑出了 1.185 的误差和 0.732 R 方，甚至把 167 维 MACCS 字典的 1.306 甩在身后；而丢弃频次的 Bit Morgan 直接垫底，误差高达 1.476，R 方跌到 0.583。<break time="0.8s"/>
这再次验证了工程经验：小分子常规物性回归优先用致密物理描述符，高维指纹则务必开启 Count 计数。<break time="1.2s"/>

---

## Slide 12 · PART 04 · Bemis–Murcko Scaffolds & Chemical Splits

**[画面提示]** 进入第四部分过渡页，展示 MurckoScaffoldSmiles 与 Descending-Size Scaffold Split。

有了可靠的分子向量，最后一道关口是如何正确切分训练集与测试集。<break time="0.6s"/>如果只用普通的随机切分，哪怕做了 Canonical SMILES 去重，同一个共轭母核换条侧链的“亲戚分子”依然会同时出现在训练集和测试集里，制造虚假的高准确率。<break time="1.2s"/>

---

## Slide 13 · Bemis–Murcko Scaffolds: Stripping Side Chains to Cores

**[画面提示]** 展示 C8-BTBT 修剪为 BTBT 母核，以及 TIPS-Pentacene 修剪为 Pentacene 母核的结构对比，底部注明无环分子回退逻辑。

这就是 Bemis–Murcko 骨架提取的用武之地。<break time="0.5s"/>它的规则非常符合物理化学直觉：把分子外围所有的增溶烷基链和端基取代基通通修剪掉，只保留核心环系和连接它们的桥键。<break time="0.6s"/>看上面的例子：长链修饰的 C8-BTBT 被干净地还原为 BTBT 母核；带有大体积三异丙基硅乙炔基的 TIPS-并五苯，也露出了它内部的五环并苯骨架。<break time="0.8s"/>

写代码时有一个极易踩中的坑：像乙醇这样的无环分子，没有环系可以保留，MurckoScaffoldSmiles 会返回空字符串。<break time="0.5s"/>如果不加处理，数据集里所有链状分子（在 2,000 个 AqSolDB 样本里足足有 503 个）全会被合并成一个“空字符串超级大组”！<break time="0.5s"/>正确的做法就像右侧代码最后那样，用 or 补上唯一编号回退 acyclic_i。<break time="1.2s"/>

---

## Slide 14 · Random Split vs. Scaffold Split & Taylor–Butina Clustering

**[画面提示]** 上半部分对比 Random Split 同系物泄漏与按骨架规模降序的确定性划分；下半部分展示 Taylor–Butina 聚类圆圈及 600 分子聚类结果。

提取出 1,114 个独特骨架后，我们严格按照 MoleculeNet 的确定性“按骨架规模降序划分”规则：先把大骨架簇优先填满 1,600 个训练样本（涵盖 714 个骨架），把剩下的 400 个小众未见骨架留给测试集，训练集与测试集的骨架交集严格为零！<break time="0.6s"/>
对比结果非常直观：在 2048 维 Count Morgan 配合 XGBoost 上，随机划分因为同系物泄题把测试集 RMSE 虚降到了 1.185；一旦切换到真正考察跨母核外推能力的骨架划分，误差立刻恶化到 1.512，真实落差高达 +0.327！<break time="0.8s"/>

最后看下方的补充工具 Taylor–Butina 聚类：它不需要修剪侧链，而是直接按 1 减去 Tanimoto 相似度作为化学距离，把阈值半径内的类似物聚成一簇。<break time="0.5s"/>在 600 个分子上，当距离阈值 cutoff 设为 0.45（对应 Tanimoto 相似度大于等于 0.55）时，一共聚出 468 个簇，其中 85.0% 是孤立单分子；调整阈值到 0.25 或 0.65 可以灵活控制挑出的代表分子数量，以最小实验成本覆盖最广的化学空间。<break time="1.2s"/>

---

## Slide 15 · Summary: Core Takeaways from Lecture 05a

**[画面提示]** 展示四张总结卡片、05a 练习提示与下一节 05b 预告条。

总结一下今天 05a 的四大核心收获：<break time="0.5s"/>
第一，先卫生、后建模：用 Canonical SMILES 和 27 位 InChIKey 去重对齐，并剔除点号盐与非法价态；<break time="0.4s"/>
第二，看清基线边界：217 个描述符物理直观但共线，166 位 MACCS 会在重复单元处饱和；<break time="0.4s"/>
第三，活用计数环形指纹并看清表征差异：2,048 维压低位碰撞，Count Morgan 化解二值盲区，17 维物理描述符在小分子溶解度上领先；<break time="0.4s"/>
第四，守住评估防线：用带无环回退的 Murcko 骨架配合确定性骨架划分杜绝同系物泄漏。<break time="0.8s"/>

课后请完成 Notebook 里的练习 05a-1、05a-2 与 05a-3。下一节 05b，我们将学习怎样构造无量纲物理特征、把控 Pipeline 防泄漏，并用博弈论 SHAP 拆解模型的每一个预测值！我们 05b 再见。<break time="1.2s"/>
