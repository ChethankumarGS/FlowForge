import subprocess
import time
from concurrent.futures import ThreadPoolExecutor


class FlowError(Exception):
    pass


def levels(tasks):
    """tasks: {name: {"deps": [names], ...}}. Returns a list of levels; tasks in one level are independent."""
    for name, t in tasks.items():
        for d in t.get("deps", []):
            if d not in tasks:
                raise FlowError(f"{name} depends on unknown task {d}")
    remaining = {n: set(t.get("deps", [])) for n, t in tasks.items()}
    out = []
    while remaining:
        ready = sorted(n for n, d in remaining.items() if not d)
        if not ready:
            raise FlowError("dependency cycle among: " + ", ".join(sorted(remaining)))
        out.append(ready)
        for n in ready:
            del remaining[n]
        for d in remaining.values():
            d.difference_update(ready)
    return out


def _run_one(name, task):
    start = time.time()
    if callable(task.get("fn")):
        try:
            out, code = str(task["fn"]()), 0
        except Exception as e:  # task failure is a result, not a crash
            out, code = str(e), 1
    else:
        p = subprocess.run(task["cmd"], shell=True, capture_output=True, text=True)
        out, code = p.stdout + p.stderr, p.returncode
    return name, {"status": "pass" if code == 0 else "fail", "code": code, "output": out, "seconds": round(time.time() - start, 3)}


def run_flow(tasks, workers=4):
    """Run levels in order; tasks inside a level run in parallel. A failed task skips its dependents."""
    results = {}
    for level in levels(tasks):
        todo = []
        for n in level:
            if any(results[d]["status"] != "pass" for d in tasks[n].get("deps", [])):
                results[n] = {"status": "skipped", "code": None, "output": "dependency failed", "seconds": 0}
            else:
                todo.append(n)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for name, res in ex.map(lambda n: _run_one(n, tasks[n]), todo):
                results[name] = res
    return results
