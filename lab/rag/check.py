"""Cross-check the published counts and optionally compare two runs, ignoring timings."""
import json
from pathlib import Path
import sys

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def non_timing(obj):
    if isinstance(obj,list):
        return [non_timing(v) for v in obj]
    if isinstance(obj,dict):
        return {k:non_timing(v) for k,v in obj.items() if not (k=="ms" or k.endswith("_ms") or k=="runtime")}
    return obj

def main(folder,other=None):
    s=read(folder/"summary.json")
    qs=read(folder/"questions.json")
    gold=[r for r in qs if r["answerable"] and r["split"]=="test"]
    assert len({r["id"] for r in qs})==len(qs)
    assert not ({r["gold"] for r in qs if r["split"]=="cal"} & {r["gold"] for r in qs if r["split"]=="test"})
    for method in ("bm","dense","rrf"):
        for k in (1,5):
            assert sum(r[method]<=k for r in gold)==s["metrics"][method]["top"+str(k)]
    gen=read(folder/"generation.json")
    assert len({(r["id"],r["route"]) for r in gen})==len(gen)
    for label,g in s["generation"].items():
        rows=[r for r in gen if (r["answerable"] and r["route"]==label)
              or (not r["answerable"] and label=="unanswerable_gold")]
        assert len(rows)==g["n"] and sum(r["refused"] for r in rows)==g["refused"]
    rr=read(folder/"rerank.json")
    assert rr["before"]==s["metrics"]["rrf"]["top1"]
    assert rr["before"]+rr["improved"]-rr["lost"]==rr["top1"]
    cond=read(folder/"conditions.json")
    assert sum(r["correct"] for r in cond["rows"])==cond["right"]
    store=read(folder/"storage.json")
    assert store["exact_source_hit5"]==s["metrics"]["dense"]["top5"]
    if other:
        for path in folder.glob("*.json"):
            assert non_timing(read(path))==non_timing(read(other/path.name)),path.name
    print("Verified score counts, partition isolation and available run comparisons.")
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
