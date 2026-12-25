"""Rebuild the public-data splits and check both original study locks."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from locked import extend

for folder in ("runs", "data", "fase2/data", "fase2/logs", "fase2/results", "fase2/runs", "fase2/output/pdf"):
    Path(folder).mkdir(exist_ok=True, parents=True)
held = Path("data/heldout.json")
expected = json.dumps(extend(), indent=2)
if held.exists() and held.read_text() != expected:
    raise ValueError("Existing holdout differs from the frozen split")
if not held.exists():
    held.write_text(expected)
subprocess.run([sys.executable, "fase2/design.py"], check=True)
one, two = [json.loads(Path(f).read_text()) for f in ("lock.json", "fase2/lock.json")]
for mapping in (one["config"]["files"], one["files"], two["files"]):
    for name, digest in mapping.items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Hash mismatch for {name}")
print("Both study locks verified.")
