# FlowForge

A small flow runner in Python. It reads a task graph, works out which tasks can run in parallel, runs them, and summarizes PASS/FAIL log lines.

## What the code does
- `flowforge/dag.py`: dependency resolution (levels of independent tasks), cycle and unknown-dependency detection, parallel execution of each level with a thread pool, shell commands or Python callables as tasks. If a task fails, its dependents are skipped.
- `flowforge/logparse.py`: counts PASS / FAIL / WARN / ERROR lines in a task log.
- `flowforge/cli.py`: `python -m flowforge.cli plan flow.json` prints the levels; `run` executes them (shell tasks, so Bash on Linux).
- `index.py`: FastAPI demo for Vercel. It only runs a built-in sample flow and plans posted graphs. It never runs posted commands.

## Not included
No Tcl, C++, EDA tools, or LSF/Slurm integration. No benchmark numbers are claimed.

## Run
```
pip install -r requirements.txt
python -m pytest -q
python -m flowforge.cli plan flow.json
python -m flowforge.cli run flow.json
```
