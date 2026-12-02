# AI Agent：证据、反证与边界

核对日期：2026-12-02。以下区分同行评议实验、综述、预印本和工程经验；没有把任何单项成绩当成 Anverlia 的效果。

| 一手原文、定位 | 能支持什么 | 不支持什么 |
| --- | --- | --- |
| [Yao 等，ReAct，ICLR 2023，§4 表 3–4](https://arxiv.org/pdf/2210.03629) | 用外部观察和动作交替修正计划。ALFWorld 中作者报告 ReAct 六种提示平均成功 57%，最佳 71%，Act 最佳 45%；WebShop 成功率为 40.0% 对 30.1%。应分辨平均与最佳。 | 测的是特定交互环境、模型、工具和提示；最佳提示的数字不能当通用成功率。 |
| [Liu 等，AgentBench，ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html) | 用八个不同环境评估决策与长程交互。提示、工具和任务分布都应进入验收设计。 | 不按排行榜反推企业任务能否托管，也不复刻其全部环境。 |
| [Lu 等，ToolSandbox，Findings NAACL 2025，评测章节](https://aclanthology.org/2025.findings-naacl.65/) | 测有状态工具间的先后依赖，检查中途必要里程碑和最终结果；信息不足和规范化是难点。 | 合成对话与模拟用户不等于真的组织流程。 |
| [Yao 等，τ-bench，作者稿，§3、§5](https://arxiv.org/html/2406.12045) | 以最终数据状态及必要输出验收；pass^k 区分“同一件事持续做对”与“试好几次终于对一次”。作者也明确指出最终值正确不保证过程遵守政策。 | 不只看完成话术或数据库结果；原论文的模型成绩非当前版本承诺。 |
| [Kapoor 等，AI Agents That Matter，作者预印本，§2–4](https://arxiv.org/pdf/2407.01502) | 反证：只比准确率会让不必要的复杂系统显得更好；应对比简单基线、真实成本和封存测试题。 | 工具调用数只是成本代理，不等于实测金额和延迟。 |
| [Cemri 等，MAST，NeurIPS 2025 数据与基准](https://papers.nips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) | 多 Agent 的失败包括系统设计、协调错位、验收与终止。分派后仍需要一个明确的负责人验证交接和最终状态。 | 分类不是随机对照，不证明多 Agent 总比单 Agent 差。 |
| [Xi 等，Science China Information Sciences 2025，构建框架综述](https://scis.scichina.com/en/2025/121101.pdf) · [《中国科学：信息科学》中文介绍](https://www.sciengine.com/cfs/files/pdfs/view/1674-7267/2EB34D087890487794AF45A07F251765.pdf) | 国内研究团队的框架综述用来区分感知、推理、行动与社会交互；中文期刊介绍帮助术语对照。 | 中文介绍不是第二个独立实验；综述不是效果证明。 |
| [Anthropic，Building effective agents，§1–2、§4](https://www.anthropic.com/research/building-effective-agents) | 定义预设工作流与模型动态控制的差别，建议先做简单方案再增加自治。 | 第一方工程建议，不是对任意任务的随机对照。 |

**验收优先级：** 对每个候选方案先锁定任务、工具权限、测试范围和总预算，登记正确终态与禁止动作。用未见实例比较固定流程与单 Agent；如果加多 Agent，再做同预算消融。记录每步证据及异常原因，但不泄露敏感内容。通过演示只是 V3 或以下，独立复核、跨会话和业务试点需要另外测。

检索入口：英文 `ReAct benchmark decision making ablation`、`stateful tool use pass^k failure taxonomy`、`agent cost held-out baseline`；中文「大语言模型智能体 构建框架 《中国科学：信息科学》」「智能体 工具调用 状态 验收」。
