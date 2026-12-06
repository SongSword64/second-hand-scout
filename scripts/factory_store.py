"""Single-machine ledger persistence; no distributed locking or agent dispatch."""
import json
import os
import tempfile
from pathlib import Path
from factory_mission import transition

def apply(path, expected_version, action, task, actor, now, evidence=None):
    path = Path(path).resolve()
    lock = path.with_name(path.name + ".lock")
    # Exclusive creation fails closed; never automatically break a stale lock.
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    tmp = None
    try:
        os.close(fd)
        m = json.loads(path.read_text(encoding="utf-8"))
        if m.get("version", 0) != expected_version:
            raise ValueError("ledger changed; reload before retry")
        transition(m, action, task, actor, now, evidence)
        m["version"] = expected_version + 1
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
            tmp = f.name
            json.dump(m, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        tmp = None
        return m
    finally:
        if tmp is not None:
            os.unlink(tmp)
        lock.unlink()
