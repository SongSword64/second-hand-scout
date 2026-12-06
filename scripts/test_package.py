"""Verify that checkout line endings do not change the runtime package."""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
VERSION = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["version"]
ARCHIVE_NAME = f"second-hand-scout-v{VERSION}.zip"

with ZipFile(ROOT / "dist" / ARCHIVE_NAME) as original:
    runtime_members = original.namelist()
    assert all(member.compress_type == ZIP_STORED for member in original.infolist())

with TemporaryDirectory(prefix="second-hand-scout-package-") as directory:
    checkout = Path(directory)
    (checkout / "scripts").mkdir()
    shutil.copyfile(ROOT / "scripts/package.py", checkout / "scripts/package.py")
    outputs = []
    for newline in (b"\n", b"\r\n"):
        for member in runtime_members:
            target = checkout / member
            target.parent.mkdir(parents=True, exist_ok=True)
            data = (ROOT / member).read_bytes()
            if target.suffix != ".png":
                data = data.replace(b"\r\n", b"\n").replace(b"\n", newline)
            target.write_bytes(data)
        subprocess.run([sys.executable, str(checkout / "scripts/package.py")], check=True, capture_output=True)
        archive = checkout / "dist" / ARCHIVE_NAME
        outputs.append((archive.read_bytes(), archive.with_suffix(".zip.sha256").read_bytes()))

assert outputs[0] == outputs[1], "LF and CRLF checkouts produced different release packages"
print("Package reproducibility passed for LF and CRLF checkouts.")
