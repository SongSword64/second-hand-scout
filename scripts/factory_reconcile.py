"""Read-only GitHub reconciliation using an existing authenticated gh CLI."""
import argparse
import json
import subprocess

def gh(*args):
    return json.loads(subprocess.check_output(["gh", *args], text=True))

def classify(pr, integration, ancestor):
    if not pr.get("mergedAt"):
        return "not-merged"
    sha=(pr.get("mergeCommit") or {}).get("oid")
    if not sha:
        return "unknown"
    if ancestor(sha, integration):
        return "integrated"
    return "verify-content" if pr.get("baseRefName")==integration else "stack-not-integrated"

def evidence(run, jobs, revision):
    # Only push runs on the exact candidate can establish integrated evidence.
    if run.get("head_sha") != revision or run.get("event") != "push":
        return []
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        return []
    required={"Verify the event revision","Factory coordination regressions","Syntax and regression tests","Mocked Chromium fixture","Package runtime files and validate version","Install packaged extension in isolated Chromium"}
    for job in jobs:
        if job.get("name")!="test-and-package" or job.get("conclusion")!="success":
            continue
        passed={s["name"] for s in job.get("steps",[]) if s.get("conclusion")=="success"}
        if required <= passed and run.get("html_url"):
            return [{"level":level,"revision":revision,"reference":run["html_url"],"result":"pass"} for level in ("unit","mocked","packaged","integration")]
    return []

def main():
    p=argparse.ArgumentParser()
    p.add_argument("repo")
    p.add_argument("--branch",default="main")
    args=p.parse_args()
    revision=gh("api",f"repos/{args.repo}/commits/{args.branch}")["sha"]
    prs=gh("pr","list","--repo",args.repo,"--state","merged","--limit","100","--json","number,baseRefName,mergedAt,mergeCommit,url")
    def ancestor(sha, branch):
        result=gh("api",f"repos/{args.repo}/compare/{sha}...{revision}")
        return result["status"] in ("ahead","identical")
    report=[]
    for pr in prs:
        status=classify(pr,args.branch,ancestor)
        report.append({"number":pr["number"],"url":pr["url"],"status":status})
    runs=gh("api",f"repos/{args.repo}/actions/runs?head_sha={revision}&event=push&per_page=100")["workflow_runs"]
    observed=[]
    for run in runs:
        jobs=gh("api",f"repos/{args.repo}/actions/runs/{run['id']}/jobs?per_page=100")["jobs"]
        observed.extend(evidence(run,jobs,revision))
    print(json.dumps({"revision":revision,"pull_requests":report,"evidence":observed,"limitations":["Latest 100 merged PRs and push runs only; review comments require independent disposition.","No live marketplace evidence inferred."]},indent=2))
if __name__=="__main__": main()
