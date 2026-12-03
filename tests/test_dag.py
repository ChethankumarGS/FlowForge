import pytest

from flowforge import FlowError, levels, run_flow, summarize


def test_levels_group_independent_tasks():
    t = {"a": {}, "b": {"deps": ["a"]}, "c": {"deps": ["a"]}, "d": {"deps": ["b", "c"]}}
    assert levels(t) == [["a"], ["b", "c"], ["d"]]


def test_cycle_and_unknown_dep():
    with pytest.raises(FlowError):
        levels({"a": {"deps": ["b"]}, "b": {"deps": ["a"]}})
    with pytest.raises(FlowError):
        levels({"a": {"deps": ["zz"]}})


def test_failure_skips_dependents():
    t = {"a": {"cmd": "exit 3"}, "b": {"cmd": "echo hi", "deps": ["a"]}, "c": {"cmd": "echo ok"}}
    r = run_flow(t)
    assert r["a"]["status"] == "fail" and r["a"]["code"] == 3
    assert r["b"]["status"] == "skipped" and r["c"]["status"] == "pass"


def test_callable_tasks_and_logparse():
    r = run_flow({"x": {"fn": lambda: "PASS one\nFAIL two"}})
    s = summarize(r["x"]["output"])
    assert s["counts"]["pass"] == 1 and not s["ok"] and s["failing"] == ["FAIL two"]
