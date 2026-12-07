"""Run the sealed evaluation once inside prt.integrity.run_with_receipt and keep the receipt."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
CMD = [PY, "-W", "ignore::RuntimeWarning", os.path.join(PKG, "scripts", "run_extension.py")]
INPUTS = [os.path.join(PKG, rel) for rel in ("src/sls_kernel.py", "src/extension.py", "scripts/run_extension.py", "PROTOCOL.md")]

rec = integrity.run_with_receipt(CMD, os.path.join(PKG, "results", "receipts", "extension-eval.json.gz"),
                                 cwd=PKG, timeout=1800, inputs=INPUTS)
print(json.dumps({"returncode": rec["returncode"], "seconds": rec["seconds"], "timed_out": rec["timed_out"]}))
print(rec["stdout"][-2000:])
print(rec["stderr"][-2000:], file=sys.stderr)
sys.exit(0 if rec["returncode"] == 0 else 1)
