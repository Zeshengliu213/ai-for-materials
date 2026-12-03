# Lecture 02e 视频配音逐字稿（ElevenLabs TTS 专用版）

- **对应课件**：`course/slides/02e_pipelines_validation_and_ad/index.html`（共 14 页）
- **主讲人信息**：Zesheng Liu · Laboratory of Organic Electronics, Linköping University
- **语言风格**：中文学术科普讲解，关键专业术语保留英文
- **ElevenLabs 使用建议**：
  1. **模型选择**：推荐 `Eleven Multilingual v2`（中英混读最自然，且原生支持 `<break time="..."/>` 停顿标签）。
  2. **分段合成**：建议按 Slide 逐页（或按 Part 1–4 分模块）复制正文合成音频，方便后续在剪辑软件中与课件翻页精确对齐。
  3. **停顿标签**：文中 `<break time="0.5s"/>`、`<break time="0.8s"/>`、`<break time="1.2s"/>` 为 ElevenLabs 标准 SSML 停顿标签；如果使用不支持 SSML 的模型，可直接替换为 `...` 或换行。
  4. **常见缩写读法提示**（已在正文中尽量顺口化）：
     - `Pipeline` / `ColumnTransformer`：直接按英文读出
     - `CV` / `GridSearchCV` / `GroupKFold`：读作 "C-V"、"Grid-Search-C-V"、"Group-K-Fold"
     - `AD` / `5-NN`：读作 "A-D" 或 "适用域"、"5近邻"
     - `joblib` / `NaN` / `log S`：读作 "job-lib"、"N-A-N"、"log S"

---

## Slide 1 · 封面：ML Pipelines, Validation & Applicability Domain

**[画面提示]** 停留封面页，展示课程标题《ML Pipelines, Validation & Applicability Domain》与数据集标注 `AqSolDB, N = 8,438`。

大家好，欢迎来到《材料科学中的人工智能》第二讲的收官课程：02e 科研防坑工程——流水线、交叉验证与适用域。<break time="0.8s"/>
我是林雪平大学有机电子实验室的刘泽生。<break time="0.6s"/>
恭喜大家学完了从线性回归到 XGBoost 的全部经典监督学习算法。<break time="0.5s"/>但在真实的材料 AI 科研和顶刊审稿里，把模型代码跑通其实只占百分之三十，另外百分之七十的成败，取决于你的验证流程是否严谨、有没有不小心作弊、以及会不会对越界新材料一本正经地胡说八道。<break time="1.2s"/>

---

## Slide 2 · 课程路线图：四大科研大坑与工程解法

**[画面提示]** 依次亮起四个 Part 卡片，最后落在底部 `GOAL` 总结条上。

今天这节课专门帮大家拆掉四个最容易导致审稿拒稿或实验翻车的隐蔽大坑：<break time="0.5s"/>
第一部分，预处理数据泄漏与脏表格处理，教你用 `ColumnTransformer` 和 `Pipeline` 从代码机制上把泄漏彻底封死；<break time="0.5s"/>
第二部分，告别单次切分靠运气和拿测试集调参的坏习惯，建立“训练集—五折模拟考—密封期末考”的三段式隔离与搜索调参规范；<break time="0.5s"/>
第三部分，揭穿随机划分过于乐观的假象，用结构家族 `GroupKFold` 和跨尺寸外推做真正的科研大考；<break time="0.5s"/>
第四部分，给模型装上 5-NN 适用域越界报警雷达，并交给你一套安全持久化部署的标准打包清单。<break time="1.2s"/>

---

## Slide 3 · Part 1：零泄漏异构流水线

**[画面提示]** 停留 Part 1 过渡页，高亮 `Data Leakage`、`SimpleImputer`、`ColumnTransformer` 与 `Pipeline`。

让我们进入第一部分：零泄漏异构数据流水线。<break time="0.6s"/>
为什么审稿人一看到“全集标准化再划分”就直接拒稿？我们先用一个纯白噪声的铁证来看清危害。<break time="1.0s"/>

