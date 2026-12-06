import unittest
from unittest.mock import patch

from factory_github import ci, reviews, thread_states


class GitHubEvidenceTests(unittest.TestCase):
    def test_nested_review_thread_pagination(self):
        def thread(ids, cursor=None, count=4, **fields):
            return {**{"id": "thread-node", "isResolved": True, "isOutdated": False, **fields},
                    "comments": {"totalCount": count,
                                 "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
                                 "nodes": [{"databaseId": number} for number in ids]}}

        def outer(item, *, more=False, count=2):
            connection = {"nodes": [item], "totalCount": count, "pageInfo": {"hasNextPage": more}}
            return {"data": {"repository": {"pullRequest": {"reviewThreads": connection}}}}

        first = outer(thread([1, 2], "cursor-1"), more=True)
        last = outer(thread([5], count=1, id="second-thread", isResolved=False, isOutdated=True))
        second = {"data": {"node": thread([2, 3], "cursor-2")}}
        final = {"data": {"node": thread([4])}}
        with patch("factory_github.gh", side_effect=[[first, last], second, final]) as api:
            expected = {number: {"resolved": True, "outdated": False} for number in range(1, 5)}
            expected[5] = {"resolved": False, "outdated": True}
            self.assertEqual(thread_states("owner/repo", 2), expected)
            self.assertIn("--paginate", api.call_args_list[0].args)
            self.assertIn("id=thread-node", api.call_args_list[1].args)
            self.assertIn("commentCursor=cursor-1", api.call_args_list[1].args)
            self.assertIn("commentCursor=cursor-2", api.call_args_list[2].args)

        for pages in ([first], [first, outer(thread([5], count=1))],
                      [first, outer(thread([5], count=1, id="second-thread"), count=3)]):
            with self.subTest(pages=pages), patch("factory_github.gh", return_value=pages) as api:
                with self.assertRaisesRegex(ValueError, "thread pagination"):
                    thread_states("owner/repo", 2)
                api.assert_called_once()

        failures = [
            ({"data": {"node": thread([2])}}, ValueError),
            ({"data": {"node": thread([3], "cursor-1")}}, ValueError),
            ({"data": {"node": thread([3, 4], count=5)}}, ValueError),
            ({"data": {"node": None}, "errors": [{"message": "missing page"}]}, ValueError),
            ({"data": {"node": thread([3, 4], id="different-thread")}}, ValueError),
            ({"data": {"node": thread([3, 4], isResolved=False)}}, ValueError),
            ({"data": {"node": thread([3, 4], isOutdated=True)}}, ValueError),
            (RuntimeError("API unavailable"), RuntimeError),
        ]
        for page, error in failures:
            with self.subTest(page=page), patch("factory_github.gh", side_effect=[[first, last], page]):
                with self.assertRaises(error):
                    thread_states("owner/repo", 2)

    def test_ci_bindings_pagination_and_latest_attempt(self):
        repo = "owner/repo"
        run = {"head_sha": "head", "head_branch": "main", "event": "push",
               "repository": {"full_name": repo}, "workflow_id": 12, "id": 1,
               "run_number": 1, "run_attempt": 1, "status": "completed",
               "conclusion": "success", "html_url": "https://github.com/owner/repo/actions/runs/1"}
        job = {"name": "test-and-package", "conclusion": "success", "steps": [
            {"name": name, "conclusion": "success"} for name in (
                "Verify the event revision", "Factory coordination regressions",
                "Syntax and regression tests", "Mocked Chromium fixture",
                "Package runtime files and validate version",
                "Install packaged extension in isolated Chromium",
            )
        ]}
        wrong = {"head_sha": "other", "head_branch": "other", "event": "pull_request",
                 "repository": {"full_name": "owner/fork"}, "workflow_id": 13}
        for key, value in wrong.items():
            with self.subTest(key=key), patch("factory_github.gh", side_effect=[
                {"id": 12}, [{"workflow_runs": []}, {"workflow_runs": [dict(run, **{key: value})]}]
            ]) as api:
                self.assertEqual(ci(repo, "main", "head"), [])
                self.assertEqual(api.call_count, 2)

        with patch("factory_github.gh", side_effect=[
            {"id": 12}, [{"workflow_runs": []}, {"workflow_runs": [run]}],
            [{"jobs": []}, {"jobs": [job]}],
        ]) as api:
            self.assertEqual({e["level"] for e in ci(repo, "main", "head")},
                             {"unit", "mocked", "isolated", "packaged", "integration"})
            self.assertIn("--paginate", api.call_args_list[1].args)
            self.assertIn("--paginate", api.call_args_list[2].args)

        for status, conclusion in (("completed", "failure"), ("in_progress", None)):
            newest = dict(run, run_attempt=2, status=status, conclusion=conclusion)
            with patch("factory_github.gh", side_effect=[
                {"id": 12}, [{"workflow_runs": [run]}, {"workflow_runs": [newest]}],
                [{"jobs": [job]}],
            ]) as api:
                self.assertEqual(ci(repo, "main", "head"), [])
                self.assertIn("/attempts/2/", api.call_args.args[-1])

    def test_restored_inline_text_still_invalidates_prior_disposition(self):
        base = {"id": 1, "pull_request_url": "https://api.github.com/repos/owner/repo/pulls/2",
                "body": "original", "html_url": "https://github.com/owner/repo/pull/2",
                "updated_at": "first", "user": {"login": "reviewer"}}
        with patch("factory_github.discover", side_effect=[[base], [dict(base, updated_at="later")]]), \
             patch("factory_github.thread_states", return_value={1: {"resolved": False}}), \
             patch("factory_github.pages", return_value=[]):
            original = reviews("owner/repo", [2])[0]
            restored = reviews("owner/repo", [2])[0]
        self.assertEqual(original["body"], restored["body"])
        self.assertNotEqual(original["updated_at"], restored["updated_at"])


if __name__ == "__main__":
    unittest.main()
