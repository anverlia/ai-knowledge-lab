"""Common deterministic evaluation primitives, no hosted inference."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import json
import math
import re
import string

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

TITLES = ["Computational_complexity_theory", "Sky_(United_Kingdom)", "Packet_switching",
          "Rhine", "Prime_number", "Geology", "Construction", "University_of_Chicago"]

def hashkey(s):
    return sha256(s.encode()).digest()

def load_data(cache):
    source = json.loads((cache / "dev-v2.0.json").read_text(encoding="utf-8"))["data"]
    docs, rows = [], []
    for article in sorted((a for a in source if a["title"] in TITLES), key=lambda a: a["title"]):
        groups = {}
        paragraphs = article["paragraphs"]
        ids = [article["title"] + "/" + str(i) for i in range(len(paragraphs))]
        calibration = set(sorted(ids, key=hashkey)[::4])
        for doc_id, p in zip(ids, paragraphs):
            index = len(docs)
            docs.append({"id": doc_id, "title": article["title"].replace("_", " "), "text": p["context"]})
            for q in p["qas"]:
                split = "cal" if doc_id in calibration else "test"
                labels = [a["text"] for a in q["answers"]]
                groups.setdefault((split, bool(labels)), []).append(dict(
                    id=q["id"], q=q["question"], gold=index, labels=labels, split=split))
        for (split, answerable), values in groups.items():
            limit = 4 if split == "cal" else (12 if answerable else 6)
            rows.extend(sorted(values, key=lambda x: hashkey(x["id"]))[:limit])
    assert len({d["title"] for d in docs}) == len(TITLES)
    return docs, rows

def session(path):
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 4
    opt.inter_op_num_threads = 1
    return ort.InferenceSession(str(path), sess_options=opt, providers=["CPUExecutionProvider"])

def tokenizer(cache, name, maximum, pad="[PAD]", pad_id=0):
    tok = Tokenizer.from_file(str(cache / (name + ".json")))
    tok.enable_truncation(max_length=maximum)
    tok.enable_padding(pad_token=pad, pad_id=pad_id)
    return tok

def inputs(encs, model):
    attrs = {"input_ids": "ids", "attention_mask": "attention_mask", "token_type_ids": "type_ids"}
    return {x.name: np.array([getattr(e, attrs[x.name]) for e in encs], dtype=np.int64)
            for x in model.get_inputs()}

class Embedder:
    def __init__(self, cache, name):
        self.model = session(cache / (name + ".onnx"))
        self.tok = tokenizer(cache, name, 256, "<pad>" if name == "multi" else "[PAD]",
                             1 if name == "multi" else 0)
    def encode(self, texts):
        batches = []
        for i in range(0, len(texts), 12):
            encs = self.tok.encode_batch(texts[i:i+12])
            feed = inputs(encs, self.model)
            hidden = self.model.run(None, feed)[0]
            mask = feed["attention_mask"][:, :, None].astype(np.float32)
            pooled = (hidden * mask).sum(1) / mask.sum(1)
            batches.append(pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-9))
        return np.concatenate(batches)

def tokens(text):
    return re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]|[^\W\d_]+", text.casefold())

class BM25:
    def __init__(self, texts):
        self.docs = [Counter(tokens(t)) for t in texts]
        self.length = [sum(d.values()) for d in self.docs]
        mean = np.mean(self.length)
        self.norm = [1.2 * (0.25 + 0.75 * length / mean) for length in self.length]
        df = Counter(w for doc in self.docs for w in doc)
        self.idf = {w: math.log1p((len(texts)-n+0.5)/(n+0.5)) for w, n in df.items()}
    def score(self, q):
        words = set(tokens(q))
        return np.array([sum(self.idf[w] * 2.2 * d[w] / (d[w]+norm) for w in sorted(words & d.keys()))
                         for d, norm in zip(self.docs, self.norm)])

def rank(scores):
    return np.argsort(-np.asarray(scores), kind="stable").tolist()

def fused(left, right):
    scores = np.zeros(len(left))
    for order in (left, right):
        for i, pos in enumerate(order[:50], 1):
            scores[pos] += 1/(60+i)
    return rank(scores)

def norm(text):
    text = text.lower().translate(str.maketrans("", "", string.punctuation))
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", text).split())

def answer_scores(answer, labels):
    pred = norm(answer)
    best_em, best_f1 = 0, 0
    for label in labels or [""]:
        gold = norm(label)
        overlap = sum((Counter(pred.split()) & Counter(gold.split())).values())
        em = int(pred == gold)
        f1 = (2*overlap / (len(pred.split())+len(gold.split()))) if pred and gold else em
        best_em, best_f1 = max(best_em, em), max(best_f1, f1)
    return {"em": best_em, "f1": round(best_f1, 6)}

class Reader:
    def __init__(self, cache):
        self.tok = tokenizer(cache, "reader", 384)
        self.tok.enable_truncation(max_length=384, strategy="only_second")
        self.model = session(cache / "reader.onnx")
    def read(self, question, passage):
        enc = self.tok.encode(question, passage)
        start, end = self.model.run(None, inputs([enc], self.model))
        valid = [i for i, seq in enumerate(enc.sequence_ids) if seq == 1]
        start, end = start[0], end[0]
        # Compare plausible short spans inside the passage only.
        pairs = [(float(start[i]+end[j]), i, j) for k,i in enumerate(valid) for j in valid[k:k+24]]
        score, a, b = max(pairs)
        text = passage[enc.offsets[a][0]:enc.offsets[b][1]]
        return text, round(score - float(start[0]+end[0]), 6)

def avg(values):
    return round(float(np.mean(values)), 6) if values else None

def elapsed(start):
    return round((perf_counter()-start)*1000, 3)

def save(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
