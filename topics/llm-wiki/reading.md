# 原典、反例与后续发展

阅读日期为 2026-12-01。以下章节名可在原页定位。“假设”是本次阅读提出的检查点。

|Karpathy 原文章节|主张复述|需要检查的假设|
|---|---|---|
|The core idea|多次询问同一组资料时，把跨文档整理结果存成可编辑、互链的页，下一次从已有结论继续。|后续问题足够重复，值得支付整理成本。|
|Architecture|原件保留证据，Wiki 页记录综合结论，操作规则说明如何维护。|维护者能访问作出结论时的原始版本。|
|Operations / Ingest|一份来源可能影响多个实体和主题；摘要之外还要更新相关旧页。|维护者能找到受影响页面，且不会抹掉异议。|
|Operations / Query|检索后给带出处的答案；有复用价值的综合分析可写回。|有办法筛掉一次性问答和错误答案。|
|Operations / Lint|定期找孤页、缺少的引用、矛盾和过期说法。|能区分机器能确定的结构错误与需要判断的语义争议。|
|Indexing and logging|索引让人找到现在的内容，日志记录何时、为何更改。|索引和内容同步更新。原作者的个人规模经验需在本库另测。|
|Optional: CLI tools / Tips and tricks|全文或混合检索、附件管理等是可选实现。|收益覆盖工具维护时间。|
|Why this works / Note|让模型承担反复的整理工作，人选择来源和问题；具体文件布局由场景决定。|原作者对维护成本的乐观判断需要在团队场景实测。|

原典评论里，karlwirth 提出写给人看的 Wiki 与智能体自身的记忆要分别决定收录范围；frankchu91 记录了引用目标已迁移以及检索命中后上下文仍被截断的情形。两者属于评论者意见或项目报告。[Karpathy 原典与评论，A；评论单独归因](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)

## 前史与后续贡献

|线索|新增做法或追问|依据及其限度|
|---|---|---|
|1945 · Bush 的 Memex|人把相关资料串成可重走、可分享的路径；Karpathy 明确提到这层关联。|[Bush，第七节，A](https://www.w3.org/History/1945/vbush/vbush7.shtml)|
|2020 · RAG|把外部检索证据接入生成模型，方便更换可检索知识。|[Lewis 等，摘要，A](https://arxiv.org/abs/2005.11401)|
|2023 · MemGPT；2024 · GraphRAG|前者管理超出上下文窗口的记忆，后者为语料整体问题预建图与社群摘要。|[MemGPT 论文，A](https://arxiv.org/abs/2310.08560)；[GraphRAG 论文，A](https://arxiv.org/abs/2404.16130)|
|2026-04 · Karpathy|提出原件、Wiki、规则三层以及摄入、查询、体检循环。|[个人使用模式，A](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)|
|rohitg00 · LLM Wiki v2|给被新事实取代的说法保留历史，标示置信度与关系类型。|[作者扩展方案，A](https://gist.github.com/rohitg00/2067ab416f7bbe447c1977edaaa681e2)；衰减参数仍需按业务验证。|
|Open Knowledge Format|约定概念文件及字段。所读规范 §3 和 §4 中，概念有 type，index.md、log.md 可以省略。|[格式规范，A](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)；互操作性与事实真伪是两个检查项目。|
|Taktile|共享来源会在外部悄悄变化。团队在回答时回到原文，并用周期性检查发现矛盾。|[工程团队实录，B](https://taktile.com/blog/llm-wiki-agent-memory)；有额外读取成本。|
|Moreira 与 Sweet|在协作模板中保留否定结果、撤回判断及修正史，论文还记录了覆盖率声明被审计纠正的案例。|[论文摘要与案例，A](https://arxiv.org/abs/2607.24759)|
|Miteski|主流解释会在持续整理中固化，提出保留少数假设和审计机制。|[设计论文，A](https://arxiv.org/abs/2604.12034)；属于待检验设计。|
|Thoughtworks|多个团队的使用经历支持小范围试点，并指出生成文档膨胀与偏离现实的风险。|[技术雷达，B](https://www.thoughtworks.com/radar/techniques/agent-maintained-knowledge-bases)；评级不代表安维的收益。|
|Kashyap 等|控制检索与阅读条件，比较预构图的复杂度。多跳证据组合有价值，过重的抽取也会浪费预算。|[工作坊论文，A](https://www.vldb.org/2026/Workshops/VLDB-Workshops-2026/Agents%2BGraphs/AgentGraph26-2.pdf)；实验针对论文的语料与任务。|

三个贯穿这些工作的缺口是来源更新后如何发现、不同工具如何读懂同一页，以及如何避免把已经形成的解释当作永久事实。