---

## Slide 4 · 数据泄漏：让纯白噪声凭空刷出虚假高分

**[画面提示]** 对比上方珊瑚色错误流程（Fake `R² = +0.437`）与下方深蓝正确流水线（True `R² = -0.372`）。

很多初学者写代码喜欢顺手对整张表先做一遍缺失值填补、标准化或者相关性选特征，然后再做 `train_test_split` 或交叉验证。<break time="0.6s"/>
来看右侧这段 15 行代码揭示的惊悚事实：我们用随机数生成了 80 个样本、2,000 列纯高斯白噪声，特征 X 和目标 y 之间没有任何物理关系。<break time="0.6s"/>
如果你在 5 折交叉验证之前，先用全集跑了一遍 `SelectKBest` 挑出相关性最高的 20 列，交叉验证竟然能刷出正 0.437 的虚假 R 方！<break time="0.8s"/>
原因很简单：特征选择器偷看了测试折的答案，把纯巧合当成了规律。这在样品少、描述符多的小样本材料数据集上极其致命！<break time="0.6s"/>
而一旦把 `SelectKBest` 和 `Ridge` 一起装进 `make_pipeline`，强迫每一折只在训练集内部学习参数、再用训练集的尺子去转换验证集，R 方立刻回到诚实的负 0.372。记住铁律：凡是带 `.fit()` 的预处理步骤，绝不允许触碰划分前的全集。<break time="1.2s"/>

---

## Slide 5 · 实验室脏表格实战：ColumnTransformer + Pipeline

**[画面提示]** 展示 `df_dirty` 分流为 `num`（中位数插补 + 标准化）与 `cat`（独热编码）后汇入 `Pipeline` 的架构图。

真实的实验室表格几乎从来不是纯数字，往往混杂着漏测的 NaN 缺失值，以及像溶剂或芳香环类型这样的文字类别列。<break time="0.6s"/>
在 02e Notebook 里，我们给 AqSolDB 人为制造了 8% 的随机缺失值，并新增了一列文字特征 `RingType`。<break time="0.6s"/>
这时候请出 `ColumnTransformer` 当分流阀：17 个数值列走左边，用训练集中位数 `SimpleImputer` 抗异常值填补后接 `StandardScaler`；文字类别列走右边，用 `OneHotEncoder` 并务必开启 `handle_unknown="ignore"`，保证测试集万一出现新溶剂名称时不会崩溃，而是优雅输出全零向量。<break time="0.8s"/>
最后用 `Pipeline` 把分流器和模型焊成一根封闭水管，在脏测试集上，Ridge 稳稳跑出 1.427，而练习 02e-2 换成随机森林后直接降到 1.052，全程零数据泄漏。<break time="1.2s"/>

---

## Slide 6 · Part 2：交叉验证与超参数调优

**[画面提示]** 停留 Part 2 过渡页，展示 `3-Stage Isolation`、`StratifiedKFold`、`GridSearchCV` 与 `RandomizedSearchCV`。

堵住了预处理泄漏，接下来进入第二部分：如何科学地做交叉验证与超参数调优，杜绝“拿期末考卷反复刷题”。<break time="1.0s"/>

---

## Slide 7 · 三段式隔离与五折交叉验证

**[画面提示]** 扫描顶部 80/20 密封切分条、中间五折轮转矩阵，以及底部三种 Splitter 选择卡。

