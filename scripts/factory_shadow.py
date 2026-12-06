"""Read-only dispatch planning and comparison. Never launches an agent."""
import argparse
import json
from pathlib import Path
from factory_mission import eligible

def propose(mission, now):
    tasks=eligible(mission,now)
    if not tasks:
        return {"action":"stop","reason":"no eligible task or budget exhausted"}
    task=tasks[0]
    return {"action":"propose","task":task["id"],"scope":list(task["scope"]),
            "mission_version":mission.get("version",0),"dispatch_enabled":False}

def compare(proposal, actual_task, reason):
    expected=proposal.get("task")
    if expected != actual_task and not reason:
        raise ValueError("record reason for divergence")
    return {"proposed":expected,"actual":actual_task,"agreement":expected==actual_task,
            "reason":reason,"execution_observed":False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("ledger")
    p.add_argument("--now",type=float,required=True)
    a=p.parse_args()
    m=json.loads(Path(a.ledger).read_text(encoding="utf-8"))
    print(json.dumps(propose(m,a.now),indent=2))
if __name__=="__main__": main()
