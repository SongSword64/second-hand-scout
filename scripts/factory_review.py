"""Read-only review discovery and revision-bound disposition records."""
from factory_reconcile import gh

def discover(repo):
    # Full paginated scan catches reviews arriving after merge.
    pages=gh("api","--paginate","--slurp",f"repos/{repo}/pulls/comments?per_page=100")
    return [c for page in pages for c in page]

def pending(comments, dispositions, revision):
    done={(d["id"],d["updated_at"],d["revision"]) for d in dispositions}
    return [c for c in comments if (c["id"],c["updated_at"],revision) not in done]

def disposition(comment, revision, decision, rationale, reference):
    if decision not in ("no-op","corrective-pr","existing-issue","new-issue","owner-blocked") or not all((revision,rationale,reference)):
        raise ValueError("decision requires evidence and rationale")
    return {"id":comment["id"],"updated_at":comment["updated_at"],"revision":revision,"decision":decision,"rationale":rationale,"reference":reference}

def acceptance(criteria):
    if not criteria: raise ValueError("criteria required")
    for c in criteria:
        if c["status"] not in ("verified","actionable","blocked","approval-required"): raise ValueError("invalid status")
        if c["status"]=="verified" and not all(c.get(k) for k in ("revision","evidence","reviewer")): raise ValueError("verification required")
    return {"close_candidate":all(c["status"]=="verified" for c in criteria),"remaining":[c for c in criteria if c["status"]!="verified"]}
