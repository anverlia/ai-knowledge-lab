"""Exploratory storage, approximate retrieval and chunk-size controls, all local."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import sqlite3
import sys

import faiss
import numpy as np
import sqlite_vec

from core import Embedder, avg, elapsed, load_data, rank, save

def connect(path):
    db=sqlite3.connect(str(path))
    db.enable_load_extension(True)
    sqlite_vec.load(db)
    db.enable_load_extension(False)
    return db

def lifecycle(v):
    with TemporaryDirectory() as folder:
        path=Path(folder)/"sandbox.sqlite"
        db=connect(path)
        db.execute("CREATE VIRTUAL TABLE chunks USING vec0(embedding float[384] distance_metric=cosine, tenant text, current_flag integer)")
        def add(row, vec, tenant):
            db.execute("INSERT INTO chunks(rowid,embedding,tenant,current_flag) VALUES(?,?,?,1)",
                       (row,vec.astype("<f4").tobytes(),tenant))
        with db:
            add(101,v[0],"A")
            add(201,v[0],"B")
            add(102,v[1],"A")
        db.close()
        db=connect(path)
        def search():
            return [r[0] for r in db.execute("SELECT rowid FROM chunks WHERE embedding MATCH ? AND k=3 AND tenant='A' AND current_flag=1 ORDER BY distance",
                                             (v[0].astype("<f4").tobytes(),))]
        persisted=search()
        assert persisted[0]==101 and 201 not in persisted
        try:
            with db:
                db.execute("UPDATE chunks SET current_flag=0 WHERE rowid=101")
                add(103,v[0],"A")
                raise RuntimeError("simulation: write interrupted")
        except RuntimeError:
            pass
        rollback=search()
        with db:
            db.execute("UPDATE chunks SET current_flag=0 WHERE rowid=101")
            add(103,v[0],"A")
        new=search()
        with db:
            db.execute("DELETE FROM chunks WHERE rowid=103")
        after_delete=search()
        db.close()
        assert rollback==persisted and new[0]==103 and 101 not in new and after_delete==[102]
        return dict(reopened=persisted,rolled_back=rollback,revised=new,withdrawn=after_delete)

def main(cache,out):
    docs,qs=load_data(cache)
    questions=[q for q in qs if q["split"]=="test" and q["labels"]]
    enc=Embedder(cache,"encoder")
    vectors=enc.encode([d["title"]+". "+d["text"] for d in docs])
    # Match the primary benchmark's single-query quantized inference batches.
    queries=np.vstack([enc.encode([q["q"]])[0] for q in questions]).astype("float32")
    faiss.omp_set_num_threads(1)
    exact=faiss.IndexFlatIP(vectors.shape[1])
    exact.add(vectors)
    _,expected=exact.search(queries,5)
    hnsw=faiss.IndexHNSWFlat(vectors.shape[1],8,faiss.METRIC_INNER_PRODUCT)
    hnsw.hnsw.efConstruction=40
    hnsw.add(vectors)
    ann=[]
    for ef in (8,32,64):
        hnsw.hnsw.efSearch=ef
        start=perf_counter()
        _,found=hnsw.search(queries,5)
        ann.append(dict(ef=ef,batch_ms=elapsed(start),neighbor_recall5=avg(
            [len(set(a)&set(b))/5 for a,b in zip(expected,found)]),
            source_hit5=sum(q["gold"] in a for q,a in zip(questions,found))))
    texts,parents=[],[]
    for i,d in enumerate(docs):
        words=d["text"].split()
        for start in range(0,len(words),60):
            texts.append(d["title"]+". "+" ".join(words[start:start+80]))
            parents.append(i)
            if start+80>=len(words):
                break
    short=enc.encode(texts)
    ranks=[]
    for query,q in zip(queries,questions):
        # Maximum child score per parent; recover source-paragraph rank.
        scores=np.full(len(docs),-np.inf)
        np.maximum.at(scores,parents,short@query)
        ranks.append(rank(scores).index(q["gold"])+1)
    result=dict(n=len(docs),questions=len(questions),dimension=vectors.shape[1],faiss=faiss.__version__,
        exact_source_hit5=sum(q["gold"] in a for q,a in zip(questions,expected)),hnsw=ann,
        chunk={"window_words":80,"overlap_words":20,"segments":len(parents),"source_hit1":sum(r==1 for r in ranks),
               "source_hit5":sum(r<=5 for r in ranks),"vectors_bytes":short.nbytes},
        sqlite_version=sqlite3.sqlite_version,sqlite_vec="0.1.6",sqlite_vec_lifecycle=lifecycle(vectors))
    save(out/"storage.json",result)
    print(result)

if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
