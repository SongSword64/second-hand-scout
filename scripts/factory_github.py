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


def thread_states(repo, number, *, page_size=100):
    owner, name = repo.split("/")
    fields = """
      id isResolved isOutdated
      comments(first:$pageSize,after:$commentCursor) {
        totalCount
        pageInfo { hasNextPage endCursor }
        nodes { databaseId }
      }
    """
    query = """
    query($owner:String!, $name:String!, $number:Int!, $pageSize:Int!, $endCursor:String,
          $commentCursor:String) {
      repository(owner:$owner,name:$name) {
        pullRequest(number:$number) {
          reviewThreads(first:100,after:$endCursor) {
            pageInfo { hasNextPage endCursor }
            totalCount
            nodes { FIELDS }
          }
        }
      }
    }""".replace("FIELDS", fields)
    next_comments = """
    query($id:ID!, $pageSize:Int!, $commentCursor:String!) {
      node(id:$id) { ... on PullRequestReviewThread { FIELDS } }
    }""".replace("FIELDS", fields)
    responses = gh("api", "graphql", "--paginate", "--slurp", "-f", f"query={query}",
                   "-f", f"owner={owner}", "-f", f"name={name}", "-F", f"number={number}",
                   "-F", f"pageSize={page_size}")
    if not responses or any(response.get("errors") for response in responses):
        raise ValueError(f"Incomplete review thread response on PR #{number}")
    connections = [response["data"]["repository"]["pullRequest"]["reviewThreads"]
                   for response in responses]
    threads = [thread for connection in connections for thread in connection["nodes"]]
    thread_ids = {thread["id"] for thread in threads}
    if (connections[-1]["pageInfo"]["hasNextPage"] or len(threads) != len(thread_ids)
            or any(connection["totalCount"] != len(threads) for connection in connections)):
        raise ValueError(f"Incomplete or inconsistent review thread pagination on PR #{number}")

    result = {}
    for thread in threads:
        thread_id = thread["id"]
        state = {"resolved": thread["isResolved"], "outdated": thread["isOutdated"]}
        comments = thread["comments"]
        expected = comments["totalCount"]
        cursors = set()
        ids = set()
        while True:
            ids.update(comment["databaseId"] for comment in comments["nodes"])
            if comments["totalCount"] != expected or None in ids:
                raise ValueError(f"Inconsistent comment data in review thread {thread_id}")
            page = comments["pageInfo"]
            if not page["hasNextPage"]:
                break
            cursor = page["endCursor"]
            if not cursor or cursor in cursors or not comments["nodes"]:
                raise ValueError(f"Missing or repeated comment cursor in review thread {thread_id}")
            cursors.add(cursor)
            response = gh("api", "graphql", "-f", f"query={next_comments}",
                          "-f", f"id={thread_id}", "-F", f"pageSize={page_size}",
                          "-f", f"commentCursor={cursor}")
            next_thread = response.get("data", {}).get("node")
            if (response.get("errors") or not next_thread or next_thread["id"] != thread_id
                    or next_thread["isResolved"] != state["resolved"]
                    or next_thread["isOutdated"] != state["outdated"]):
                raise ValueError(f"Missing or changed review thread {thread_id}")
            comments = next_thread["comments"]
        if len(ids) != expected or result.keys() & ids:
            raise ValueError(f"Incomplete or conflicting comment IDs in review thread {thread_id}")
        result.update(dict.fromkeys(ids, state))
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
