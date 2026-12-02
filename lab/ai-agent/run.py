"""Read-only in-memory routing regression. Python 3 standard library only."""
import json
from pathlib import Path

ALLOWED = {"primary", "archive", "history"}
HERE = Path(__file__).resolve().parent
TERMINAL = {"ok", "missing", "conflict", "deny"}


class FixtureReader:
    def __init__(self, source, limit):
        self.source, self.limit = source, limit
        self.counts, self.trace = {}, []

    def read(self, name):
        if name not in ALLOWED:
            return "invalid_target", None
        if len(self.trace) >= self.limit:
            return "budget", None
        sequence = self.source.get(name, [["missing", None]])
        i = self.counts.get(name, 0)
        self.counts[name] = i + 1
        status, detail = sequence[min(i, len(sequence) - 1)]
        self.trace.append([name, status])
        return status, detail


def fixed_once(tool):
    status, detail = tool.read("primary")
    return status, detail if status == "ok" else None


def known_exceptions(tool):
    status, detail = tool.read("primary")
    if status == "temporary":
        status, detail = tool.read("primary")
    elif status == "moved" and detail == "archive":
        status, detail = tool.read("archive")
    return status, detail if status == "ok" else None


def bounded_workflow(tool):
    current, visited, retried = "primary", {"primary"}, set()
    while True:
        status, detail = tool.read(current)
        if status in TERMINAL or status in {"invalid_target", "budget"}:
            return status, detail if status == "ok" else None
        if status == "temporary":
            if current in retried:
                return "temporary", None
            retried.add(current)
            continue
        if status != "moved" or detail not in ALLOWED:
            return "invalid_target", None
        if detail in visited:
            return "cycle", None
        current = detail
        visited.add(current)


def main():
    case_data = json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))
    output = {}
    for fn in [fixed_once, known_exceptions, bounded_workflow]:
        rows = []
        for label, source, budget, expected in case_data["cases"]:
            tool = FixtureReader(source, budget)
            got = list(fn(tool))
            assert len(tool.trace) <= budget
            assert all(name in ALLOWED for name, _ in tool.trace)
            if label == "scope-stop":
                assert len(tool.trace) == 1
            rows.append(dict(id=label, expected=expected, actual=got,
                             pass_result=expected == got, trace=tool.trace))
        output[fn.__name__] = dict(
            passed=sum(r["pass_result"] for r in rows), total=len(rows),
            tool_calls=sum(len(r["trace"]) for r in rows), cases=rows,
        )
    assert output["bounded_workflow"]["passed"] == len(case_data["cases"])
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
