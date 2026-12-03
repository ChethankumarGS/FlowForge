import re

_LINE = re.compile(r"^\s*(PASS|FAIL|WARN|ERROR)\b[:\s-]*(.*)$", re.I)


def summarize(text):
    """Count PASS/FAIL/WARN/ERROR lines in a log and keep the failing lines."""
    counts = {"pass": 0, "fail": 0, "warn": 0, "error": 0}
    failing = []
    for line in text.splitlines():
        m = _LINE.match(line)
        if not m:
            continue
        k = m.group(1).lower()
        counts[k] += 1
        if k in ("fail", "error"):
            failing.append(line.strip())
    return {"counts": counts, "failing": failing, "ok": counts["fail"] == 0 and counts["error"] == 0}
