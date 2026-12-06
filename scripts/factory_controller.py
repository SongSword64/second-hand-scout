"""Single-writer shadow controller. No dispatch or GitHub mutations."""
import argparse
import copy
import json
import math
import os
import tempfile
import time
from pathlib import Path
from factory_mission import overlaps, transition
from factory_proposals import rank, intervention
from factory_reconcile import gh
from factory_github import ci, pages, reviews
from factory_review import acceptance, disposition, pending

class VersionConflict(ValueError):
    pass


def observe(repo, branch, tasks):
    started=time.time()
    revision=gh("api",f"repos/{repo}/commits/{branch}")["sha"]
    issues = {}
    for task in tasks:
        number = task.get("issue")
        if number is not None and str(number) not in issues:
            if not str(number).isdigit():
                raise ValueError("numeric issue required")
            issue = gh("api", f"repos/{repo}/issues/{number}")
            issues[str(number)] = issue["state"]
    pulls = pages(f"repos/{repo}/pulls?state=all")
    active = {}
    integrated = {}
    linked = {task.get("pr") for task in tasks}
    for pr in pulls:
        number = pr["number"]
        if pr["state"] == "open":
            files = pages(f"repos/{repo}/pulls/{number}/files")
            if len(files) >= 3000:
                raise ValueError(f"PR #{number} reaches GitHub's file limit")
            active[str(number)] = [
                path for file in files for path in
                (file["filename"], file.get("previous_filename")) if path
            ]
        if number in linked and pr.get("merged_at") and pr.get("merge_commit_sha"):
            comparison = gh("api", f"repos/{repo}/compare/{pr['merge_commit_sha']}...{revision}")
            integrated[str(number)] = comparison["status"] in ("identical", "ahead")
    return {"repo": repo, "branch": branch, "revision": revision, "issues": issues,
            "active_prs": active, "integrated_prs": integrated,
            "reviews": reviews(repo, [pr["number"] for pr in pulls]),
            "ci": ci(repo, branch, revision), "observed_at": started}


def criterion_owner(m, issue, criterion):
    return next((task.get("owner") for task in m["tasks"]
                 if task["id"] == criterion.get("task") and str(task.get("issue")) == issue), None)


def reconcile(m, observation, now):
    if (not observation or not observation.get("revision")
            or not 0 <= now - observation["observed_at"] <= 60):
        raise ValueError("fresh observation required")
    if m.get("repo") and (observation.get("repo") != m["repo"]
                          or observation.get("branch") != m.get("branch", "main")):
        raise ValueError("observation does not match the mission repository and branch")
    revision = observation["revision"]
    findings = pending(observation.get("reviews", []), m.get("dispositions", []), revision)
    m["observation"] = observation
    backlog = {}
    for issue, criteria in m.get("acceptance_criteria", {}).items():
        current = []
        for criterion in criteria:
            if criterion["status"] == "verified":
                implementer = criterion_owner(m, issue, criterion)
                if (criterion["revision"] != revision or not implementer
                        or criterion["reviewer"] == implementer):
                    criterion = dict(criterion, status="actionable",
                                     reason="independent verification required at the observed revision")
            current.append(criterion)
        backlog[issue] = acceptance(current)
    m["reconciliation"] = {
        "pending_reviews": [finding["id"] for finding in findings],
        "backlog": backlog,
    }


def require_controller(m, command):
    if command.get("actor") != m["controller"] or not command.get("reason"):
        raise ValueError("named controller and reason required")


