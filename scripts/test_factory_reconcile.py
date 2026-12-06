import unittest
from factory_reconcile import classify,evidence

class ReconcileTests(unittest.TestCase):
    def test_stack(self):
        p={"mergedAt":"today","mergeCommit":{"oid":"abc"},"baseRefName":"stack"}
        self.assertEqual(classify(p,"main",lambda *a:False),"verify-content")
        self.assertEqual(classify(p,"main",lambda *a:True),"integrated")
    def test_evidence(self):
        run={"head_sha":"abc","event":"push","status":"completed","conclusion":"success","html_url":"run"}
        names=["Verify the event revision","Factory coordination regressions","Syntax and regression tests","Mocked Chromium fixture","Package runtime files and validate version","Install packaged extension in isolated Chromium"]
        jobs=[{"name":"test-and-package","conclusion":"success","steps":[{"name":n,"conclusion":"success"} for n in names]}]
        self.assertEqual({e["level"] for e in evidence(run,jobs,"abc")},{"unit","mocked","isolated","packaged","integration"})
        self.assertEqual(evidence(run,jobs,"wrong"),[])
        jobs[0]["steps"].pop()
        self.assertEqual(evidence(run,jobs,"abc"),[])
        run["event"]="pull_request"
        self.assertEqual(evidence(run,jobs,"abc"),[])
if __name__=="__main__": unittest.main()
