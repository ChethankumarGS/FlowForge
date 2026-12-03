import json
import sys

from .dag import levels, run_flow
from .logparse import summarize


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 2 or a[0] not in ("plan", "run"):
        print("usage: python -m flowforge.cli plan|run flow.json")
        return 2
    tasks = json.load(open(a[1]))
    if a[0] == "plan":
        for i, lv in enumerate(levels(tasks), 1):
            print(f"level {i}: {', '.join(lv)}")
        return 0
    res = run_flow(tasks)
    for n, r in res.items():
        s = summarize(r["output"])
        print(f"{n}: {r['status']} ({r['seconds']}s) log={s['counts']}")
    return 0 if all(r["status"] == "pass" for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
