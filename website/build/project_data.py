"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
FILES = {"output": "results/extension/output.json", "validation": "results/extension-validation.json", "rerun": "results/rerun.json"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def seed_row(row, claim_values):
    lam0, lam1 = row["0.0"], row["1e-06"]
    # Display strings use the same rounding as claims.json, and each must appear there.
    shown = {
        "seed": str(row["seed"]),
        "gap_armijo_0": f"{lam0['gap_armijo']:.2e}".replace("e-05", "e-5"),
        "gap_adam_0": f"{lam0['gap_adam']:.3f}",
        "adv_0": f"{lam0['advantage_decades']:.3f}",
        "gap_armijo_1": f"{lam1['gap_armijo']:.4f}",
        "gap_adam_1": f"{lam1['gap_adam']:.3f}",
        "adv_1": f"{lam1['advantage_decades']:.3f}",
        "step_1": f"{lam1['armijo_mean_step']:,.0f}",
        "noise_ratio": f"{lam1['armijo_end_noise'] / lam0['armijo_end_noise']:.2e}".replace("e+0", "e"),
        "D": f"{row['D']:.3f}",
    }
    missing = [f"{k}={v}" for k, v in shown.items() if v not in claim_values]
    assert not missing, f"seed {row['seed']}: values not in claims.json: {missing}"
    raw = {
        "log_gap_armijo_0": math.log10(lam0["gap_armijo"]),
        "log_gap_adam_0": math.log10(lam0["gap_adam"]),
        "log_gap_armijo_1": math.log10(lam1["gap_armijo"]),
        "log_gap_adam_1": math.log10(lam1["gap_adam"]),
        "D": row["D"],
    }
    return {"shown": shown, "raw": raw, "evidence": [f"{FILES['output']}#/rows/{row['seed']}/0.0", f"{FILES['output']}#/rows/{row['seed']}/1e-06"]}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = load(FILES["rerun"])
    assert rerun["matched"] is True, "clean rerun did not match"
    claims = load("claims.json")["claims"]
    claim_values = {v for c in claims for v in c["display_values"]}
    out = load(FILES["output"])
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "seeds": [seed_row(r, claim_values) for r in out["rows"]],
        "target_decades": 1.0,
        "sources": {k: {"path": v, "sha256": sha256(os.path.join(PKG, v))} for k, v in FILES.items()},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
