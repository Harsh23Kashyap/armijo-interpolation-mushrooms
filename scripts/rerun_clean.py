"""Clean rerun of the sealed evaluation into results/rerun/ (bytecode off, existing venv).

Runs both methods and both lambda arms on seeds 0, 1, 2, then compares against
results/extension/output.json with the PROTOCOL.md rerun tolerance (D within 0.01 decades per seed).
Writes results/rerun/output.json and results/rerun.json; refuses to overwrite either.
"""
import json
import os
import statistics
import sys
import time

sys.dont_write_bytecode = True
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity
import extension

SEEDS = [0, 1, 2]
NEW = os.path.join(PKG, "results", "rerun", "output.json")
PROGRESS = os.path.join(PKG, "results", "rerun", "progress.jsonl")
FIRST = os.path.join(PKG, "results", "extension", "output.json")
RECORD = os.path.join(PKG, "results", "rerun.json")
D_TOL = 0.01
REL_TOL = 1e-6


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit("seal check failed: " + "; ".join(broken))
    for p in (NEW, RECORD):
        if os.path.exists(p):
            sys.exit(f"refusing to overwrite {p}")
    os.makedirs(os.path.dirname(NEW), exist_ok=True)
    t0 = time.time()
    res = extension.evaluate(SEEDS, progress=lambda r: integrity.append_progress(PROGRESS, r))
    ds = [r["D"] for r in res["rows"]]
    res.update(D_mean=statistics.mean(ds), D_sd=statistics.stdev(ds), D_min=min(ds), seeds=SEEDS)
    with integrity.open_new(NEW) as f:
        json.dump(res, f, indent=1)
    secs = round(time.time() - t0, 1)

    first = json.load(open(FIRST))
    compared, diffs = [], []

    def cmp(path, a, b, tol, mode):
        compared.append(path)
        bad = abs(a - b) > tol if mode == "abs" else abs(a - b) > tol * max(abs(a), abs(b), 1e-300)
        if bad or a is None or b is None:
            diffs.append({"field": path, "first": a, "rerun": b})

    for i, (ra, rb) in enumerate(zip(first["rows"], res["rows"])):
        if ra["seed"] != rb["seed"]:
            diffs.append({"field": f"rows[{i}].seed", "first": ra["seed"], "rerun": rb["seed"]})
        cmp(f"rows[{i}].D", ra["D"], rb["D"], D_TOL, "abs")
        for lam in ("0.0", "1e-06"):
            for k in ("armijo_final", "adam_final", "gap_armijo", "gap_adam", "advantage_decades",
                      "armijo_end_noise", "armijo_mean_step", "armijo_train_acc", "adam_train_acc"):
                cmp(f"rows[{i}].{lam}.{k}", ra[lam][k], rb[lam][k], REL_TOL, "rel")
    for k in ("D_mean", "D_sd", "D_min"):
        cmp(k, first[k], res[k], D_TOL, "abs")
    cmp("f_star.1e-06", first["f_star"]["1e-06"], res["f_star"]["1e-06"], REL_TOL, "rel")
    exact = res["seeds"] == first["seeds"] and res["solver"]["1e-06"]["iters"] == first["solver"]["1e-06"]["iters"]
    compared += ["seeds", "solver.1e-06.iters"]
    if not exact:
        diffs.append({"field": "seeds or solver.1e-06.iters", "first": [first["seeds"], first["solver"]["1e-06"]["iters"]],
                      "rerun": [res["seeds"], res["solver"]["1e-06"]["iters"]]})
    max_d = max(abs(a["D"] - b["D"]) for a, b in zip(first["rows"], res["rows"]))
    record = {
        "label": "clean rerun",
        "environment": "same locked venv (environment/.venv from uv.lock, numpy 2.1.3, CPython 3.13); no new build; "
                       "PYTHONDONTWRITEBYTECODE=1, python -B, sys.dont_write_bytecode, __pycache__ removed before the run; "
                       "the producer keeps no result cache, kernel and f* recomputed from the raw dataset",
        "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                     "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 "
                     "./environment/.venv/bin/python -B "
                     "-W ignore::RuntimeWarning ./scripts/rerun_clean.py"],
        "rerun_outputs": ["results/rerun/output.json", "results/rerun/progress.jsonl"],
        "methods_rerun": ["SGD + Armijo", "Adam"], "arms_rerun": ["lambda 0 (control)", "lambda 1e-6"], "seeds": SEEDS,
        "compared": compared,
        "excluded_fields": ["progress t timestamps", "run seconds"],
        "tolerances": {"rows[*].D, D_mean, D_sd, D_min": f"absolute {D_TOL} decades (PROTOCOL.md Rerun tolerance)",
                       "per-run finals, gaps, A, noise, step, accuracy, f*": f"relative {REL_TOL}",
                       "seeds, solver iterations": "exact"},
        "max_abs_D_difference": max_d,
        "rerun_seconds": secs,
        "matched": not diffs,
        "differences": diffs,
    }
    with integrity.open_new(RECORD) as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "max_abs_D_difference": max_d, "compared": len(compared),
                      "differences": len(diffs), "D_mean": res["D_mean"]}))


if __name__ == "__main__":
    main()
