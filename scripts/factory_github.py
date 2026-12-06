"""Read-only, paginated GitHub inputs for the shadow controller."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

from factory_reconcile import evidence, gh
from factory_review import discover


def pages(endpoint):
    separator = "&" if "?" in endpoint else "?"
    return [item for page in gh("api", "--paginate", "--slurp",
                               f"{endpoint}{separator}per_page=100") for item in page]


def thread_states(repo, number):
    owner, name = repo.split("/")
    query = """
    query($owner:String!, $name:String!, $number:Int!, $endCursor:String) {
      repository(owner:$owner,name:$name) {
        pullRequest(number:$number) {
          reviewThreads(first:100,after:$endCursor) {
            pageInfo { hasNextPage endCursor }
            nodes {
              isResolved isOutdated
              comments(first:100) {
                pageInfo { hasNextPage }
                nodes { databaseId }
              }
            }
          }
        }
      }
    }"""
    result = {}
    responses = gh("api", "graphql", "--paginate", "--slurp", "-f", f"query={query}",
                   "-f", f"owner={owner}", "-f", f"name={name}", "-F", f"number={number}")
    for response in responses:
        for thread in response["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]:
            comments = thread["comments"]
            if comments["pageInfo"]["hasNextPage"]:
                raise ValueError(f"Review thread on PR #{number} exceeds supported comment count")
            for comment in comments["nodes"]:
                result[comment["databaseId"]] = {
                    "resolved": thread["isResolved"], "outdated": thread["isOutdated"]
                }
    return result


def reviews(repo, numbers):
    prefix = f"repos/{repo}/pulls"
    inline = {}
    for comment in discover(repo):
        number = int(comment["pull_request_url"].rsplit("/", 1)[1])
        inline.setdefault(number, []).append(comment)
    def read_pull(number):
        findings = []
        comments = inline.get(number, [])
        states = thread_states(repo, number) if comments else {}
        for kind, inputs in (("inline", comments), ("summary", pages(f"{prefix}/{number}/reviews"))):
            for item in inputs:
                if kind == "summary" and (not item.get("submitted_at") or
                                          not (item.get("body") or "").strip()):
                    continue
                record = {"id": f"{kind}:{item['id']}", "pr": number, "kind": kind,
                          "body": item.get("body"), "reference": item["html_url"],
                          "source_updated_at": item.get("updated_at"),
                          "author": (item.get("user") or {}).get("login"),
                          "state": states[item["id"]] if kind == "inline" else item["state"]}
                record["updated_at"] = hashlib.sha256(
                    json.dumps(record, sort_keys=True).encode()
                ).hexdigest()
                findings.append(record)
        return findings

    with ThreadPoolExecutor(max_workers=6) as executor:
        return [finding for batch in executor.map(read_pull, numbers) for finding in batch]


def ci(repo, branch, revision):
    endpoint = f"repos/{repo}/actions"
    workflow = gh("api", f"{endpoint}/workflows/ci.yml")
    run_pages = gh("api", "--paginate", "--slurp",
                   f"{endpoint}/workflows/{workflow['id']}/runs?head_sha={revision}&event=push&per_page=100")
    runs = [run for page in run_pages for run in page["workflow_runs"]
            if run["head_branch"] == branch and run["head_sha"] == revision
            and run["event"] == "push" and run["workflow_id"] == workflow["id"]
            and run["repository"]["full_name"].lower() == repo.lower()]
    if not runs:
        return []
    latest = max(runs, key=lambda run: (run["run_number"], run["run_attempt"]))
    job_pages = gh("api", "--paginate", "--slurp",
                   f"{endpoint}/runs/{latest['id']}/attempts/{latest['run_attempt']}/jobs?per_page=100")
    return evidence(latest, [job for page in job_pages for job in page["jobs"]], revision)
