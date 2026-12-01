"""Exploratory follow-up. Reorder exactly five fixed RRF candidates."""
from pathlib import Path
from time import perf_counter
import sys
import numpy as np
from core import BM25, Embedder, Reader, answer_scores, avg, elapsed, fused, inputs, load_data, rank, save, session, tokenizer

def main(cache,out):
    docs,qs=load_data(cache)
    texts=[d["title"]+". "+d["text"] for d in docs]
    bm=BM25(texts)
    emb=Embedder(cache,"encoder")
    vectors=emb.encode(texts)
    reader=Reader(cache)
    model=session(cache/"reranker.onnx")
    tok=tokenizer(cache,"reranker",384)
    rows=[]
    for q in (q for q in qs if q["split"]=="test" and q["labels"]):
        query=q["q"]
        pool=fused(rank(bm.score(query)),rank(vectors@emb.encode([query])[0]))[:5]
        start=perf_counter()
        enc=tok.encode_batch([(query,texts[i]) for i in pool])
        logits=model.run(None,inputs(enc,model))[0].ravel()
        assert len(logits)==5
        best=pool[int(np.argmax(logits))]
        overhead=elapsed(start)
        pred,_=reader.read(query,docs[best]["text"])
        rows.append(dict(id=q["id"],before=pool[0]==q["gold"],after=best==q["gold"],
                         doc=docs[best]["id"],ms=overhead,**answer_scores(pred,q["labels"])))
    result=dict(n=len(rows),top1=sum(r["after"] for r in rows),before=sum(r["before"] for r in rows),
                improved=sum(not r["before"] and r["after"] for r in rows),
                lost=sum(r["before"] and not r["after"] for r in rows),
                reader_em=avg([r["em"] for r in rows]),reader_f1=avg([r["f1"] for r in rows]),
                median_overhead_ms=round(float(np.median([r["ms"] for r in rows])),3),rows=rows)
    save(out/"rerank.json",result)
    print({k:v for k,v in result.items() if k!="rows"})
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
