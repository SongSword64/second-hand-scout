import unittest
from factory_review import pending,disposition,acceptance,discover
from unittest.mock import patch
from factory_resources import summarize
from factory_proposals import intervention
class ReviewTests(unittest.TestCase):
    def test_late_and_edited(self):
        c={"id":1,"updated_at":"a"}
        d=disposition(c,"sha","no-op","already fixed","PR")
        self.assertEqual(pending([c],[d],"sha"),[])
        self.assertEqual(len(pending([dict(c,updated_at="b")],[d],"sha")),1)
        self.assertEqual(len(pending([c],[d],"new")),1)
    def test_discover_pagination_and_failure(self):
        with patch("factory_review.gh", return_value=[[{"id": 1}], [{"id": 2}]]) as api:
            self.assertEqual(discover("owner/repo"), [{"id": 1}, {"id": 2}])
            api.assert_called_once_with("api", "--paginate", "--slurp",
                                        "repos/owner/repo/pulls/comments?per_page=100")
            api.side_effect = RuntimeError("unavailable")
            with self.assertRaisesRegex(RuntimeError, "unavailable"):
                discover("owner/repo")

    def test_acceptance(self):
        with self.assertRaises(ValueError): acceptance([{"status":"verified"}])
        self.assertFalse(acceptance([{"status":"blocked"}])["close_candidate"])
    def test_nonfinite(self):
        for v in (float("nan"),float("inf")):
            with self.assertRaises(ValueError): summarize([{"tokens":v}])
            with self.assertRaises(ValueError): intervention([{"category":"relay","seconds":v}])
