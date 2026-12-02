# Anverlia AI 学习知识库

**本库第一入口：[AI 学习与深度研究 SOP（必读）](ai-learning-sop.md)。** 先尽快交能用的初版，再按证据深研、换题验证，并把结果按 LLM Wiki 写回本仓库对应专题。想看依据，打开[中英文论文证据表](ai-learning-evidence.md)。[人类学习方法](learning-sop.md)仅作参考。

把每个主题当成一门独立的课。首次进入时，从下面选一个专题；不需要按仓库文件名到处找。

| 专题 | 学什么 |
| --- | --- |
| [LLM Wiki](topics/llm-wiki/README.md) | 怎样把原始资料积累成可查询、可纠错、可复用的知识库。 |
| [RAG：检索增强生成](topics/rag/README.md) | 怎样把检索到的证据交给模型，并判断答案是否可靠。 |
| [AI Agent](topics/ai-agent/README.md) | 什么时候需要模型根据工具反馈选下一步，如何设置边界和验收。 |
| [MCP](topics/mcp/README.md) | 工具、资料与提示如何接入 Agent，如何处理版本和权限。 |
| [Agent Skills](topics/agent-skills/README.md) | 怎么把做法封装成技能，在哪些宿主和任务上验证收益。 |
| [向量检索与向量数据库](topics/vector-search/README.md) | 怎样表示、查找和管理向量；语义相似为什么不等于证据正确。 |
| [巴西电子发票成品选型](topics/brazil-fiscal-invoicing/README.md) | 怎样区分聊天直接开具、规则自动化和纯 API，选择 NF-e 与 NFS-e。 |

如果是第一次学，建议按 **LLM Wiki → RAG → 向量检索**。也可以直接跳到自己关心的专题。

- [专题索引](index.md)：按问题找答案。
- [实验与原始记录](lab/README.md)：查脚本、数据和复跑说明。
- [维护规则](AGENTS.md) · [新专题模板](templates/topic.md) · [更新日志](log.md)。

研究笔记与公司业务知识库分开。专题有关联就用链接，共用原始实验不复制；本地实验结果不等于公司业务已经验证。
