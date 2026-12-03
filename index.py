from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from flowforge import FlowError, levels, run_flow, summarize

app = FastAPI(title="FlowForge")

SAMPLE = {
    "fetch": {"fn": lambda: "PASS fetch inputs"},
    "build_a": {"fn": lambda: "PASS build a", "deps": ["fetch"]},
    "build_b": {"fn": lambda: "PASS build b\nWARN slow step", "deps": ["fetch"]},
    "verify": {"fn": lambda: "PASS verify a and b", "deps": ["build_a", "build_b"]},
}


class Plan(BaseModel):
    tasks: dict


@app.get("/", response_class=HTMLResponse)
def home():
    return ("<!doctype html><meta charset=utf-8><title>FlowForge</title><body style='font:15px system-ui;max-width:720px;margin:2rem auto'>"
            "<h1>FlowForge</h1><p>DAG flow runner demo. <a href='/sample'>/sample</a> runs a built-in 4-task flow "
            "(built-in Python tasks only; no arbitrary commands are run on this server). "
            "POST a task graph to <code>/plan</code> to see its parallel levels.</p>"
            "<p><a href='https://github.com/ChethankumarGS/FlowForge'>Source on GitHub</a></p>")


@app.get("/sample")
def sample():
    res = run_flow(SAMPLE)
    return {"levels": levels(SAMPLE), "results": {n: {**r, "log": summarize(r["output"])} for n, r in res.items()}}


@app.post("/plan")
def plan(p: Plan):
    try:
        return {"levels": levels(p.tasks)}
    except FlowError as e:
        raise HTTPException(422, str(e))
