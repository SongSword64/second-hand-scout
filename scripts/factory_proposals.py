"""Shadow-only task discovery. Proposals cannot grant execution authority."""
import copy
import math
from factory_mission import eligible

RISK={"critical":0,"high":1,"medium":2,"low":3}
def rank(mission, proposals, now):
    m=copy.deepcopy(mission)
    known={t["id"] for t in m["tasks"]}
    pending=[]
    for p in proposals:
        if not all(isinstance(p.get(k),str) and p[k].strip() for k in ("id","issue","rationale","acceptance","risk")):
            raise ValueError("incomplete proposal")
        if p["risk"] not in RISK or p["id"] in known:
            raise ValueError("invalid risk or duplicate task")
        scope=p.get("scope")
        if not isinstance(scope,list) or not scope or any(not isinstance(s,str) or not s or s.startswith("/") or "\\" in s or any(x in ("",".","..") for x in s.split("/")) for s in scope):
            raise ValueError("invalid scope")
        known.add(p["id"])
        # Discovery is advisory; only the owner/controller can admit a task.
        pending.append({"id":p["id"],"risk":p["risk"],"issue":p["issue"],"status":"pending-admission","rationale":p["rationale"],"scope":list(scope),"acceptance":p["acceptance"]})
    ready=sorted(eligible(m,now),key=lambda t:RISK.get(t.get("risk"),2))
    return {"eligible":[t["id"] for t in ready],"proposals":sorted(pending,key=lambda p:RISK[p["risk"]]),"dispatch_enabled":False}

def divergence(expected,actual,classification,reason):
    if classification not in ("agreement","beneficial-initiative","reasonable-alternative","inefficiency","constraint-violation","insufficient-evidence") or not reason:
        raise ValueError("classification and rationale required")
    if (expected==actual)!=(classification=="agreement") and classification!="insufficient-evidence":
        raise ValueError("classification inconsistent with selection")
    return {"expected":expected,"actual":actual,"classification":classification,"reason":reason}

def intervention(records):
    categories=("execution","relay","approval","review","intent-refinement")
    result={k:{"count":0,"known_seconds":0,"unknown_duration":0} for k in categories}
    for r in records:
        item=result[r["category"]]
        seconds=r.get("seconds")
        if seconds is not None and (not isinstance(seconds,(int,float)) or isinstance(seconds,bool) or not math.isfinite(seconds) or seconds<0):
            raise ValueError("invalid duration")
        item["count"]+=1
        if seconds is None: item["unknown_duration"]+=1
        else: item["known_seconds"]+=seconds
    return result
