import json
import tempfile
import unittest
from pathlib import Path
from factory_store import apply

class StoreTests(unittest.TestCase):
    def test_atomic_update_and_conflicts(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"mission.json"
            p.write_text(json.dumps({"remaining_attempts":2,"tasks":[{"id":"a","state":"ready","scope":["docs"]}]}))
            apply(p,0,"claim","a","worker",1)
            self.assertEqual(json.loads(p.read_text())["version"],1)
            before=p.read_bytes()
            with self.assertRaises(ValueError):
                apply(p,0,"heartbeat","a","worker",2)
            self.assertEqual(p.read_bytes(),before)
            lock=p.with_name(p.name+".lock")
            lock.touch()
            with self.assertRaises(FileExistsError):
                apply(p,1,"heartbeat","a","worker",2)
            self.assertTrue(lock.exists())
            self.assertEqual(p.read_bytes(),before)
if __name__=="__main__": unittest.main()
