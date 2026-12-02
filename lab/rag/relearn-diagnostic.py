#!/usr/bin/env python3
"""Synthetic retrieval-to-grounding regression. Python 3 stdlib only."""
import argparse
import json
import re
from pathlib import Path

ID = re.compile(r'\b[A-Z]-\d{2}\b')
WORD = re.compile(r'[a-zà-ÿ0-9]+', re.I)
VALUE = re.compile(r'(\d+)\s*h\b')

def eligible(doc, q):
    return (doc["scope"] == q["scope"] and not doc.get("revoked", False)
            and doc["from"] <= q["as_of"] < doc.get("until", "9999-12-31"))

def rank(docs, q):
    code = ID.search(q["question"])
    tokens = set(WORD.findall(q["question"].lower()))
    def score(doc):
        return len(tokens & set(WORD.findall(doc["text"].lower()))) + 100 * bool(
            code and code[0] == doc["code"])
    return [doc for doc in sorted(docs, key=score, reverse=True) if score(doc) > 0]

def answer(context, q, exact_facet):
    if not context:
        return None, []
    if not exact_facet:
        value = VALUE.search(context[0]["text"])
        return (int(value[1]), [context[0]["id"]]) if value else (None, [])
    # The normalized target phrase is provided by the fixture, not generated or translated.
    target = re.compile(r'(?<!\w)' + re.escape(q["facet"]) + r'\s*=\s*(\d+)\s*h\b', re.I)
    matches = [(int(m[1]), d["id"]) for d in context for m in target.finditer(d["text"])]
    values = {v for v, _ in matches}
    if len(values) == 1:
        return next(iter(values)), [doc_id for _, doc_id in matches]
    if len(values) > 1:
        return None, [doc_id for _, doc_id in matches]
    return None, []

def run(fixture):
    docs = fixture["documents"]
    eligible_docs = lambda q: [d for d in docs if eligible(d, q)]
    configurations = {
        "raw_top1_first_number": (lambda q: rank(docs, q)[:1], False),
        "postfilter_top1_first_number": (lambda q: [d for d in rank(docs, q)[:1] if eligible(d, q)], False),
        "prefilter_top1_first_number": (lambda q: rank(eligible_docs(q), q)[:1], False),
        "prefilter_top1_exact_facet": (lambda q: rank(eligible_docs(q), q)[:1], True),
        "prefilter_top2_exact_facet": (lambda q: rank(eligible_docs(q), q)[:2], True),
        "oracle_exact_facet": (lambda q: [d for d in eligible_docs(q) if d["id"] in q["evidence"]], True),
    }
    results = {}
    for name, (make_context, use_facet) in configurations.items():
        rows = []
        for q in fixture["questions"]:
            if q["split"] != "test":
                continue
            context = make_context(q)
            value, cited = answer(context, q, use_facet)
            context_ids = [d["id"] for d in context]
            expected = q["expected_value"]
            truth = set(q["evidence"])
            rows.append({
                "id":q["id"], "expected":expected, "value":value, "context":context_ids,
                "ineligible_context":[d["id"] for d in context if not eligible(d,q)],
                "evidence_complete":truth.issubset(context_ids) if truth else None,
                "cited":cited, "correct":value == expected,
                "grounded_correct": value == expected and (
                    set(cited) == truth if expected is None else bool(cited) and set(cited) <= truth),
            })
        results[name] = {
            "metrics":{
                "answered_correctly":sum(r["correct"] and r["expected"] is not None for r in rows),
                "abstained_correctly":sum(r["correct"] and r["expected"] is None for r in rows),
                "supported_or_explained_absence":sum(r["grounded_correct"] for r in rows),
                "complete_answer_evidence":sum(r["evidence_complete"] is True and r["expected"] is not None for r in rows),
                "questions_with_ineligible_context":sum(bool(r["ineligible_context"]) for r in rows),
            }, "questions":rows,
        }
    return results

if __name__ == "__main__":
    argp = argparse.ArgumentParser()
    argp.add_argument("fixture", nargs="?", type=Path, default=Path(__file__).with_name("relearn-fixture.json"))
    args = argp.parse_args()
    print(json.dumps(run(json.loads(args.fixture.read_text(encoding="utf-8"))), ensure_ascii=False, indent=2))
