"""Generative QA, bilingual retrieval and explicit policy controls."""
from collections import defaultdict
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from core import BM25, Embedder, answer_scores, avg, elapsed, fused, hashkey, norm, rank, save, session, tokenizer

class Generator:
    def __init__(self, cache):
        self.tok=tokenizer(cache,"gen",512,"<pad>",0)
        self.enc=session(cache/"gen-encoder.onnx")
        self.dec=session(cache/"gen-decoder.onnx")
    def answer(self, question, passage):
        prompt=("Answer the question using only the context. Respond with a short answer. "
                "If the context does not answer the question, reply unknown.\nQuestion: "
                +question+"\nContext: "+passage+"\nAnswer:")
        encoding=self.tok.encode(prompt)
        ids=np.array([encoding.ids],dtype=np.int64)
        mask=np.array([encoding.attention_mask],dtype=np.int64)
        hidden=self.enc.run(None,{"input_ids":ids,"attention_mask":mask})[0]
        output=[0]
        for _ in range(32):
            data={"input_ids":np.array([output],dtype=np.int64),"encoder_attention_mask":mask,
                  "encoder_hidden_states":hidden}
            logits=self.dec.run(["logits"],data)[0]
            token=int(np.argmax(logits[0,-1]))
            if token==1:
                break
            output.append(token)
        return self.tok.decode(output[1:],skip_special_tokens=True).strip()

def generate_pilot(cache,out,pilots,docs):
    gen=Generator(cache)
    groups=defaultdict(list)
    for q,selected in pilots:
        groups[(docs[q["gold"]]["title"],bool(q["labels"]))].append((q,selected))
    rows=[]
    for (topic,answerable),items in sorted(groups.items()):
        batch=sorted(items,key=lambda x:hashkey(x[0]["id"]))[:3 if answerable else 2]
        for q,selected in batch:
            routes={"gold":q["gold"]}
            if answerable:
                routes.update(rrf=selected,empty=None)
            for name,index in routes.items():
                start=perf_counter()
                answer=gen.answer(q["q"],"" if index is None else docs[index]["text"])
                refused=norm(answer) in ("", "unknown","unanswerable","not enough information","cannot be answered")
                metrics=answer_scores("" if refused else answer,q["labels"])
                rows.append(dict(id=q["id"],topic=topic,answerable=answerable,route=name,
                                 doc=None if index is None else docs[index]["id"],
                                 prediction=answer,refused=refused,ms=elapsed(start),**metrics))
    save(out/"generation.json",rows)
    result={}
    for answerable,route,key in [(True,"gold","gold"),(True,"rrf","rrf"),(True,"empty","empty"),
                                 (False,"gold","unanswerable_gold")]:
        part=[r for r in rows if r["answerable"]==answerable and r["route"]==route]
        result[key]=dict(n=len(part),em=avg([r["em"] for r in part]),f1=avg([r["f1"] for r in part]),
                         refused=sum(r["refused"] for r in part))
    return result

def language_and_access(cache,out):
    cases=json.loads(Path(__file__).with_name("multilingual-cases.json").read_text(encoding="utf-8"))
    texts=[x[0]+" "+x[1] for x in cases]
    bm=BM25(texts)
    model=Embedder(cache,"multi")
    mat=model.encode(["passage: "+t for t in texts])
    rows=[]
    for num,(code,_,zh,pt) in enumerate(cases):
        for kind,q in [("id",code),("zh_pt",zh),("pt_pt",pt)]:
            left=rank(bm.score(q))
            right=rank(mat@model.encode(["query: "+q])[0])
            # No token match is a lexical abstention, not a correct first document by tie.
            has_match=float(max(bm.score(q)))>0
            mix=fused(left,right) if has_match else right
            rows.append(dict(gold=code,kind=kind,lexical_hit=has_match and left[0]==num,
                             dense_hit=right[0]==num,hybrid_hit=mix[0]==num))
    # Four fictional governance fixtures. Only allow eligible items to compete for top-k.
    fixtures=[]
    for excluded,meta in [("expired",("A","retired",1)),("other_tenant",("B","live",1)),
                          ("future",("A","live",30)),("withdrawn",("A","withdrawn",1))]:
        q="minimum lead time book meeting room LAB-102"
        meta_rows=[meta,("A","live",1),("A","live",1)]
        docs=[q,"LAB-102 Meeting rooms must be booked two days ahead.","Return library books after fifteen days."]
        order=rank(BM25(docs).score(q))
        eligible={i for i,(tenant,state,day) in enumerate(meta_rows)
                  if tenant=="A" and state=="live" and day<=10}
        pre=next((i for i in order if i in eligible),None)
        post=next((i for i in order[:1] if i in eligible),None)
        assert pre==1 and post is None and order[0]==0
        fixtures.append(dict(case=excluded,raw_top=order[0],prefilter=pre,postfilter=post))
    save(out/"controls.json",{"language":rows,"governance":fixtures})
    return {kind:{field:sum(r[field] for r in rows if r["kind"]==kind)
                  for field in ("lexical_hit","dense_hit","hybrid_hit")}
            for kind in ("id","zh_pt","pt_pt")}
