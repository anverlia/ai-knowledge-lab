# AI 学习与深度研究：证据表

本页是 [AI 专用 SOP](ai-learning-sop.md) 的依据与实验方向，不是论文全文库。检索日期：2026-12-02 UTC。以同行评议会议、期刊原文为主；少数作者预印本和设计文单独标注。看材料是否回答当前问题、可否定位证据、能否反驳，不按国别、引用量或排行榜决定真伪。

## 1. 主动搜索和工具使用

| 原始来源 | 这篇做了什么 | 对 SOP 的启发和边界 |
| --- | --- | --- |
| [ReAct · ICLR 2023](https://openreview.net/forum?id=WE_vluYUL-X) | 在问答和交互任务中交替进行推断与工具操作。 | 搜索不是一次性动作；根据收到的结果调整子问题。文中任务结果不是开放世界的通用保证。 |
| [RAG · NeurIPS 2020](https://proceedings.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) | 将模型参数与外部可检索索引结合，比较两种生成条件。 | 区分“用到外部知识”和“改变参数”。论文实现包含微调，不能说所有 RAG 都使用同一种训练。 |
| [FLARE · EMNLP 2023](https://aclanthology.org/2023.emnlp-main.495/) | 根据下一段生成中低置信度的内容触发再次检索。 | 支持按缺口查的设计思路；模型置信度不是事实可信度，本库的触发还看是否缺原始依据。 |
| [Self-RAG · ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/25f7be9694d7b32d5cc670927b8091e1-Paper-Conference.pdf) | 训练模型按需检索，并用反思标记评价检索与生成。 | 说明“何时查”和“怎样核”可分开设计；不能把用提示模拟该行为称为复现论文。 |
| [Search-o1 · EMNLP 2025](https://aclanthology.org/2025.emnlp-main.276/) | 当推理遇到知识缺口时动态搜索，并在结果回到主流程前处理检索材料。 | 深研时先提取与问题相关的证据，再综合，不把整页材料堆进上下文。 |
| [《大语言模型的工具使用综述》·《自动化学报》](https://www.aas.net.cn/cn/article/doi/10.16383/j.aas.c240793) | 中文综述，梳理工具使用方法、评测和扩展应用。 | 用来定位技术路径；综述不是当前某工具的成功率保证。 |
| [《面向大语言模型生成能力提升的检索增强生成研究进展》·《软件学报》](https://rjxb.alljournals.cn/jos/article/pdf/7684) | 从检索与增强生成两侧组织 RAG 方法、应用和挑战。 | 分开诊断检索和生成失败，避免线索找对就算答案对。 |
| [Tongyi DeepResearch · 作者技术报告，2025](https://arxiv.org/abs/2510.24701) | 通义团队用专门中训练和后训练提升多步信息搜寻，并报告中文网页基准。 | 是训练型系统的研究线，不是 Dot 普通学习的必要条件；分数属于作者报告，未用来排国家或产品名次。 |

## 2. 证据、纠错与引用

| 原始来源 | 这篇做了什么 | 对 SOP 的启发和边界 |
| --- | --- | --- |
| [RARR · ACL 2023](https://aclanthology.org/2023.acl-long.910/) | 为生成内容查出处，修订证据不支持的部分。 | 让不被支持的说法缩小范围、修正或撤掉；不能只加装饰性引用。 |
| [ALCE · EMNLP 2023](https://aclanthology.org/2023.emnlp-main.398/) | 分开测文本流畅度、答案正确性和引用质量。 | 核查“引用真正支持这句”和“关键句有没有引用”两个指标。 |
| [FActScore · EMNLP 2023](https://aclanthology.org/2023.emnlp-main.741/) | 把长文拆为原子事实，再检查可信来源是否支持。 | 一段可能同时有真有假；对关键断言单独判。原评测不替我们验证巴西业务或软件版本。 |
| [CRITIC · ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/fef126561bbf9d4467dbb8d27334b8fe-Abstract-Conference.html) | 用外部工具反馈检查并改写初稿。 | 用实际运行、可复核计算和原文作纠错信号。反馈工具也可能错，需检查版本和适用范围。 |
| [Huang 等，自我纠错 · ICLR 2024](https://openreview.net/forum?id=IkmD3fKBPQ) | 研究没有外部反馈的内在自我纠错，在所测推理任务上效果不可靠。 | “想一遍”可生成核查清单，不能替代独立证据。与 CRITIC 研究条件不同，不能硬做同条件比分。 |
| [RAGTruth · ACL 2024](https://aclanthology.org/2024.acl-long.585/) | 标注检索增强生成中的词语级幻觉。 | 即使有检索材料，也要查有没有错用、漏掉或添加了原文没有的东西。 |

## 3. 跨会话记忆与技能

| 原始来源 | 这篇做了什么 | 对 SOP 的启发和边界 |
| --- | --- | --- |
| [Zhang 等，智能体记忆综述 · ACM TOIS 2025](https://doi.org/10.1145/3748302) | 专业期刊综述，梳理外部记忆的设计、管理和评估。 | 区分写入、检索、更新及遗忘，不把“存了”当“能用”。 |
| [Lost in the Middle · TACL 2024](https://aclanthology.org/2024.tacl-1.9/) | 在受控任务中改变相关材料的位置和上下文长度。 | 长窗口不保证正确使用材料；优先给精确、短小、来源可追的证据。 |
| [Reflexion · NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html) | 把任务反馈转成文字，并在后续尝试中检索利用，不必更新模型参数。 | 可以保存“哪里失败、如何修”的可复用结论；代理自评不等于真实执行反馈。 |
| [Voyager · TMLR 2024](https://openreview.net/forum?id=ehfRiF0R3a) | 在 Minecraft 中用环境反馈、可复用技能库和迭代测试累积能力。 | 支持“把跑通的做法作为技能保存”的设计参考；模拟世界结果不证明任意真实软件都可自主学习。 |
| [LongMemEval · ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d813d324dbf0598bbdc9c8e79740ed01-Paper-Conference.pdf) | 评测跨会话提取、时间、知识更新、综合及拒答。 | 复测时混入旧版、新版与无证据问题；不以记忆条目数量衡量效果。 |
| [LoCoMo · ACL 2024](https://aclanthology.org/2024.acl-long.747/) · [LoCoMo-Plus · ACL 2026](https://aclanthology.org/2026.acl-long.1150/) | 前者评估长期对话，后者加入需要跨场景应用约束的题。 | 换问法、换场景，检查系统能否用对已确认的约束；不要拿未授权的真实私聊做训练数据。 |

## 4. 验收、模型训练与知识库落点

| 原始来源 | 这篇做了什么 | 对 SOP 的启发和边界 |
| --- | --- | --- |
| [DeepResearch Bench · ICLR 2026](https://openreview.net/pdf?id=hQ0K2Hhq7H) | 分开评价深研报告与网页检索、引文指标。 | 分项记主张支持度、重点覆盖和引用质量，不只打一个分；模型评审不替代重要结论的人或原文复核。 |
| [BrowseComp-ZH · 2025 作者预印本](https://arxiv.org/abs/2504.19314) | 为中文网页构造多步查找问题。 | 英文网页得分不能代替中文搜证，更不能代替中文提问、葡语原件场景的测试。 |
| [GAIA · ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/25ae35b5b1738d80f1f03a8713e405ec-Paper-Conference.pdf) · [SWE-bench · ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/edac78c3e300629acfe6cbe9ca88fb84-Abstract-Conference.html) | 各自提供多工具任务和真实软件问题的评测。 | 新软件、新项目用实际任务与正确输出验收，不用解说流畅度验收。公开基准不等于我们的业务。 |
| [DSPy · ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/f1cf02ce09757f57c3b93c0db83181e0-Abstract-Conference.html) | 按度量优化由多个模型调用组成的流程。 | 流程可迭代；先定义测量口径，避免拿调试题当最终成绩。 |
| [STaR · NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/639a9a172c044fbb64175b5fad42e9a5-Abstract-Conference.html) · [Toolformer · NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html) | 分别展示迭代微调与自监督训练工具调用。 | 属于模型训练路线；把文档写进 Wiki 或调用一次工具不构成这些实验。 |
| [Karpathy，LLM Wiki · 2026 设计文](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) · [PRISMA-S · Systematic Reviews 2021](https://doi.org/10.1186/s13643-020-01542-z) | 前者提出分层、索引、日志和体检；后者提供检索复查的报告指南。 | 分别借设计与记录方式；不是声称这整套 SOP 已作为系统综述或同行评议效果试验完成。 |

## 怎么把这些证据合在一起

| 决策 | 支撑链 | 本库待验证 |
| --- | --- | --- |
| 先用一手资料查缺口，再按条件继续搜 | ReAct／Search-o1／FLARE + [工具使用中文综述](https://www.aas.net.cn/cn/article/doi/10.16383/j.aas.c240793) | 用同一新主题比较一次搜和分轮搜，在同等预算下看漏了哪些关键来源。 |
| 关键结论必须回到真实证据或外部测试 | RARR／ALCE／FActScore／CRITIC／Huang 等 | 用原句只改一个日期或适用对象，测系统会不会沿用旧结论。 |
| 保留原件、版本和可检索知识，而不是塞长上下文 | ACM TOIS 综述／LongMemEval／Lost in the Middle／LLM Wiki | 用新会话对同一事项问当前、历史、无证据三个版本，检查正确引用或拒答。 |
| 能做新事才说能复用，别把基准高分当能力保证 | GAIA／SWE-bench／Voyager／DeepResearch Bench | 对软件用沙盒复跑；对研究用留出题和人工抽核；保留失败和没测的指标。 |

## 本轮检索记录

- 英文入口：ACL Anthology、ICLR／OpenReview、NeurIPS Proceedings、ACM 期刊和作者公开稿。代表查询：`agentic search external knowledge Search-o1`、`intrinsic self correction external feedback CRITIC`、`LLM agents long term memory knowledge updates LongMemEval`、`deep research benchmark citation accuracy`。
- 中文入口：《自动化学报》《软件学报》原页、公开学术索引和作者报告。代表查询：`大语言模型 工具使用 综述`、`检索增强生成 软件学报`、`通义 深度研究 智能体 原论文`。
- 去重优先正式出版的原文，预印本与正式版本不重复计数；不纳入转述博客、视频、产品宣传排行。未做引文数据库全量导出、正式风险偏倚评估或逐论文代码复现。中国与美国等不同团队成果按同一条件记录，不用国别推断方法优劣。

## 从人的学习动作到 AI 实验

| 原始来源 | 实际支持 | 不据此主张 |
| --- | --- | --- |
| [Chi 等 · Cognitive Science 1989](https://doi.org/10.1207/s15516709cog1302_1)；[Roediger 与 Karpicke · Psychological Science 2006](https://www.psychologicalscience.org/journals/psychological-science/j.1467-9280.2006.01693.x)；[Cepeda 等 · Psychological Bulletin 2006](https://doi.org/10.1037/0033-2909.132.3.354) | 人类自我解释研究、主动测试实验与间隔练习量化综述。设计上借鉴讲机制、先答后对、隔会话复测。 | 不证明 AI 会形成与人相同的记忆，也不证明这些时间间隔适合 AI。 |
| [Masters · Medical Teacher 2013](https://doi.org/10.3109/0142159X.2013.800636) | 查考流传的学习金字塔归因与记忆百分比。 | 不采纳固定百分比或方式的固定记忆率；可测输出独立成立。 |
| [Least-to-Most · ICLR 2023](https://arxiv.org/abs/2205.10625) | 特定推理任务中把复杂题拆成从易到难的子问题，并测试更难变式。 | 不证明西蒙式学习承诺，也不证明所有任务拆得越多越好。 |
| [Snell 等 · ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1b623663fd9b874366f3ce019fdfdd44-Abstract-Conference.html) | 数学推理实验证明其测试中的推理预算分配与难度有关。可借鉴“预算向难点倾斜”。 | 不是番茄法实验；不能推导研究轮次应为 25 分钟或证明本库停止规则最优。 |
| [SkillsBench v4 · 作者版本，2026](https://arxiv.org/abs/2602.12670v4) | 87 道任务、18 组模型与运行配置中，同条件对比无技能与人工整理技能，平均通过率 33.9%→50.5%；较集中的技能表现更好。 | 不代表 Dot 或 AI 自写 SOP 能获得同样增幅。 |
| [SkillLearnBench · 作者论文，2026](https://arxiv.org/abs/2604.20087) | 所测场景中，明确且可复用的流程更容易受益，外部反馈有助于迭代，单靠自反馈可能偏移。 | 不把开放式判断题假装成可以稳定自动打分的流程。 |
| [SkillEvolBench · 作者预印本，2026](https://arxiv.org/abs/2605.24117) | 区分训练案例回放和冻结技能后的新任务，后者收益不稳定；原始轨迹复用经常优于提炼后的技能。 | 保留技能卡所引用的最小原始记录；不要只读摘要或把原题做对当成迁移。 |
| [Downstream Utility · 作者预印本 v2，2026](https://arxiv.org/abs/2610.08875v2) | 在复用 SkillsBench 任务的研究中，技能收益取决于模型与运行配置。 | 同一任务集上的补充对照，不算独立新任务集复现。 |
| [Xi 等 · Science China Information Sciences 2025](https://scis.scichina.com/en/2025/121101.pdf)；[《面向大模型时代的持续学习方法论演变》·《自动化学报》2026](https://doi.org/10.16383/j.aas.c240805) | 前者用于定位智能体的组件与研究脉络，后者梳理模型持续学习与训练范式。 | 都不是本 SOP 的干预测试；尤其不能把训练型持续学习等同于工作中的外部知识库复用。 |

补查词：英文“LLM agent skills matched no skill; procedural transfer frozen deployment; self-explanation; test-time compute budgeting”，中文“大模型智能体 技能生成 跨会话记忆 学习迁移 评测；大模型 持续学习 方法论”。按“机制相关实验、相反结果、综述、设计类比”拆开看，不以来源数量定结论。实际 SOP 的增益待用新任务做同模型、同工具、同证据、同预算的配对试验。
