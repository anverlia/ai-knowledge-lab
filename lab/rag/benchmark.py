"""Run offline after prepare.py. Usage: python benchmark.py CACHE OUTPUT_DIR"""
from collections import defaultdict
from pathlib import Path
from time import perf_counter
import argparse
import json
import platform
import sys

import numpy as np
import onnxruntime as ort
import tokenizers

from core import BM25, Embedder, Reader, answer_scores, avg, elapsed, fused, hashkey, load_data, rank, save
from prepare import digest

def retrieval_metrics(ranks):
    return {"n":len(ranks), "top1":sum(i==1 for i in ranks), "top5":sum(i<=5 for i in ranks),
            "mrr10":avg([1/i if i<=10 else 0 for i in ranks])}

def boot_delta(rows, key):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["topic"]].append(int(r["rrf"]<=5)-int(r[key]<=5))
    rng = np.random.default_rng(20261201)
    samples = sum(rng.choice(v, size=(3000,len(v))).sum(axis=1) for v in grouped.values())/len(rows)
    return {"delta":avg([n for v in grouped.values() for n in v]),
            "ci95":[round(float(x),6) for x in np.quantile(samples,[.025,.975])]}

def qa_mean(rows, key):
    return {metric:avg([r[key][metric] for r in rows]) for metric in ("em","f1")}

def abstention(rows, threshold):
    yes = [r for r in rows if r["answerable"]]
    no = [r for r in rows if not r["answerable"]]
    refused = sum(r["margin"]<threshold for r in yes)
    invented = sum(r["margin"]>=threshold for r in no)
    return {"answerable":len(yes),"unanswerable":len(no),"false_refusals":refused,
            "false_answers":invented,"balanced_error":(refused/len(yes)+invented/len(no))/2,
            "overall_em":avg([r["oracle"]["em"] if r["margin"]>=threshold else int(not r["answerable"]) for r in rows])}

def main(cache, out):
    from extra import generate_pilot, language_and_access
    lock=json.loads(Path(__file__).with_name("inputs.sha256.json").read_text())
    for filename, checksum in lock.items():
        if digest(cache/filename)!=checksum:
            raise ValueError("Unexpected input: "+filename)
    out.mkdir(parents=True,exist_ok=True)
    docs, qs=load_data(cache)
    texts=[d["title"]+". "+d["text"] for d in docs]
    start=perf_counter()
    bm=BM25(texts)
    time_bm=elapsed(start)
    emb=Embedder(cache,"encoder")
    start=perf_counter()
    matrix=emb.encode(texts)
    time_dense=elapsed(start)
    reader=Reader(cache)
    records=[]
    pilots=[]
    for q in qs:
        answerable=bool(q["labels"])
        doc=docs[q["gold"]]
        start=perf_counter()
        answer,margin=reader.read(q["q"],doc["text"])
        row=dict(id=q["id"],topic=doc["title"],gold=doc["id"],split=q["split"],answerable=answerable,
                 oracle=answer_scores(answer,q["labels"]),margin=margin,oracle_ms=elapsed(start))
        if answerable and q["split"]=="test":
            start=perf_counter()
            order_bm=rank(bm.score(q["q"]))
            t1=elapsed(start)
            start=perf_counter()
            query_vec=emb.encode([q["q"]])[0]
            order_dense=rank(matrix@query_vec)
            t2=elapsed(start)
            start=perf_counter()
            order_mix=fused(order_bm,order_dense)
            t3=elapsed(start)
            selected=order_mix[0]
            start=perf_counter()
            pred,_=reader.read(q["q"],docs[selected]["text"])
            row.update(bm=order_bm.index(q["gold"])+1,dense=order_dense.index(q["gold"])+1,
                       rrf=order_mix.index(q["gold"])+1,chosen=docs[selected]["id"],
                       selected=answer_scores(pred,q["labels"]),selected_ms=elapsed(start),
                       bm_ms=t1,dense_ms=t2,fusion_only_ms=t3)
            pilots.append((q,selected))
        elif not answerable and q["split"]=="test":
            pilots.append((q,q["gold"]))
        records.append(row)
    test=[r for r in records if r["split"]=="test"]
    yes=[r for r in test if r["answerable"]]
    cal=[r for r in records if r["split"]=="cal"]
    candidates=sorted({r["margin"] for r in cal})+[max(r["margin"] for r in cal)+.000001]
    threshold=min(candidates,key=lambda t: (abstention(cal,t)["balanced_error"],t))
    scores={name:retrieval_metrics([r[name] for r in yes]) for name in ("bm","dense","rrf")}
    cross={"bm_only":sum(r["bm"]<=5<r["dense"] for r in yes),
           "dense_only":sum(r["dense"]<=5<r["bm"] for r in yes),
           "both":sum(max(r["dense"],r["bm"])<=5 for r in yes),
           "neither":sum(min(r["dense"],r["bm"])>5 for r in yes)}
    summary=dict(documents=len(docs), topics=len(set(d["title"] for d in docs)),cal_n=len(cal),test_n=len(test),
        metrics=scores,exclusive_at5=cross,rrf_minus_at5={k:boot_delta(yes,k) for k in ("bm","dense")},
        reader={"oracle":qa_mean(yes,"oracle"),"rrf_top1":qa_mean(yes,"selected"),
                "correct_doc_wrong_exact":sum(r["rrf"]==1 and not r["selected"]["em"] for r in yes),
                "correct_doc_n":sum(r["rrf"]==1 for r in yes)},
        refusal={"threshold":threshold,"cal":abstention(cal,threshold),"test":abstention(test,threshold),
                 "forced_test":abstention(test,-float("inf"))},
        runtime={"platform":platform.platform(),"python":sys.version.split()[0],"numpy":np.__version__,
                 "onnxruntime":ort.__version__,"tokenizers":tokenizers.__version__,"index_bm_ms":time_bm,
                 "index_vector_ms":time_dense,"vectors_bytes":matrix.nbytes,
                 "median_ms":{k:round(float(np.median([r[k] for r in yes])),3)
                              for k in ("bm_ms","dense_ms","fusion_only_ms","selected_ms")}})
    save(out/"questions.json",records)
    save(out/"summary.json",summary)
    print("Public retrieval and reader complete",flush=True)
    summary["generation"]=generate_pilot(cache,out,pilots,docs)
    print("Generation complete",flush=True)
    summary["multilingual"]=language_and_access(cache,out)
    save(out/"summary.json",summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("cache",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    main(args.cache,args.output)
