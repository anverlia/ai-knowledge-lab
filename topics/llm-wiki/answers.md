# 首轮回填

以下是对[预先登记的问题](questions.md)的答案。状态统一区分为「原文已定位，SOP 结论待验收」和「另有本地实验」。独立闭卷评分与真人复述尚待进行，按 SOP 的正式置信度均暂列**未核实**。

|题号|回答|出处或实验|
|---|---|---|
|Q01|原始文档和来源版本单独保留；跨文档判断、关系和被取代的说法写入知识页。|[Karpathy，Architecture](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)|
|Q02|摄入后能从索引找到页并追到原文；查询给出有依据的回答；体检列出证据和待修问题。|[原典阅读笔记](reading.md)|
|Q03|找已有结论先读索引；查一条说法何时修改、为何修改时读日志。|[Karpathy，Indexing and logging](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)|
|Q04|预计会再次使用、能指到来源的比较或综合分析值得写回。一次性问题可以只答；阈值是本库约定。|[Karpathy，Query](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)|
|Q05|把原文版本或指纹与上次核读值比较，变更触发复核。|[Taktile 工程案例](https://taktile.com/blog/llm-wiki-agent-memory)；[H3/H5](experiment.md)|
|Q06|保留双方来源、适用日期和适用对象，标冲突；确认取代关系后才改为当前说法。|[v2，Supersession](https://gist.github.com/rohitg00/2067ab416f7bbe447c1977edaaa681e2)|
|Q07|只需回答一份具有效力的原件时，直接定位条款通常更清楚。此项是选型推论。|[选型矩阵](selection.md)|
|Q08|频繁复用综合结论可先读 Wiki；长尾问题和变化快的原件优先测检索，再生成带证据的答案。二者可组合。|[RAG 原论文](https://arxiv.org/abs/2005.11401)；[Taktile](https://taktile.com/blog/llm-wiki-agent-memory)|
|Q09|全局主题及关系问题可以试 GraphRAG；连续任务的进度或偏好可存入限定作用域的记忆。|[GraphRAG](https://arxiv.org/abs/2404.16130)；[MemGPT](https://arxiv.org/abs/2310.08560)|
|Q10|约定相对链接、类型和版本语义，并用同一份操作规则维护。OKF 的概念类型字段有明确定义。|[OKF §3–4](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)|
|Q11|页数本身不足以判断。要同时控制重复页面、排序、题型与权限，再比较。|[本实验 H4 的混杂因素](experiment.md)|
|Q12|预先固定真实问题、时间窗和评分口径，对比基线与试点每周的带出处查找耗时、错误数、过期数、修复时间。|[四周验收设计](teaching.md)；业务效果尚待测量。|
