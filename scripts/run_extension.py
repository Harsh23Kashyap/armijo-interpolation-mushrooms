"""Sealed evaluation run: seeds 0, 1, 2. Refuses to start if the seal is broken or results exist."""
import json
import os
import statistics
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(PKG, "..", "..", "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
from prt import integrity
import extension

SEEDS = [0, 1, 2]
OUT = os.path.join(PKG, "results", "extension", "output.json")
RUN = os.path.join(PKG, "results", "extension-run.json")
PROGRESS = os.path.join(PKG, "results", "extension", "progress.jsonl")


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit("seal check failed: " + "; ".join(broken))
    for path in (OUT, RUN):
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
    started = time.time()
    os.makedirs(os.path.dirname(PROGRESS), exist_ok=True)
    res = extension.evaluate(SEEDS, progress=lambda r: integrity.append_progress(PROGRESS, r))
    ds = [r["D"] for r in res["rows"]]
    res["D_mean"] = statistics.mean(ds)
    res["D_sd"] = statistics.stdev(ds)
    res["D_min"] = min(ds)
    res["seeds"] = SEEDS
    with integrity.open_new(OUT) as f:
        json.dump(res, f, indent=1)
    with integrity.open_new(RUN) as f:
        json.dump({"ran": True, "exit_code": 0, "seconds": round(time.time() - started, 1),
                   "outputs": ["results/extension/output.json", "results/extension/progress.jsonl"]}, f, indent=1)
    print(json.dumps({"D_mean": res["D_mean"], "D_sd": res["D_sd"], "D_min": res["D_min"]}))


if __name__ == "__main__":
    main()
