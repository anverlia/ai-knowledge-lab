# 向量专题的来源与实验

| 核对什么 | 依据 |
| --- | --- |
| 双编码器、查询与文档向量 | [DPR 论文](https://arxiv.org/abs/2004.04906) · [已有读书笔记](../rag/reading.md) |
| 归一化、内积和距离 | [FAISS 官方说明](https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances) |
| 近似近邻索引 | [HNSW 论文](https://arxiv.org/abs/1603.09320) · [近似索引和换版原始记录](../../lab/rag/results/storage.json) |
| 多语模型的输入约定 | [多语 E5 模型卡](https://huggingface.co/intfloat/multilingual-e5-small) · [输入版本和校验](../../lab/rag/inputs.sha256.json) |
| 稀疏、稠密、融合与重排 | [原实验报告](../rag/experiment.md) · [评测口径](../../lab/rag/protocol.md) · [原始对照](../../lab/rag/results/summary.json) |
| 过滤与版本 | [pgvector 过滤说明](https://github.com/pgvector/pgvector#filtering) · [受控反例](../../lab/rag/results/controls.json) |

原报告保留不动，因为一次实验同时提供多个专题的证据。这里的链接不表示每个结论都已独立复核。
