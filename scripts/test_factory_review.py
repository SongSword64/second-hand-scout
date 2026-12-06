import unittest
from factory_review import pending,disposition,acceptance
from factory_resources import summarize
from factory_proposals import intervention
class ReviewTests(unittest.TestCase):
    def test_late_and_edited(self):
        c={"id":1,"updated_at":"a"}
        d=disposition(c,"sha","no-op","already fixed","PR")
        self.assertEqual(pending([c],[d],"sha"),[])
        self.assertEqual(len(pending([dict(c,updated_at="b")],[d],"sha")),1)
        self.assertEqual(len(pending([c],[d],"new")),1)
    def test_acceptance(self):
        with self.assertRaises(ValueError): acceptance([{"status":"verified"}])
        self.assertFalse(acceptance([{"status":"blocked"}])["close_candidate"])
    def test_nonfinite(self):
        for v in (float("nan"),float("inf")):
            with self.assertRaises(ValueError): summarize([{"tokens":v}])
            with self.assertRaises(ValueError): intervention([{"category":"relay","seconds":v}])
