"""Write public/data.json from validated results only.

A validation record counts only if it passed and every input still hashes to the recorded digest. A record that did not
pass is allowed only when results/validation-disposition.json names a passing record that supersedes it. The one input
edited after its record (AMENDMENT-2.md, a rounded bound) is accepted only while the file still states that edit.
Every projected number must equal the analysis value at the shown precision and appear in its claim's display values.
"""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ANALYSIS = "results/eval/run-1/analysis.json"

ARMS = {
    "fsess": "our rule (first-step ESS)",
    "grid": "grid-selected q",
    "alg1": "the paper's Algorithm 1",
    "geo": "geometric path",
}
GRID_KEY = {"pima": "q:2.6842105263157894", "sonar": "q:2.473684210526316"}

# (case id, dataset, treatment, control, analysis contrast, claim ids, which fields the claims display)
CASES = [
    ("pima-rule-grid", "pima", "fsess", "grid", "primary fsess vs grid", ["C2", "C3", "C4"], ("ratio", "mean", "ci")),
    ("pima-rule-alg1", "pima", "fsess", "alg1", "fsess vs alg1 pima", ["C6"], ("ratio",)),
    ("sonar-rule-grid", "sonar", "fsess", "grid", "fsess vs grid sonar", ["C8"], ("ratio", "ci")),
    ("sonar-rule-alg1", "sonar", "fsess", "alg1", "fsess vs alg1 sonar", ["C6"], ("ratio",)),
    ("sonar-grid-geo", "sonar", "grid", "geo", "grid vs geo sonar", ["C14"], ("ratio",)),
]
DOCUMENTED_EDITS = {
    "AMENDMENT-2.md": "One edit after the second record was written: the alg1 vs geo, Sonar, upper bound in the sensitivity table read 1.391 and now reads 1.390",
}
DECISION = {"treatment worse": "higher error than the control", "treatment better": "lower error than the control"}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_validations():
    names = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert names, "no validation results"
    superseded = {}
    if os.path.exists(os.path.join(PKG, "results", "validation-disposition.json")):
        for row in load("results/validation-disposition.json")["superseded"]:
            superseded[row["record"]] = row["superseded_by"]
    used, edits = [], []
    for name in names:
        rec = load(f"results/{name}")
        if rec["passed"] is not True:
            repl = superseded.get(name)
            assert repl, f"{name} did not pass and nothing supersedes it"
            assert load(f"results/{repl}")["passed"] is True, f"{repl}, which supersedes {name}, did not pass"
            continue
        for rel, digest in rec["inputs"].items():
            if sha256(os.path.join(PKG, rel)) == digest:
                continue
            note = DOCUMENTED_EDITS.get(rel)
            with open(os.path.join(PKG, rel), encoding="utf-8") as f:
                assert note and note in f.read(), f"{rel} changed after {name}"
            edits.append({"record": name, "file": rel, "note": note})
        used.append(name)
    assert used, "no passing validation record"
    return used, edits


def shown(value, places, claim_values):
    text = f"{value:.{places}f}"
    assert text in claim_values, f"{text} is not a display value of its claim"
    return text


def build():
    used, edits = check_validations()
    claims = load("claims.json")["claims"]
    by_id = {c["id"]: c for c in claims}
    analysis = load(ANALYSIS)
    assert analysis["n_failed_or_nonfinite"] == 0

    cases = []
    for cid, dataset, treat, control, key, claim_ids, fields in CASES:
        con = analysis["contrasts"][key]
        values = [v for i in claim_ids for v in by_id[i]["display_values"]]
        case = {
            "id": cid, "dataset": dataset, "treatment": treat, "control": control,
            "treatment_name": ARMS[treat], "control_name": ARMS[control],
            "n_clusters": str(con["n_clusters"]), "ratio": shown(con["ratio"], 2, values),
            "direction": DECISION[con["decision"]], "claim_ids": claim_ids, "analysis_key": key,
        }
        assert case["n_clusters"] in values
        if "mean" in fields:
            case["mean_log_ratio"] = shown(con["mean_log_ratio"], 3, values)
        if "ci" in fields:
            case["ci95"] = [shown(con["ci95"][0], 3, values), shown(con["ci95"][1], 3, values)]
        cases.append(case)

    c5 = by_id["C5"]["display_values"]
    cells = []
    for arm in ("geo", "alg1", "fsess", "grid"):
        row = {"arm": arm, "name": ARMS[arm]}
        for m in (1, 5):
            cell = analysis["cells"][f"pima M{m} {GRID_KEY['pima'] if arm == 'grid' else arm}"]
            assert cell["n"] == 232
            row[f"m{m}"] = shown(cell["median_err"], 2, c5)
        cells.append(row)

    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "validation_records": used,
        "documented_edits": edits,
        "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims],
        "cases": cases,
        "pima_medians": {"n_per_cell": "232", "claim_id": "C5", "rows": cells},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
