"""Development-slice baseline: SGD + Armijo against Adam on mushrooms, sigma 0.5, seeds 1000 to 1002."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import sls_kernel as sk

DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "libsvm", "mushrooms")
ETA_MAX = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
OUT = os.path.join(PKG, "results", sys.argv[2] if len(sys.argv) > 2 else "baseline-dev.json")
SEEDS = [1000, 1001, 1002]

if os.path.exists(OUT):
    sys.exit(f"refusing to overwrite {OUT}")
X, y = sk.load_libsvm(DATA)
Xtr, ytr, _, _ = sk.split_unshuffled(X, y)
t0 = time.time()
K = sk.rbf_kernel(Xtr, Xtr, 0.5)
rows = []
for seed in SEEDS:
    for method in ("armijo", "adam"):
        r = sk.run(K, ytr, method, seed, eta_max=ETA_MAX)
        rows.append({"seed": seed, "method": method, "losses": r["losses"], "train_acc": r["train_acc"],
                     "mean_step": (sum(r["steps"]) / len(r["steps"])) if r["steps"] else None})
        print(seed, method, r["losses"][-1], r["train_acc"], flush=True)
with open(OUT, "x") as f:
    json.dump({"sigma": 0.5, "eta_max": ETA_MAX, "seeds": SEEDS, "n_train": len(ytr), "seconds": round(time.time() - t0, 1), "runs": rows}, f)
