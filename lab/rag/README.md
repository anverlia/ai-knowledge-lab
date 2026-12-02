# 复跑 RAG 实验

2026-12-01 的参考环境为 Windows 11 x64、Python 3.12.16、CPU ONNX Runtime。建议使用支持 AVX2 的 x86-64 环境。第一次下载数据与模型需要联网，之后的推理和评分均在本地。模型和语料缓存不在研究库中。

在本目录用独立 Python 环境执行下面的命令。Windows 和类 Unix 指令中的 Python 均指该环境的解释器。选择一个新的输出目录，保留仓库自带的 results 作为对照。

```text
python -m pip install -r requirements.txt
python prepare.py cache
python benchmark.py cache run-1
python storage.py cache run-1
python conditions.py cache run-1
python rerank.py cache run-1
python check.py run-1 results
```

首次执行 prepare.py 从发行者或具名 ONNX 转换仓库下载固定修订，逐文件比对 [SHA-256](inputs.sha256.json)。版本不同可能改变排名、量化舍入、拒答边界或耗时。处理器使用 CPUExecutionProvider，模型图内四线程；用于本机对照的主运行限制 OpenBLAS 为一线程。check.py 核对题目分区、计数、对照组及两次运行的非计时字段；跨平台差异应保留和调查。

|文件|用途|
|---|---|
|[protocol.md](protocol.md)|取样规则、分数和主比较。重排、短切块、近似索引、条件反转为探索性补充。|
|[core.py](core.py)、[benchmark.py](benchmark.py)|题集切分、BM25、池化、精确搜索、融合与抽取答案。默认按段落编号打破并列。|
|[extra.py](extra.py)、[conditions.py](conditions.py)|FLAN 贪心生成（最多 32 个输出标记）、空上下文、无答案与条件交换。|
|[storage.py](storage.py)、[rerank.py](rerank.py)|临时数据库生命周期、近似与精确对照、切块、交叉编码器重排。|
|[results/questions.json](results/questions.json)|每题的 SQuAD ID、标准段、分区、排名、抽取分数、置信边界和查询耗时。|
|[results/generation.json](results/generation.json)|生成结果及预设拒答判断。prediction 是评测对象的原始输出，可能错误。|
|[results/controls.json](results/controls.json)、[results/conditions.json](results/conditions.json)|中葡及过滤对照、条件忠实度。|
|[results/storage.json](results/storage.json)、[results/rerank.json](results/rerank.json)、[results/summary.json](results/summary.json)|各部分计数、参数、内存与耗时。|

**数据与模型来源。** 公开问答来自 Rajpurkar 等维护的 SQuAD 2.0 dev，原数据采用 CC BY-SA 4.0，段落源自相应英文 Wikipedia 文章；用题目 ID、标题、从零开始的段落号可回查。原始数据没有重新打包。自造 12 条葡语规则与反事实不含公司资料。[SQuAD 下载与授权](https://rajpurkar.github.io/SQuAD-explorer/) · [SQuAD 2.0 论文](https://arxiv.org/abs/1806.03822)

英文向量使用 all-MiniLM-L6-v2；多语使用 multilingual-e5-small；抽取使用 distilbert-base-cased-distilled-squad；生成使用 FLAN-T5-small；重排使用 ms-marco-MiniLM-L6-v2。具体转换仓库、固定修订和文件记录在 [prepare.py](prepare.py)。这几个模型的训练语料与公开题可能重叠，因此这里只报告在这组材料上的系统行为。[英文向量](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) · [多语向量](https://huggingface.co/intfloat/multilingual-e5-small) · [抽取](https://huggingface.co/distilbert/distilbert-base-cased-distilled-squad) · [生成](https://huggingface.co/google/flan-t5-small) · [重排](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2)

## 2026-12-02 合成诊断

下面是独立小实验，不依赖上面的模型或数据缓存。用 Python 3 标准库运行 `python relearn-diagnostic.py`，可和[存档输出](relearn-result.json)逐项比较；[固定题集](relearn-fixture.json)和[重学文档](../../topics/rag/relearn.md)说明这些题的口径和限制。
