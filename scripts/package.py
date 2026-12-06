"""Build a deterministic runtime-only Chrome extension ZIP."""
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
version = manifest["version"]
assert manifest["manifest_version"] == 3
assert re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}", version)
if len(sys.argv) > 1:
    assert sys.argv[1] == "v" + version, "Tag and manifest version differ"
# Data attribution is required in the distributed package.
text_runtime = ["manifest.json", "background.js", "collect.js", "core.js", "extract.js",
                "geo.js", "popup.html", "popup.js", "style.css", "LICENSE", "SOFTWARE-NOTICE.txt",
                "DATA-NOTICE.txt", "icons/scout.svg"]
binary_runtime = [p.relative_to(root).as_posix() for p in sorted((root / "icons").glob("*.png"))]
runtime = text_runtime + binary_runtime
required = [manifest["background"]["service_worker"], manifest["side_panel"]["default_path"]]
required += list(manifest["icons"].values()) + list(manifest["action"]["default_icon"].values())
assert set(required) <= set(runtime)
html = (root / manifest["side_panel"]["default_path"]).read_text(encoding="utf-8")
for src in re.findall(r'<(?:script|img)\b[^>]*\bsrc="([^"]+)"', html):
    assert src in runtime, f"Unpackaged asset: {src}"
for href in re.findall(r'<link\b[^>]*\bhref="([^"]+)"', html):
    assert href in runtime, f"Unpackaged stylesheet: {href}"
out = root / "dist"
out.mkdir(exist_ok=True)
archive = out / f"second-hand-scout-v{version}.zip"
# Store the small runtime files directly so differing zlib builds cannot alter the ZIP.
with ZipFile(archive, "w", ZIP_STORED) as z:
    for name in sorted(runtime):
        info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
        info.create_system = 3  # external_attr stores Unix file mode bits
        info.external_attr = 0o100644 << 16
        data = (root / name).read_bytes()
        if name in text_runtime:
            data = data.replace(b"\r\n", b"\n")
        z.writestr(info, data)
with ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist()) == set(runtime)
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix(".zip.sha256").write_bytes(f"{digest}  {archive.name}\n".encode("ascii"))
print(archive.name, digest)
