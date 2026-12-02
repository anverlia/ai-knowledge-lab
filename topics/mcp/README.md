# MCP：工具和数据怎么接进 Agent

核对：2026-12-02。MCP（Model Context Protocol）是协议，不是文件。产品里的 `mcp.json` 只是连接配置，运行程序是客户端或服务器。**Host** 是 AI 应用，Host 里的 **Client** 与 **Server** 通信；Server 可提供只读资料、工具或模板，不等于获得用户权限。[官方规范](https://modelcontextprotocol.io/specification/2026-07-28)

| 对象 | 怎么理解 | 例子 |
| --- | --- | --- |
| Resource | 有 URI 的资料，可发现或读取，不必通过工具执行 | 预约设施的开放时间文档 |
| Tool | 有参数结构的操作，调用后另查结果 | 按大厅名称查开放时段 |
| Prompt | 服务器提供的可发现提示模板，取用不等于运行 | 带地点参数的问答模板 |

[官方工具](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) · [资源](https://modelcontextprotocol.io/specification/2026-07-28/server/resources) · [提示](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts)

## 版本是最容易踩的坑

- **2025-11-25：** 先 `initialize` 交换版本、能力与实现资料，再发 `notifications/initialized`。HTTP 还要遵循该版版本头和传输规则。[旧版生命周期](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle)
- **2026-07-28：** 核心不再做初始化握手，每个请求带版本与客户端元数据；HTTP 另有相应请求头。服务器支持 `server/discover`，客户端可先发现，也可直接用已知且支持的版本。核心无协议会话，不代表后端预约业务没有状态。[兼容矩阵](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) · [新版变更](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- **不能见报错就退回旧版。** 双时代 stdio 兼容客户端遇到明确现代版本错误会检视双方支持的现代版本，不把这种错误误读成旧握手提示。非现代错误或超时才按该传输的兼容规则判断是否走旧版；HTTP 另有绑定规则。不支持则说明限制。[stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio) · [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)
- **能发现、能解析、被授权、执行结束是不同的事。** 只在宿主和服务端授权范围内行动；工具列表和输入结构不授权。新协议按结果的 `resultType` 处理；索取补充输入不是完成，最终结果也要检查 `isError`。旧响应的兼容解释不能用来放行现代响应缺字段。[处理结果的规范](https://modelcontextprotocol.io/specification/2026-07-28/basic)
- MCP 能用可选 [Skills 扩展（Beta）](https://skills.extensions.modelcontextprotocol.io/specification/beta/skills)发布符合规格的技能包，双方支持才用。**协议说怎么运，Skill 说如何做**；可以各自独立使用。[Agent Skills 专题](../agent-skills/README.md)

## 反例和实测

只有一个稳定的后端和单一应用时，直接 API 可能更简单。需跨多个宿主或服务复用同一接口，才有统一协议的收益。这是选型判断，不是速度实测。用离线教材基线复核了 11 例：把「列出的工具」近似当成成功的基线为 **5/11**；版本、能力、授权和结果四层都有判断的规则为 **11/11**。它是合成规则回归，不是跑通了真实 SDK 或完整网络协议。[实验与限制](../../lab/mcp/README.md) · [实际输出](../../lab/mcp/results.json)

**复查触发：** 宿主或服务端换版、HTTP 和 stdio 移植、启用新扩展或权限变更后，先核相应规范，再做只读小样验收。不要拿旧样例的成功当新部署合格。

[闭卷诊断与跨会话记录](../../lab/mcp-skills-validation.md)
