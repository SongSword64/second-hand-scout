"""Single-writer shadow controller. No dispatch or GitHub mutations."""
import argparse
import copy
import json
import os
import tempfile
import time
from pathlib import Path
from factory_mission import transition
from factory_proposals import rank, intervention
from factory_reconcile import gh

def observe(repo, branch, tasks):
    started=time.time()
    revision=gh("api",f"repos/{repo}/commits/{branch}")["sha"]
    issues={}
    for task in tasks:
        n=task.get("issue")
        if n is not None and str(n) not in issues:
            if not str(n).isdigit(): raise ValueError("numeric issue required")
            issues[str(n)]=gh("api",f"repos/{repo}/issues/{n}")["state"]
    return {"revision":revision,"issues":issues,"observed_at":started}

def step(m, command, now, observation=None):
    m=copy.deepcopy(m)
    command=copy.deepcopy(command)
    observation=copy.deepcopy(observation)
    action=command["action"]
    if action=="plan":
        if not observation or not observation.get("revision") or not 0<=now-observation["observed_at"]<=60:
            raise ValueError("fresh observation required")
        view=copy.deepcopy(m)
        for t in view["tasks"]:
            if t["state"]=="ready" and observation["issues"].get(str(t.get("issue")))!="open":
                t["state"]="reconciliation-required"
        m["observation"]=observation
        m["plan"]=rank(view,m.get("proposals",[]),now)
    elif action=="propose":
        proposals=m.get("proposals",[])+[command["proposal"]]
        rank(m,proposals,now)
        m["proposals"]=proposals
    elif action=="admit":
        if command["actor"]!=m["controller"] or not command.get("reason"):
            raise ValueError("controller admission required")
        p=next(p for p in m["proposals"] if p["id"]==command["task"])
        t=copy.deepcopy(p)
        issue=str(t["issue"]).removeprefix("#")
        if not issue.isdigit() or int(issue)<1: raise ValueError("invalid issue")
        t["issue"]=int(issue)
        t.update(state="ready",approval_required=True)
        m["tasks"].append(t)
        m["proposals"].remove(p)
    elif action=="record":
        for key in ("resources","interventions","lessons"):
            m.setdefault(key,[]).extend(command.get(key,[]))
        m["intervention_summary"]=intervention(m["interventions"])
    elif action in ("claim","heartbeat","submit","accept","stale","requeue"):
        if action=="claim":
            if not observation: raise ValueError("fresh observation required")
            m=step(m,{"action":"plan"},now,observation)
            if command["task"] not in m["plan"]["eligible"]: raise ValueError("not reconciled eligible")
        if action=="requeue" and command.get("worker_stopped") is not True:
            raise ValueError("confirm prior worker stopped")
        if action=="accept":
            t=next(t for t in m["tasks"] if t["id"]==command["task"])
            if any(e["result"]=="fail" and e["revision"]==t.get("candidate_revision") for e in t["evidence"]):
                raise ValueError("unresolved failed evidence")
        transition(m,action,command["task"],command["actor"],now,command.get("evidence"))
    else: raise ValueError("unknown action")
    m.setdefault("controller_events",[]).append({"action":action,"at":now})
    return m

def apply(path, command, observer=observe):
    path=Path(path).resolve()
    lock=path.with_name(path.name+".lock")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    tmp=None
    try:
        m=json.loads(path.read_text(encoding="utf-8"))
        if m.get("version",0)!=command["version"]: raise ValueError("version conflict")
        observation=observer(m["repo"],m.get("branch","main"),m["tasks"]) if command["action"] in ("plan","claim") else None
        m=step(m,command,time.time(),observation)
        m["version"]=command["version"]+1
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
            tmp=f.name
            json.dump(m,f,indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,path)
        tmp=None
        return m
    finally:
        if tmp: os.unlink(tmp)
        lock.unlink()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("ledger")
    p.add_argument("command")
    a=p.parse_args()
    print(json.dumps(apply(a.ledger,json.loads(Path(a.command).read_text())),indent=2))
