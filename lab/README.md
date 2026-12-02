# 实验与原始记录

这里保留脚本、题目、测量结果和复跑约定。先读专题页理解结论，再来这里核对一个具体数字或失败例子。

| 实验 | 知识页 | 原始记录 |
| --- | --- | --- |
| LLM Wiki：摄入、查询、体检、更新 | [实验报告](../topics/llm-wiki/experiment.md) | [脚本](run.mjs) · [题集](cases.json) · [测量结果](results.json) |
| RAG：检索、重排、生成与拒答；同批实验也观察向量系统 | [RAG 实验报告](../topics/rag/experiment.md) · [向量证据入口](../topics/vector-search/sources.md) | [复跑说明](rag/README.md) · [设计](rag/protocol.md) · [原始摘要](rag/results/summary.json) |

| LLM Wiki：版本、冲突与来源回归 | [重学记录](../topics/llm-wiki/relearn.md) | [实验协议](wiki-relearn/protocol.md) · [运行结果](wiki-relearn/results.json) |
| RAG：筛选时机、上下文和拒答诊断 | [重学记录](../topics/rag/relearn.md) | [复跑说明](rag/README.md#2026-12-02-合成诊断) · [运行结果](rag/relearn-result.json) |

| AI Agent：观察、路由与终止 | [AI Agent 专题](../topics/ai-agent/README.md) | [复跑说明](ai-agent/README.md) · [逐题结果](ai-agent/results.json) |

上述实验均是本地研究记录，不是安维线上业务的效果报告。更换模型、语料或环境时，另记版本，不覆盖旧结果。

[三个专题的 SOP 补测](sop-retest/README.md)：独立作答、开卷新题与跨会话复测的证据和限制。

- [MCP 版本、能力与结果决策回归](mcp/README.md)
- [Agent Skills 发现、依赖与停机沙盒](agent-skills/README.md)

- [巴西现成开票：合成案例文档对照](brazil-fiscal-invoicing-cases.md)：公开产品证据对照，非实发。
