from __future__ import annotations
import json, re
from typing import Any


def parse_response(raw: str) -> dict[str, Any]:
    raw = (raw or "").strip()
    graph: dict[str, Any] = {"kind": "none"}
    match = re.search(r"GRAPH_JSON_START\s*(.*?)\s*GRAPH_JSON_END", raw, re.S | re.I)
    if match:
        try:
            candidate = json.loads(match.group(1))
            if isinstance(candidate, dict): graph = candidate
        except (ValueError, TypeError):
            graph = {"kind": "none"}
        raw = re.sub(r"\s*GRAPH_JSON_START\s*.*?\s*GRAPH_JSON_END\s*", "", raw, flags=re.S | re.I).strip()
    if raw.startswith("{") and raw.endswith("}"):
        try:
            obj = json.loads(raw)
            if isinstance(obj, dict) and "answer" in obj:
                raw = str(obj.get("answer", ""))
                if isinstance(obj.get("graph"), dict): graph = obj["graph"]
        except (ValueError, TypeError):
            pass
    return {"answer": raw, "graph": graph}
