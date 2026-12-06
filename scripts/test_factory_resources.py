import unittest
from factory_resources import summarize
class ResourceTests(unittest.TestCase):
    def test_missing_and_dedup(self):
        r=summarize([{"tokens":10,"accepted":True,"outcome_id":"a"},{"accepted":True,"outcome_id":"a"}])
        self.assertEqual(r["tokens"],{"observed_total":10,"observed":1,"missing":1})
        self.assertIsNone(r["cost_usd"]["observed_total"])
        self.assertEqual(r["accepted_outcomes"],1)
if __name__=="__main__": unittest.main()
