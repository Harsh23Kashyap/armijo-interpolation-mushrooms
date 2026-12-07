"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    values = {v for c in claims.values() for v in c["display_values"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    for key, src in data["sources"].items():
        if hashlib.sha256(open(os.path.join(PKG, src["path"]), "rb").read()).hexdigest() != src["sha256"]:
            problems.append(f"source {key} hash differs")
    out = json.load(open(os.path.join(PKG, data["sources"]["output"]["path"])))
    if [s["shown"]["seed"] for s in data["seeds"]] != [str(r["seed"]) for r in out["rows"]]:
        problems.append("seed list or order differs")
    for s, r in zip(data["seeds"], out["rows"]):
        for k, v in s["shown"].items():
            if v not in values:
                problems.append(f"seed {r['seed']} {k}={v} not in claims.json")
        checks = {
            "log_gap_armijo_0": math.log10(r["0.0"]["gap_armijo"]), "log_gap_adam_0": math.log10(r["0.0"]["gap_adam"]),
            "log_gap_armijo_1": math.log10(r["1e-06"]["gap_armijo"]), "log_gap_adam_1": math.log10(r["1e-06"]["gap_adam"]),
            "D": r["D"],
        }
        for k, v in checks.items():
            if abs(s["raw"][k] - v) > 1e-12:
                problems.append(f"seed {r['seed']} {k} differs")
        if abs(float(s["shown"]["D"]) - r["D"]) > 0.0005:
            problems.append(f"seed {r['seed']} shown D differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
