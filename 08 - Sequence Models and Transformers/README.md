# 第八讲：化学与材料序列建模、多头注意力与科学大语言模型（Sequence Models, Transformers & Scientific LLMs）

本讲完整对标林雪平大学（LiU 2026）第 15 讲 *Transformers & Scientific Large Language Models*，沿着**“离散符号分词与词嵌入几何 $\to$ 多头自注意力与三大 Transformer 架构流派（含 `KV-Cache` 加速） $\to$ 现代科学大模型训练原理、零幻觉文献抽取、RAG 与工具调用智能体”**三条清晰递进的主线展开（面向逆向设计的连续潜空间生成模型与扩散模型将在第 09 讲系统讲授）。

## 课件与习题结构

| 文件 | 内容定位 | 核心知识点 |
| :--- | :--- | :--- |
| `08a_tokenization_embeddings_and_seq_probe.ipynb` | **分词器、嵌入几何与序列似然探针** | 化学感知正则表达式分词（`Cl`, `Br`, `[SiH4]`）vs. **从零手写字节对编码（BPE）子词分词**；词嵌入空间几何（静态 vs. 语境嵌入）与 **`Mat2Vec` 材料词向量类比代数**（无铅钙钛矿 $\vec{v}(\text{CsPbI}_3)-\vec{v}(\text{Pb})+\vec{v}(\text{Sn}) \approx \vec{v}(\text{CsSnI}_3)$ 与钠电正极检索）；`Vocab` + `SmilesLSTM` 教师强制训练、**SMILES 枚举对称增强**、基于 **`NLL per token` 的分布外（OOD）异常检测**及 135 样本有机半导体领域微调与灾难性遗忘 |
| `08b_attention_and_transformers.ipynb` | **多头注意力、Transformer 流派与反应预测** | 正弦位置编码；**从零实现缩放点积注意力与多头自注意力（`MultiHeadAttention` 子空间切分与融合）**；残差连接、`LayerNorm`（对比 `BatchNorm`）与 FFN；**三大架构流派横评（Encoder-Only BERT/MatSciBERT vs. Encoder-Decoder T5 vs. Decoder-Only GPT）+ 手写 `KV-Cache` 证明单步 $O(T^2)\to O(T)$ 推理加速**；Suzuki 交叉偶联 SMARTS 模板 vs. `ReactionTransformer`、交叉注意力位点对齐热力图与真实 USPTO 专利反应解析 |
| `08c_scientific_llms_rag_and_agents.ipynb` | **科学大语言模型、文献抽取、RAG 与智能体** | **现代科学大模型四阶段训练管线（自监督预训练与 Chinchilla 缩放定律 $\to$ SFT $\to$ RLHF/DPO 对齐 $\to$ 思维链 CoT 测试时推理）**与提示工程；**零幻觉文献结构化抽取（PERLA/NOMAD 范式：JSON Schema + 逐字引文溯源 + 肖克利–奎伊瑟极限 $33.7\%$ 与化学计量守恒校验）**；**混合检索增强生成（Hybrid RAG：词法 TF-IDF + 领域概念稠密嵌入）**；**多步工具调用科研智能体（ReAct Agent 调用化学计量学、晶体理论密度 $\rho_{\text{XRD}}$ 与阿伦尼乌斯动力学精确计算器）** |
| `08d_exercises.ipynb` | **第八讲基础巩固习题（10 道自包含练习）** | 涵盖化学正则分词往返检验、BPE 单步合并、钙钛矿向量类比、掩码 `NLL per token`、因果缩放注意力、多头拆拼维度追踪、`KV-Cache` 单步等价验证、Suzuki 模板 Canonical 评估、肖克利–奎伊瑟防幻觉校验与晶体学密度工具实现 |
| `solutions/08_sequence_solutions.ipynb` | 课堂练习参考解答（`08a`–`08c`） | 主讲 Notebook 中全部 9 道课堂练习（`08a-1`～`08c-3`，含 Chinchilla 最优预算求解、32k 上下文 `KV-Cache` 显存核算与 LLZO 固态电解质智能体工具链）的完整实现与物理化学讨论 |
| `solutions/08_exercises_solutions.ipynb` | 基础习题集参考解答（`08d`） | `08d_exercises.ipynb` 全部 10 道编程练习的完整参考实现 |

## 建议学习顺序

1. 按顺序阅读并运行 `08a` $\to$ `08b` $\to$ `08c`，尝试各节内嵌练习后再对照 `solutions/08_sequence_solutions.ipynb`；
2. 独立完成 `08d_exercises.ipynb` 中的 10 道基础练习，夯实分词、掩码似然、多头注意力、`KV-Cache` 与防幻觉文献工程的代码细节。
