"""FlowForge: a small DAG flow runner. Resolves task dependencies, runs independent tasks in parallel, parses pass/fail logs."""
from .dag import FlowError, levels, run_flow
from .logparse import summarize
