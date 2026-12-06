"""Local-only accounting; unknown observations remain unknown."""
import math
def summarize(records):
    fields=("elapsed_seconds","tokens","cost_usd","human_judgment_seconds","human_mechanical_seconds","rework_seconds")
    result={}
    for field in fields:
        known=[r[field] for r in records if r.get(field) is not None]
        if any(not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or v<0 for v in known):
            raise ValueError("invalid measurement: "+field)
        result[field]={"observed_total":sum(known) if known else None,"observed":len(known),"missing":len(records)-len(known)}
    result["accepted_outcomes"]=len({r["outcome_id"] for r in records if r.get("accepted") and r.get("outcome_id")})
    return result
