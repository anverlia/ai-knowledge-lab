"""Deterministic, synthetic LLM Wiki regression; no third-party packages."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOW = "2026-07-10"

# Whether a source is physically available is separate from scope,
# effectiveness, authority and what its clause actually says.
def rec(key, value, start="2026-01-01", end="9999-12-31", scope="BR",
        authority=2, anchor="rule"):
    return dict(key=key, value=value, start=start, end=end, scope=scope,
                authority=authority, anchor=anchor)


raw = {
    "rules-1": rec("p1", "24 h"),
    "rules-2-v1": rec("p2", "48 h", end="2026-07-01"),
    "rules-2-v2": rec("p2", "12 h", start="2026-07-01"),
    "rules-3-v1": rec("p3", "7 days", end="2026-08-01"),
    "rules-3-v2": rec("p3", "3 days", start="2026-08-01"),
    "rules-4-x": rec("p4", "8 days"),
    "rules-4-y": rec("p4", "10 days"),
    "rules-6": rec("p6-other", "view"),
    "rules-7": rec("p7", "90 days", scope="US"),
    "rules-9": rec("p9", "enabled"),
    "memo-9": rec("p9", "disabled", authority=1),
    "rules-10": rec("p10-other", "archive", anchor="appendix"),
    "rules-11": rec("p11", "four")
}


def fingerprint(doc):
    return hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()


def card(value, source, anchor="rule", older=None):
    return (value, source, anchor,
            fingerprint(older or raw[source]) if source in raw else "")


wiki = {
    "p1": card("24 h", "rules-1"),
    "p2": card("48 h", "rules-2-v1"),
    "p3": card("7 days", "rules-3-v1"),
    "p4": card("8 days", "rules-4-x"),
    "p5": card("30 h", "removed-5"),
    "p6": card("delete", "rules-6"),
    "p7": card("90 days", "rules-7"),
    "p9": card("enabled", "rules-9"),
    "p10": card("archive", "rules-10"),
    "p11": card("three", "rules-11", older=rec("p11", "three")),
}


def anchor_ok(cached):
    if not cached:
        return False
    _, source, anchor, _ = cached
    return source in raw and raw[source]["anchor"] == anchor


def candidates(key, scope, on):
    verified = [(src, d) for src, d in raw.items()
                if d["key"] == key and d["scope"] == scope
                and d["start"] <= on < d["end"]]
    top_rank = max((d["authority"] for _, d in verified), default=None)
    return [(src, d) for src, d in verified if d["authority"] == top_rank]


def raw_answer(key, scope, on):
    values = {d["value"] for _, d in candidates(key, scope, on)}
    return next(iter(values)) if len(values) == 1 else None


def gated_answer(key, scope, on):
    cached = wiki.get(key)
    live = candidates(key, scope, on)
    values = {d["value"] for _, d in live}
    if len(values) > 1:
        return "conflict", None
    if len(values) == 1:
        value = next(iter(values))
        if on < NOW:
            return "historical", value
        if not anchor_ok(cached):
            return "updated", value
        v, s, _, signature = cached
        if (not any(src == s for src, _ in live) or value != v
                or signature != fingerprint(raw[s])):
            return "updated", value
        return "stable", value
    if not cached:
        return "no-evidence", None
    if not anchor_ok(cached):
        return "missing-source", None
    doc = raw[cached[1]]
    if doc["scope"] != scope:
        return "wrong-scope", None
    return "unsupported-claim", None


if __name__ == "__main__":
    rows = []
    for label, key, scope, date, expected_status, expected in json.loads(
            (HERE / "heldout.json").read_text()):
        cached = wiki.get(key)
        status, gated = gated_answer(key, scope, date)
        actual = {
            "cache_only": cached[0] if cached else None,
            "cache_link_check": cached[0] if anchor_ok(cached) else None,
            "wiki_gate": gated,
            "versioned_raw": raw_answer(key, scope, date),
        }
        rows.append(dict(case=label, expected=expected, expected_status=expected_status,
                         actual_status=status, actual=actual,
                         pass_value={k: value == expected for k, value in actual.items()},
                         pass_status=status == expected_status))
    counts = {mode: sum(row["pass_value"][mode] for row in rows)
              for mode in rows[0]["actual"]}
    print(json.dumps(dict(tested=len(rows), pass_value=counts,
                          pass_gate_status=sum(row["pass_status"] for row in rows),
                          cases=rows), indent=2))
    assert all(row["pass_status"] and row["pass_value"]["wiki_gate"] for row in rows)
