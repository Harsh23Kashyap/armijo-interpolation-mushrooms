"""Independent validator for the sealed extension run.

Reads only raw outputs, the seal, the receipt, the dataset and the rules in PROTOCOL.md.
Does not import any module from src/ or scripts/.
Usage: python3 validate/validate_extension.py [--write]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "results/extension/output.json"
PROGRESS = "results/extension/progress.jsonl"
FREEZE = "results/freeze.json"
RECEIPT = "results/receipts/extension-eval.json.gz"
DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "libsvm", "mushrooms")
DATA_SHA = "f39a4eb628dc61a7d43760815b061c9e497aa728ce1ad8bde57a09ef6043b538"
SEEDS = [0, 1, 2]
LAMS = ["0.0", "1e-06"]
N_TOTAL, N_TRAIN, N_TEST = 8124, 6499, 1625
REL = 1e-9


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def close(a, b, rel=REL):
    return a is not None and b is not None and math.isclose(a, b, rel_tol=rel, abs_tol=1e-15)


def check_output(res, progress):
    """Return (checks, recomputed) for one output dict and its progress rows."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows = res.get("rows", [])
    add("seeds field equals protocol cohort [0, 1, 2]", res.get("seeds") == SEEDS, str(res.get("seeds")))
    add("row seeds in protocol order", [r.get("seed") for r in rows] == SEEDS, str([r.get("seed") for r in rows]))
    add("lambda list equals protocol arms", [str(x) for x in res.get("lambdas", [])] == LAMS, str(res.get("lambdas")))
    add("f*(0) is 0", res["f_star"].get("0.0") == 0.0, str(res["f_star"].get("0.0")))
    fs = res["f_star"].get("1e-06")
    solver = res["solver"]["1e-06"]
    add("f*(1e-6) solver converged (grad_sq <= 1e-8)", solver["grad_sq"] <= 1e-8, f"grad_sq {solver['grad_sq']:.3e}, iters {solver['iters']}")

    ds = []
    for r in rows:
        s = r.get("seed")
        a = {}
        for lam in LAMS:
            arm = r[lam]
            f = res["f_star"][lam]
            g_arm = arm["armijo_final"] - f
            g_adam = arm["adam_final"] - f
            vals = [arm["armijo_final"], arm["adam_final"], g_arm, g_adam]
            add(f"seed {s} lam {lam}: finite values", all(math.isfinite(v) for v in vals))
            add(f"seed {s} lam {lam}: finals at or above f*", g_arm >= 0 and g_adam >= 0, f"gaps {g_arm:.4e}, {g_adam:.4e}")
            add(f"seed {s} lam {lam}: gap_armijo = final - f*", close(g_arm, arm["gap_armijo"]))
            add(f"seed {s} lam {lam}: gap_adam = final - f*", close(g_adam, arm["gap_adam"]))
            a[lam] = math.log10(g_adam / g_arm) if g_arm > 0 and g_adam > 0 else float("nan")
            add(f"seed {s} lam {lam}: A recomputed", close(a[lam], arm["advantage_decades"]), f"{a[lam]:.6f}")
            for k in ("armijo_train_acc", "adam_train_acc"):
                add(f"seed {s} lam {lam}: {k} in [0, 1]", 0.0 <= arm[k] <= 1.0, str(arm[k]))
        d = a["0.0"] - a["1e-06"]
        ds.append(d)
        add(f"seed {s}: D = A(0) - A(1e-6)", close(d, r["D"]), f"{d:.6f}")
        lo, hi = r["0.0"], r["1e-06"]
        ratio = hi["armijo_end_noise"] / lo["armijo_end_noise"] if lo["armijo_end_noise"] > 0 else float("inf")
        add(f"seed {s}: mechanism noise ratio >= 100", ratio >= 100, f"{ratio:.3e}")
        add(f"seed {s}: mean accepted step smaller at 1e-6", hi["armijo_mean_step"] < lo["armijo_mean_step"],
            f"{hi['armijo_mean_step']:.4g} < {lo['armijo_mean_step']:.4g}")

    n = len(ds)
    mean = statistics.mean(ds) if n else float("nan")
    sd = statistics.stdev(ds) if n > 1 else float("nan")
    mn = min(ds) if n else float("nan")
    add("D_mean recomputed", close(mean, res.get("D_mean")), f"{mean:.6f}")
    add("D_sd recomputed", close(sd, res.get("D_sd")), f"{sd:.6f}")
    add("D_min recomputed", close(mn, res.get("D_min")), f"{mn:.6f}")

    add("progress rows count equals seed count", len(progress) == len(SEEDS), f"{len(progress)} of {len(SEEDS)}")
    add("progress seeds and D match output rows",
        [(p.get("seed"), round(p.get("D", float("nan")), 12)) for p in progress]
        == [(r.get("seed"), round(r.get("D", float("nan")), 12)) for r in rows])

    meets = sum(1 for d in ds if d >= 1.0)
    discordant = sum(1 for d in ds if (d > 0) != (mean > 0))
    mech_ok = all(c["ok"] for c in checks if "mechanism" in c["name"] or "mean accepted step" in c["name"])
    if meets == len(SEEDS) and n == len(SEEDS) and mech_ok and discordant == 0:
        decision = "supported"
    elif abs(mean) < 0.5:
        decision = "tie"
    elif mean < -0.5:
        decision = "contradicted"
    else:
        decision = "inconclusive"
    recomputed = {"primary_endpoint": mean, "D_per_seed": dict(zip([str(r.get("seed")) for r in rows], ds)),
                  "D_sd": sd, "D_min": mn, "seeds_meeting_target": f"{meets} of {n}",
                  "discordant_seeds": discordant, "decision": decision}
    return checks, recomputed


