"""Discriminating-power check on development seeds 1000 to 1002 (before the seal)."""
import json
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import extension

OUT = os.path.join(PKG, "results", "dev-power.json")
if os.path.exists(OUT):
    sys.exit(f"refusing to overwrite {OUT}")
res = extension.evaluate([1000, 1001, 1002])
ds = [r["D"] for r in res["rows"]]
res["D_mean"] = statistics.mean(ds)
res["D_sd"] = statistics.stdev(ds)
with open(OUT, "x") as f:
    json.dump(res, f, indent=1)
print(json.dumps({k: res[k] for k in ("f_star", "noise_at_f_star", "D_mean", "D_sd")}))
for r in res["rows"]:
    print(r["seed"], {k: {kk: r[k][kk] for kk in ("gap_armijo", "gap_adam", "advantage_decades", "armijo_end_noise", "armijo_mean_step")} for k in ("0.0", "1e-06")})
