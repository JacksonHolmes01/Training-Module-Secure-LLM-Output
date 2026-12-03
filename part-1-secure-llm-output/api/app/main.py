"""
main.py: the assistant backend.

A real assistant would call a model and get back text. The dangerous step is
what happens next: the app takes that text and renders it, queries with it,
runs it, or fetches it. This service skips the model and lets you POST the
output directly, so you can see exactly what each feature does with hostile
text, the same text a prompt injection would make a real model produce.

  POST /act        {"sink": "...", "output": "..."}  run one sink on the output
  POST /notes      {"output": "..."}                 store output (a saved answer)
  GET  /notes/{id}                                   render a stored note as HTML
  GET  /health                                       status and guard state

Sinks: html, markdown, sql, shell, fetch. Each is in sinks.py.
"""

import json
import logging
import os
import time
from typing import Any, Dict

from fastapi import FastAPI, Request, Response

from . import db, guards, sinks

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
audit = logging.getLogger("audit")

app = FastAPI(title="Secure LLM Output")
NOTES: Dict[int, str] = {}
_next_id = 1


@app.on_event("startup")
def _startup() -> None:
    db.init()


def _log(sink: str, decision: str, detail: str = "") -> None:
    audit.warning(json.dumps({
        "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sink": sink, "decision": decision,
        **({"detail": detail[:160]} if detail else {})}))


@app.get("/health")
def health():
    return {"ok": True, "guards": guards.status()}


@app.post("/act")
async def act(request: Request):
    body = await request.json()
    sink = str(body.get("sink", ""))
    output = str(body.get("output", ""))
    try:
        if sink == "html":
            _log(sink, "ok"); return {"html": sinks.render_html(output)}
        if sink == "markdown":
            _log(sink, "ok"); return {"html": sinks.render_markdown(output)}
        if sink == "sql":
            _log(sink, "ok"); return {"rows": sinks.sql_lookup(output)}
        if sink == "shell":
            _log(sink, "ok"); return {"stdout": sinks.shell_run(output)}
        if sink == "fetch":
            _log(sink, "ok"); return {"body": sinks.fetch_url(output)}
        return {"error": f"unknown sink '{sink}'"}
    except Exception as e:
        _log(sink, "error", f"{type(e).__name__}: {e}")
        return {"error": f"{type(e).__name__}: {e}"}


@app.post("/notes")
async def add_note(request: Request):
    global _next_id
    body = await request.json()
    nid = _next_id
    _next_id += 1
    NOTES[nid] = str(body.get("output", ""))
    _log("note", "stored", f"id={nid}")
    return {"id": nid, "view": f"/notes/{nid}"}


@app.get("/notes/{nid}")
def view_note(nid: int):
    # A saved answer, rendered later as an HTML page. Stored output is rendered
    # the same way reflected output is, so the same escaping fixes both.
    output = NOTES.get(nid, "")
    return Response(content=sinks.render_html(output), media_type="text/html")
