"""Check a comparison exported from the bench against the published data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 when the export names this data (same sha256, recomputed from the file), its claim ids exist, and every
exported case equals the published case field for field. Exit 1 otherwise.
"""
import datetime
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def check(export, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data.json does not match its own data_sha256")
    if export.get("schema") != 1:
        problems.append("schema is not 1")
    if export.get("package_version") != data.get("package_version"):
        problems.append("package_version differs from data.json")
    if export.get("data_sha256") != data.get("data_sha256"):
        problems.append("data_sha256 differs from data.json")
    try:
        datetime.datetime.fromisoformat(str(export.get("exported_at", "")).replace("Z", "+00:00"))
    except ValueError:
        problems.append("exported_at is not an ISO time")
    claim_ids = {c["id"] for c in data.get("claims", [])}
    ids = export.get("claim_ids") or []
    if not ids:
        problems.append("no claim_ids")
    problems += [f"claim {i} is not in data.json" for i in ids if i not in claim_ids]
    published = {c["id"]: c for c in data.get("cases", [])}
    cases = export.get("cases") or []
    if not 1 <= len(cases) <= 2:
        problems.append("an export holds one or two cases")
    if len({c.get("id") for c in cases}) != len(cases):
        problems.append("the same case appears twice")
    for c in cases:
        ref = published.get(c.get("id"))
        if ref is None:
            problems.append(f"case {c.get('id')} is not in data.json")
            continue
        if c != ref:
            problems.append(f"case {c['id']} differs from data.json")
        problems += [f"case {c['id']} cites {i}, which claim_ids lacks" for i in ref["claim_ids"] if i not in ids]
    if export.get("kind") != "contrast comparison":
        problems.append("kind is not 'contrast comparison'")
    return problems


def main():
    if len(sys.argv) < 2:
        print("usage: check_export.py <export.json> [data.json]")
        sys.exit(2)
    with open(sys.argv[1]) as f:
        export = json.load(f)
    data_path = sys.argv[2] if len(sys.argv) > 2 else next((p for p in DEFAULT_DATA if os.path.exists(p)), DEFAULT_DATA[0])
    with open(data_path) as f:
        data = json.load(f)
    problems = check(export, data)
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(export.get('cases') or [])} case(s), claims {', '.join(export.get('claim_ids') or [])})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
