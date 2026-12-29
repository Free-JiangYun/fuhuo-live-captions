"""Check public observations using an independent, deliberately narrow oracle.

Run with Python 3.9+ and no dependencies. Pass a JSON path to check a new run.
Only the two English field names in these synthetic cases are recognized.
"""
import json
import re
import sys
from pathlib import Path


def pairs(text):
    """Partition the fixture by source line, preserving the time in 08:45."""
    groups = re.split(r"(?m)^Source:\s*", text.replace("**", ""))[1:]
    if not groups:
        raise ValueError("No source groups in the fixture")
    for group in groups:
        source, _, translation = group.partition("\nTranslation:")
        yield source.strip(), translation.strip()


def expected(text):
    groups = list(pairs(text))
    if any(not s or not t for s, t in groups):
        return ""
    return " ".join(t for _, t in groups)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def verify(data):
    by_id = {c["id"]: c for c in data["cases"]}
    check(len(data["cases"]) == 4 and set(by_id) == {
        "complete-two-pair", "missing-middle", "empty-last", "time-and-bold"
    }, "case coverage")
    for key, case in by_id.items():
        source = " ".join(s for s, _ in pairs(case["input"]))
        check(source == case["source"], f"{key} changed the source")
        check(expected(case["input"]) == case["want"] == case["actual"], key)
        print(f"{key:20} {'complete' if case['actual'] else 'withheld'}")

    fixed = data["retryInput"]
    middle = by_id["missing-middle"]
    answers = list(pairs(fixed))
    check(len(answers) == 3 and expected(fixed), "complete control")
    check(" ".join(s for s, _ in answers) == middle["source"], "same cue")
    for drop in range(len(answers)):
        sample = "\n".join(
            f"Source: {s}\nTranslation: {'' if i == drop else t}"
            for i, (s, t) in enumerate(answers)
        )
        check(not expected(sample), f"oracle accepted a gap at {drop}")
    check(data["recovered"] == dict(ok=True, text=expected(fixed), count=2), "retry")
    check(data["exhausted"] == dict(ok=False, text="", count=2), "exhaustion")
    states = data["display"]
    for frame in states.values():
        check(frame["src"] == states["waiting"]["src"], "raw input changed")
        check(frame["clean"] == middle["source"], "source alignment")
    check(states["waiting"]["dst"] == "…", "pending indicator")
    check(states["unavailable"]["dst"] == "（未翻译）", "unavailable indicator")
    check(states["final"]["dst"] == expected(fixed), "displayed translation")
    print("OK   One successful retry and one exhausted retry. Source preserved.")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("cases.json")
    verify(json.loads(path.read_text(encoding="utf-8")))
