"""Run the numbered verifiers and print a short completion report."""

import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
scripts = sorted(root.glob("[0-9][0-9]-*/verify.py"))
if not scripts:
    raise SystemExit("No numbered claim verifiers found")
for script in scripts:
    subprocess.run([sys.executable, "-B", str(script)], cwd=script.parent, check=True)
    report = script.parent / ("results/summary.md" if script.parent.name == "01-land-and-sea" else "results.md")
    if not report.is_file():
        raise SystemExit(f"No report from {script.parent.name}")
    print(f"Verified workflow for {script.parent.name}", flush=True)
print(f"Ran {len(scripts)} numbered folders.")
subprocess.run([sys.executable, "-B", str(root / "00-tools" / "build_catalog.py")], check=True)
