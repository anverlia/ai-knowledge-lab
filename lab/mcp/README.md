# MCP 决策回归（只读合成）

运行 `node lab/mcp/decision-regression.mjs`。固定 11 个案例与预期，在同样输入下比较简化教材基线和明确区分版本、扩展、授权及结果状态的决策规则。外部工具没有被实际调用。需要检查一个关键反例：现代客户端收到已识别的现代错误时不会仅因为服务也提到旧版，就启动旧握手。脚本模型仅覆盖简化的 stdio 路由与结果状态，不做网络、OAuth、SDK 或规范一致性认证。执行两遍的结果一致。[逐项结果](results.json) · [专题](../../topics/mcp/README.md)

[闭卷诊断与跨会话记录](../mcp-skills-validation.md)