def step(m, command, now, observation=None):
    m=copy.deepcopy(m)
    command=copy.deepcopy(command)
    observation=copy.deepcopy(observation)
    action=command["action"]
    if action=="plan":
        reconcile(m, observation, now)
        view = copy.deepcopy(m)
        for task in view["tasks"]:
            if task["state"] != "ready":
                continue
            active_paths = [path for number, paths in observation.get("active_prs", {}).items()
                            if number != str(task.get("pr")) for path in paths]
            if (observation["issues"].get(str(task.get("issue"))) != "open"
                    or any(overlaps(scope, path) for scope in task["scope"] for path in active_paths)):
                task["state"] = "reconciliation-required"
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
    elif action == "approve":
        require_controller(m, command)
        task = next(task for task in m["tasks"] if task["id"] == command["task"])
        if task["state"] != "ready" or task.get("approval_required") is not True:
            raise ValueError("task must be ready and awaiting approval")
        task["approval_required"] = False
        task["approval"] = {"actor": command["actor"], "reason": command["reason"], "at": now}
    elif action == "dispose":
        require_controller(m, command)
        reconcile(m, observation, now)
        finding = next((review for review in observation["reviews"]
                        if review["id"] == command["finding"]), None)
        if finding is None:
            raise ValueError("review finding was not observed")
        record = disposition(finding, observation["revision"], command["decision"],
                             command["reason"], command["reference"])
        records = m.setdefault("dispositions", [])
        prior = next((entry for entry in records if
                      (entry["id"], entry["updated_at"], entry["revision"]) ==
                      (record["id"], record["updated_at"], record["revision"])), None)
        if prior is None:
            records.append(record)
        elif prior != record:
            raise ValueError("finding already has a conflicting disposition")
        reconcile(m, observation, now)
    elif action == "backlog":
        require_controller(m, command)
        reconcile(m, observation, now)
        issue = str(command["issue"])
        if issue not in observation["issues"]:
            raise ValueError("issue was not observed")
        criteria = command["criteria"]
        acceptance(criteria)
        for criterion in criteria:
            if criterion["status"] != "verified":
                continue
            implementer = criterion_owner(m, issue, criterion)
            if (criterion["revision"] != observation["revision"]
                    or criterion["reviewer"] != command["actor"]
                    or not implementer or implementer == command["actor"]):
                raise ValueError("verification requires an independent reviewer, linked task and observed revision")
        m.setdefault("acceptance_criteria", {})[issue] = criteria
        reconcile(m, observation, now)
    elif action=="record":
        for key in ("resources","interventions","lessons"):
            m.setdefault(key,[]).extend(command.get(key,[]))
        m["intervention_summary"]=intervention(m["interventions"])
    elif action == "worker-result":
        task = next(task for task in m["tasks"] if task["id"] == command["task"])
        if task["state"] not in ("executing", "stale") or task["owner"] != command["actor"]:
            raise ValueError("result must come from the claimed worker")
        if "worker_result" in task:
            raise ValueError("worker already reported a terminal result")
        status = command["status"]
        elapsed = command["elapsed_seconds"]
        if (status not in ("completed", "cancelled", "timed-out", "failed", "escalated")
                or type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < 0):
            raise ValueError("invalid worker result")
        task["worker_result"] = {"status": status, "exit_code": command["exit_code"],
                                 "branch": command["branch"], "at": now}
        task["state"] = "stale"
        m.setdefault("resources", []).append({"task": task["id"], "elapsed_seconds": elapsed})
    elif action in ("claim","heartbeat","submit","accept","stale","requeue"):
        if action=="claim":
            if not observation: raise ValueError("fresh observation required")
            m=step(m,{"action":"plan"},now,observation)
            if command["task"] not in m["plan"]["eligible"]: raise ValueError("not reconciled eligible")
        if action=="requeue" and command.get("worker_stopped") is not True:
            raise ValueError("confirm prior worker stopped")
        if action=="accept":
            t=next(t for t in m["tasks"] if t["id"]==command["task"])
            if m.get("repo"):
                require_controller(m, command)
                reconcile(m, observation, now)
                if (observation["revision"] != t.get("candidate_revision")
                        or not observation["integrated_prs"].get(str(t.get("pr")))):
                    raise ValueError("candidate and integrated PR must match the observed revision")
                unreviewed = set(m["reconciliation"]["pending_reviews"])
                if any(r["pr"] == t["pr"] and r["id"] in unreviewed for r in observation["reviews"]):
                    raise ValueError("outstanding review dispositions")
                reported = [e for e in t["evidence"] if e["level"] == "live" or e["result"] == "fail"]
                t["evidence"] = reported + observation["ci"]
            if any(e["result"]=="fail" and e["revision"]==t.get("candidate_revision") for e in t["evidence"]):
                raise ValueError("unresolved failed evidence")
        transition(m,action,command["task"],command["actor"],now,command.get("evidence"))
        if action == "claim":
            next(task for task in m["tasks"] if task["id"] == command["task"]).pop("worker_result", None)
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
        if m.get("version",0)!=command["version"]: raise VersionConflict("version conflict")
        observation=observer(m["repo"],m.get("branch","main"),m["tasks"]) if command["action"] in ("plan","claim","dispose","backlog","accept") else None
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
