"""Interpolation ablation: the SGD + Armijo advantage over Adam with and without an L2 term that breaks interpolation."""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sls_kernel as sk

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "libsvm", "mushrooms")
SIGMA = 0.5
LAMBDAS = (0.0, 1e-6)
ETA_MAX = math.inf


def load_kernel():
    X, y = sk.load_libsvm(DATA)
    Xtr, ytr, _, _ = sk.split_unshuffled(X, y)
    return sk.rbf_kernel(Xtr, Xtr, SIGMA), ytr


def evaluate(seeds, progress=None):
    K, y = load_kernel()
    f_star = {0.0: 0.0}
    noise_star = {0.0: None}
    solver = {}
    for lam in LAMBDAS:
        if lam > 0:
            opt = sk.full_batch_minimum(K, y, lam)
            f_star[lam] = opt["f_star"]
            noise_star[lam] = sk.batch_grad_noise(K, y, opt["w"], lam)
            solver[str(lam)] = {"iters": opt["iters"], "grad_sq": opt["grad_sq"]}
    rows = []
    for seed in seeds:
        rec = {"seed": seed}
        for lam in LAMBDAS:
            arm = sk.run(K, y, "armijo", seed, eta_max=ETA_MAX, lam=lam)
            ada = sk.run(K, y, "adam", seed, lam=lam)
            gap_arm = max(arm["losses"][-1] - f_star[lam], 1e-300)
            gap_ada = max(ada["losses"][-1] - f_star[lam], 1e-300)
            rec[str(lam)] = {
                "armijo_final": arm["losses"][-1], "adam_final": ada["losses"][-1],
                "gap_armijo": gap_arm, "gap_adam": gap_ada,
                "advantage_decades": math.log10(gap_ada / gap_arm),
                "armijo_end_noise": sk.batch_grad_noise(K, y, arm["w"], lam),
                "armijo_mean_step": sum(arm["steps"]) / len(arm["steps"]),
                "armijo_train_acc": arm["train_acc"], "adam_train_acc": ada["train_acc"],
            }
        rec["D"] = rec["0.0"]["advantage_decades"] - rec[str(LAMBDAS[1])]["advantage_decades"]
        rows.append(rec)
        if progress:
            progress({"seed": seed, "D": rec["D"], "t": time.time()})
    return {"sigma": SIGMA, "lambdas": list(LAMBDAS), "f_star": {str(k): v for k, v in f_star.items()},
            "noise_at_f_star": {str(k): v for k, v in noise_star.items()}, "solver": solver, "rows": rows}
