"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def close(text, value, places):
    return math.isclose(float(text), round(value, places), abs_tol=10 ** -(places + 3))


def main():
    with open(DIST) as f:
        data = json.load(f)
    problems = []
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids or order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"], {})
        for key in ("text", "label", "evidence", "display_values"):
            if src.get(key) != c.get(key):
                problems.append(f"claim {c['id']} field {key} differs from claims.json")

    analysis = load("results/eval/run-1/analysis.json")
    for case in data["cases"]:
        con = analysis["contrasts"].get(case["analysis_key"])
        if con is None:
            problems.append(f"case {case['id']}: no contrast {case['analysis_key']}")
            continue
        values = {v for i in case["claim_ids"] for v in claims[i]["display_values"]}
        if case["n_clusters"] != str(con["n_clusters"]):
            problems.append(f"case {case['id']}: cluster count differs")
        if not close(case["ratio"], con["ratio"], 2):
            problems.append(f"case {case['id']}: ratio differs")
        if "mean_log_ratio" in case and not close(case["mean_log_ratio"], con["mean_log_ratio"], 3):
            problems.append(f"case {case['id']}: mean log ratio differs")
        if "ci95" in case and not all(close(a, b, 3) for a, b in zip(case["ci95"], con["ci95"])):
            problems.append(f"case {case['id']}: interval differs")
        shown = [case["n_clusters"], case["ratio"], case.get("mean_log_ratio"), *case.get("ci95", [])]
        for v in shown:
            if v is not None and v not in values:
                problems.append(f"case {case['id']}: {v} is not a display value of {case['claim_ids']}")
        worse = con["decision"] == "treatment worse"
        if (case["direction"] == "higher error than the control") != worse:
            problems.append(f"case {case['id']}: direction differs")

    keys = {"pima": "q:2.6842105263157894"}
    c5 = claims["C5"]["display_values"]
    for row in data["pima_medians"]["rows"]:
        for m in (1, 5):
            cell = analysis["cells"][f"pima M{m} {keys['pima'] if row['arm'] == 'grid' else row['arm']}"]
            if not close(row[f"m{m}"], cell["median_err"], 2) or row[f"m{m}"] not in c5:
                problems.append(f"median {row['arm']} M = {m} differs")
            if str(cell["n"]) != data["pima_medians"]["n_per_cell"]:
                problems.append(f"median {row['arm']} M = {m}: run count differs")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
