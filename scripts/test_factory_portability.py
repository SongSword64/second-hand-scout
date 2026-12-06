"""Verify portable Factory primitives from a clean directory without product files."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class PortabilityTests(unittest.TestCase):
    def test_factory_primitives_run_without_project_files(self):
        components = ("mission", "store", "proposals", "shadow", "resources")
        source = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp)
            for component in components:
                for prefix in ("factory_", "test_factory_"):
                    name = prefix + component + ".py"
                    shutil.copyfile(source / name, clean / name)
            result = subprocess.run(
                [sys.executable, "-I", "-S", "-m", "unittest", "discover", "-s", str(clean)],
                cwd=clean, capture_output=True, encoding="utf-8", timeout=30, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
