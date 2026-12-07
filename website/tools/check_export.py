"""Check a seed sheet exported from the site against website/public/data.json. Exit 0 only if every field matches."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "public", "data.json")


def main(path):
    sheet = json.load(open(path))
    data = json.load(open(DATA))
    problems = []
    if sheet.get("schema") != 1:
        problems.append("schema is not 1")
    if sheet.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    if sheet.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not sheet.get("claim_ids") or not set(sheet["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    by_seed = {s["shown"]["seed"]: s for s in data["seeds"]}
    picked = sheet.get("seeds") or []
    if not picked:
        problems.append("no seeds in the sheet")
    for entry in picked:
        ref = by_seed.get(str(entry.get("seed")))
        if ref is None:
            problems.append(f"seed {entry.get('seed')} not in the data")
            continue
        if entry.get("shown") != ref["shown"]:
            problems.append(f"seed {entry['seed']} values differ from the data")
        if entry.get("evidence") != ref["evidence"]:
            problems.append(f"seed {entry['seed']} evidence paths differ")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(picked)} seed(s))")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