def file_checks():
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    freeze = json.load(open(os.path.join(PKG, FREEZE)))
    bad = [p for p, h in freeze["files"].items() if sha(os.path.join(PKG, p)) != h]
    add("seal: sealed files match freeze.json", not bad, f"{len(freeze['files']) - len(bad)} of {len(freeze['files'])} match")
    rec = json.load(gzip.open(os.path.join(PKG, RECEIPT)))
    rbad = [p for p, h in rec["input_sha256"].items() if sha(p) != h or freeze["files"].get(os.path.relpath(p, PKG)) != h]
    add("receipt: input hashes match files and seal", not rbad, f"{len(rec['input_sha256']) - len(rbad)} of {len(rec['input_sha256'])}")
    add("receipt: exit code 0, not timed out", rec["returncode"] == 0 and not rec["timed_out"])
    out = json.load(open(os.path.join(PKG, OUT)))
    so = json.loads(rec["stdout"].strip().splitlines()[-1])
    add("receipt stdout summary equals output.json", all(so[k] == out[k] for k in ("D_mean", "D_sd", "D_min")))
    add("dataset sha256 matches protocol", sha(DATA) == DATA_SHA)
    with open(DATA) as f:
        labels = [ln.split(None, 1)[0] for ln in f if ln.strip()]
    n = len(labels)
    n_test = math.ceil(0.2 * n)
    add("dataset row count 8124", n == N_TOTAL, str(n))
    add("unshuffled split 6499 train, 1625 test", (n - n_test, n_test) == (N_TRAIN, N_TEST), f"{n - n_test}, {n_test}")
    add("binary labels", len(set(labels)) == 2, str(sorted(set(labels))))
    return checks


def corruptions(res, progress):
    def reorder(r, p):
        r["rows"] = [r["rows"][1], r["rows"][0], r["rows"][2]]
        return r, p

    def score(r, p):
        r["rows"][1]["1e-06"]["adam_final"] *= 1.01
        return r, p

    def membership(r, p):
        r["rows"][2]["seed"] = 1002
        return r, p

    def label_flip(r, p):
        row = r["rows"][0]
        row["0.0"], row["1e-06"] = row["1e-06"], row["0.0"]
        return r, p

    def drop_seed(r, p):
        r["rows"] = r["rows"][:2]
        return r, p

    tests = [("reorder seed rows", reorder), ("change one Adam final score by 1%", score),
             ("swap seed 2 for a development seed", membership), ("flip lambda arm labels on seed 0", label_flip),
             ("drop one seed", drop_seed)]
    out = []
    for name, fn in tests:
        r, p = fn(copy.deepcopy(res), copy.deepcopy(progress))
        try:
            checks, _ = check_output(r, p)
            rejected = not all(c["ok"] for c in checks)
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            rejected = True
        out.append({"name": name, "rejected": rejected})
    return out


def main():
    res = json.load(open(os.path.join(PKG, OUT)))
    progress = [json.loads(ln) for ln in open(os.path.join(PKG, PROGRESS)) if ln.strip()]
    checks, recomputed = check_output(res, progress)
    checks += file_checks()
    corr = corruptions(res, progress)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {p: sha(os.path.join(PKG, p)) for p in (OUT, PROGRESS, FREEZE, RECEIPT, "PROTOCOL.md")},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in corr),
        "checks": checks,
        "corruption_tests": corr,
        "recomputed": recomputed,
    }
    print(json.dumps({"passed": record["passed"], "checks_ok": f"{sum(c['ok'] for c in checks)} of {len(checks)}",
                      "corruptions_rejected": f"{sum(t['rejected'] for t in corr)} of {len(corr)}",
                      "recomputed": recomputed}, indent=1))
    if "--write" in sys.argv:
        path = os.path.join(PKG, "results", "extension-validation.json")
        with open(path, "x") as f:
            json.dump(record, f, indent=1)
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