很多同学调参时，会把 k 等于 3、5、7、10 挨个在 `X_test` 上跑一遍，挑分数最高的写进论文——这其实叫“测试集过拟合”。<break time="0.6s"/>
正规做法必须严格遵守三段式隔离：<break time="0.4s"/>
第一阶段，最开始就切出 20% 的 `X_test` 锁进保险箱；<break time="0.4s"/>
第二阶段，只在 80% 训练集上做 5 折交叉验证，轮流用 4 份练手、1 份模拟考。把完整的 `pipe_knn` 塞进 `GridSearchCV`，让它自己挑出最佳近邻数 `k=7`，5 折模拟考平均 RMSE 为 1.111；<break time="0.5s"/>
第三阶段，全剧终时才拆封 `X_test` 考一次，得到 1.118，和模拟考高度吻合！<break time="0.6s"/>
另外注意底部选型：回归任务用 `KFold`，而像 02b 那样的分类任务记得换用 `StratifiedKFold`，保证每一折的正负样品比例完全一致。<break time="1.2s"/>

---

## Slide 8 · GridSearchCV vs. RandomizedSearchCV 与双下划线传参

**[画面提示]** 对比左上 4×4 死板网格与右上 16 次随机采样的覆盖效果，并指向底部 `step__param` 语法与练习 02e-1 提升。

把 `Pipeline` 放进调参器时，有一个新手必踩的命名语法：必须用“步骤名加双下划线再加参数名”，比如 `knn__n_neighbors` 和 `knn__weights`。<break time="0.6s"/>
在练习 02e-1 里，我们同时搜索近邻数和距离权重，发现 `k=10` 加上按距离反比加权 `distance` 后，5 折 CV 降到 1.070，测试集降到 1.084。<break time="0.8s"/>
再看上方两张图对比：当只有一两个离散参数时，`GridSearchCV` 网格穷举很合适；可一旦要同时调 XGBoost 或 SVR 的三四个连续参数，网格点数会指数爆炸，而且死板的格子很容易正好错过狭长的最优甜区。<break time="0.6s"/>
这时换用 `RandomizedSearchCV`，在相同算力次数里随机撒点采样，反而更容易命中高性能区间。<break time="1.2s"/>

---

## Slide 9 · Part 3：结构家族分组与跨尺寸外推

**[画面提示]** 停留 Part 3 过渡页，突出 `Homologous Siblings`、`GroupKFold (LOCO-CV)` 与 `HeavyAtomCount > 22`。

现在进入材料科学领域最核心、也最容易让实验合作者大失所望的第三大坑：为什么论文里交叉验证 R 方高达 0.85，拿到一个新分子骨架一测就翻车？<break time="1.0s"/>

---

## Slide 10 · GroupKFold 与跨尺寸外推：诚实的验证阶梯

**[画面提示]** 指向顶部 RDKit 绘出的萘与 2-甲基萘“亲兄弟”分子，随后聚焦下方从 `0.999` 飙升到 `1.568` 的柱状图。

答案就在顶部这两张 RDKit 结构图里：化学数据库里挤满了同系物“亲兄弟”，比如萘和 2-甲基萘。<break time="0.6s"/>
如果按传统的随机 5 折划分，哥哥分进训练集、弟弟分进测试集，模型根本不用学物理规律，靠死记硬背哥哥的答案就能轻松答对弟弟！<break time="0.8s"/>
2018 年 Meredig 等人在经典论文中提出了著名的 LOCO-CV（在代码里就是 `GroupKFold`）：把同一个环系家族的分子整组打包，要么全进训练集、要么全进测试集，绝不串门！<break time="0.6s"/>
看下方 AqSolDB 上同一个随机森林的实测阶梯：随机 5 折误差看似只有 0.999；换成按环数和杂原子数分组的 `GroupKFold`，误差立刻升到 1.154；如果更严苛一点，只用重原子数小于等于 22 的小分子训练、专门考大于 22 的大分子，误差直接暴涨超过百分之五十，飙升到 1.568！<break time="0.6s"/>
到第 05 章学会 RDKit 分子图后，我们还会用 Bemis-Murcko 骨架把家族划分做到原子级精准。<break time="1.2s"/>

---

## Slide 11 · Part 4：适用域（AD）与安全部署

**[画面提示]** 停留 Part 4 过渡页，聚焦 `5-NN Distance Radar`、`95% Threshold` 与 `joblib Persistence`。

