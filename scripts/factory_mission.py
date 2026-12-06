"""Local, deterministic mission ledger. No agent launch or network calls."""
import json
import sys
import time
import os
import tempfile
from pathlib import Path

LEVELS = {"unit", "mocked", "isolated", "packaged", "live", "integration"}
def eligible(m, now=None):
    now = time.time() if now is None else now
    if m.get("deadline") is not None and now >= m["deadline"]:
        return []
    if m.get("remaining_attempts", 0) <= 0:
        return []
    tasks = m["tasks"]
    accepted = {t["id"] for t in tasks if t["state"] == "accepted"}
    occupied = {p for t in tasks if t["state"] in ("executing","review","stale") for p in t["scope"]}
    return [t for t in tasks if t["state"] == "ready" and not t.get("approval_required") and set(t.get("depends",[])) <= accepted and not any(a == b or a.startswith(b+"/") or b.startswith(a+"/") for a in t["scope"] for b in occupied)]

def transition(m, action, task_id, actor, now, evidence=None):
    t = next(t for t in m["tasks"] if t["id"] == task_id)
    if action == "claim":
        if t not in eligible(m, now): raise ValueError("task not eligible")
        t.update(state="executing", owner=actor, heartbeat=now)
        m["remaining_attempts"] -= 1
    elif action == "heartbeat":
        if t["state"] != "executing" or t["owner"] != actor: raise ValueError("not owner")
        t["heartbeat"] = now
    elif action == "submit":
        if t["state"] != "executing" or t["owner"] != actor: raise ValueError("not owner")
        if not evidence or any(e.get("level") not in LEVELS or not e.get("revision") or not e.get("reference") or e.get("result") not in ("pass","fail","unrun") for e in evidence): raise ValueError("invalid evidence")
        t.update(state="review", evidence=evidence)
    elif action == "accept":
        if t["state"] != "review" or t["owner"] == actor: raise ValueError("independent reviewer required")
        if not t.get("candidate_revision") or not t.get("required_levels") or not set(t["required_levels"]) <= {e["level"] for e in t["evidence"] if e["result"]=="pass" and e["revision"]==t.get("candidate_revision")}: raise ValueError("missing candidate evidence")
        t.update(state="accepted", reviewer=actor)
    elif action == "stale":
        if t["state"] != "executing" or now-t["heartbeat"] <= m["lease_seconds"]: raise ValueError("lease not expired")
        t["state"]="stale"
    elif action == "requeue":
        if t["state"] not in ("stale","review") or t["owner"] == actor: raise ValueError("independent recovery required")
        t.update(state="ready", owner=None, evidence=[], reviewer=None)
        t.pop("heartbeat", None)
    else: raise ValueError("unknown action")
    m.setdefault("events",[]).append({"action":action,"task":task_id,"actor":actor,"at":now})
    return m

def main():
    # Read-only CLI: mutation is intentionally left to a serialized controller.
    m=json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps([t["id"] for t in eligible(m)]))
if __name__ == "__main__": main()