就算验证做得很诚实，模型真正上线使用时还是会遇到最后一个问题：万一用户塞进一个训练集里从没见过的怪胎分子，怎么办？<break time="1.0s"/>

---

## Slide 12 · 适用域雷达：用 5-NN 距离拦截越界分子

**[画面提示]** 指向左侧 17 维特征空间的 `d = 1.77` 警戒圆圈，再依次展示右侧四张 RDKit 探针分子卡片和距离进度条。

机器学习模型有一个很危险的性格：它永远不会主动说“我不知道”，哪怕遇到天外飞仙一样的分子，也会面不改色地吐出一个离谱预测值。<break time="0.6s"/>
解决办法就是装上适用域雷达 Applicability Domain。<break time="0.5s"/>在标准化后的 17 维训练空间里，我们算出每个训练分子到最近 5 个邻居的平均欧氏距离，取第 95 百分位数 `1.77` 作为安全警戒线。<break time="0.8s"/>
看右侧四个真实探针分子的测试结果：常见药阿司匹林距离只有 0.27，小共轭核心 BTBT 是 1.39，都稳稳落在安全圈内；<break time="0.5s"/>
而一旦换成长辛基侧链有机半导体 C8-BTBT，距离瞬间跳到 2.70，超大稠环并四苯衍生物 Rubrene 更是高达 4.23——雷达立刻亮红灯拦截！<break time="0.6s"/>
在实际科研中，除了特征空间欧氏距离，还可以结合第 05 章的 Tanimoto 指纹相似度或线性模型的杠杆值共同把关。<break time="1.2s"/>

---

## Slide 13 · 模型持久化与工程部署暗坑

**[画面提示]** 对比上方珊瑚色裸模型陷阱与下方深蓝 `joblib` 完整安全打包方案。

最后提醒大家一个从科研笔记走向课题组共享工具时的工程暗坑：千万不要只写一行 `joblib.dump(rf)` 保存一个裸模型！<break time="0.6s"/>
裸模型至少会踩中四颗雷：漏存中位数插补器和标准化缩放器、新表格列顺序对不上导致特征错位、没有绑定适用域越界报警、以及跨 scikit-learn 大版本反序列化失败。<break time="0.8s"/>
正确的做法看右侧代码：把完整 `Pipeline`、适用域检测器、安全阈值 `1.77`、精确列名清单 `cols` 以及当前 `sklearn` 版本号，全部装进一个字典用 `joblib` 打包保存。<break time="0.6s"/>
在预测函数 `predict_with_ad` 里，强制先按 `cols` 重排输入表格列，再同步返回预测值与越界布尔标记：阿司匹林顺利给出负 1.94，而 Rubrene 直接被红灯拦截。<break time="1.2s"/>

---

## Slide 14 · 第二章总复盘与防坑清单

**[画面提示]** 依次扫过四张总结卡片，最后停留在 `NEXT · 02F & MODULE 03` 提示条。

到此，整个第二章监督学习圆满收官！让我们把这一章浓缩成四条肌肉记忆：<break time="0.5s"/>
第一，算法天梯从 2.34 的哑模型一路进化到 1.015 的随机森林与调优 XGBoost（默认 1.029），按数据量与外推需求理性选型；<break time="0.4s"/>
第二，先锁死测试集，把所有填补、缩放、编码焊死在 `Pipeline` 里；<break time="0.4s"/>
第三，用五折交叉验证汇报均值与标准差，面对新材料家族务必加做 `GroupKFold` 与跨尺寸外推；<break time="0.4s"/>
第四，预测必须配适用域雷达，部署必须打包完整流水线与特征清单。<break time="0.8s"/>

请大家趁热打铁完成 02e 的两道随堂练习，以及包含 8 道综合实战的 `02f_exercises.ipynb`。<break time="0.5s"/>下一讲第三章，我们将进入无监督学习，探索没有标签的高维材料空间降维与聚类！我们第三章再见。<break time="1.0s"/>
