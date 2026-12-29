"""Check the migration inputs and review register. No network, database or credentials."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence/review.csv"
INPUTS = {
    "cases.csv": "6399d2e54db79234a0aa67afe5e6551a8a58593276a39d02d2af8faddd47742c",
    "sources.csv": "234bf2f84415c3f275da516c0ef44aa3c02bf5abd24dbbf2650d03fb1dd0db00",
    "v3-fields.csv": "20fa86d34d41c91e49ec835d82b947dfa9c3c531232dc665fdfad84c5ef6c854",
    "v3-ui.csv": "0f25cb81de4732adfc4362ca4c9df7e7b85f997871ca17c842a159ad95775da7"
}
BASE = ["id", "layer", "scenario", "expected"]
HEADER = BASE + ["status", "actual", "evidence", "revision", "next"]
COUNTS = [5, 4, 18, 8, 13, 10, 5, 5, 7, 10, 10, 10, 7]


def need(value, message):
    if not value:
        raise ValueError(message)


def table(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.reader(stream, strict=True))


def inputs():
    for name, sha in INPUTS.items():
        data = (ROOT / "evidence" / name).read_bytes().replace(b"\r\n", b"\n")
        need(hashlib.sha256(data).hexdigest() == sha, f"Changed input {name}")
    rows = table(ROOT / "evidence/cases.csv")
    need(rows[:1] == [BASE], "Invalid cases.csv header")
    ids = [f"SZ{i:02d}-{n:02d}" for i, count in enumerate(COUNTS, 1)
           for n in range(1, count + 1)]
    need(len(rows) == len(ids) + 1, "Missing or extra case")
    for row, key in zip(rows[1:], ids):
        need(len(row) == len(BASE) and row[0] == key and all(x.strip() for x in row), key)
        need(row[1] in {"SOURCE", "DB", "WEB", "UNIT", "INTEGRATION"}, key)
    forms = table(ROOT / "evidence/v3-fields.csv")[1:]
    need(Counter(r[1] for r in forms) == {"2294": 16, "2327": 17, "2295": 15,
                                       "2328": 13, "2329": 26}, "Field counts")
    need(len(table(ROOT / "evidence/v3-ui.csv")) == 371, "Markup count")
    need(len(table(ROOT / "evidence/sources.csv")) == 116, "Source count")
    docs = [*ROOT.glob("*.md"), *(ROOT / "prompts").glob("*.md")]
    need(len(docs) >= 17, "Incomplete prompt package")
    plan = (ROOT / "00_SZ_Clayzor_Orchestrator.md").read_text(encoding="utf-8")
    need(re.findall(r"^\| (SZ\d\d) \|", plan, re.M) ==
         [f"SZ{i:02d}" for i in range(1, 14)], "Stages")
    for doc in docs:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if "://" in link or link.startswith("#"):
                continue
            target = (doc.parent / link.split("#", 1)[0]).resolve()
            if ROOT in target.parents:
                need(target.is_file(), f"{doc.name} -> {link}")
    print(f"Inputs OK | {len(ids)} cases | {len(COUNTS)} stages | 5 types")
    return rows[1:]


def review(path, cases):
    rows = table(path)
    need(rows[:1] == [HEADER], "Invalid review.csv header")
    need(len(rows) == len(cases) + 1, "Review count")
    counts = Counter()
    seen = set()
    for row in rows[1:]:
        need(len(row) == len(HEADER), "Invalid review row")
        key = row[0]
        need(key not in seen and row[:4] == cases.get(key), f"Unknown, changed or repeated {key}")
        seen.add(key)
        status, actual, proof, rev, step = [v.strip() for v in row[4:]]
        need(status in {"TODO", "PASS", "PARTIAL", "FAIL", "BLOCKED"}, f"{key} status")
        if status != "TODO":
            need(actual and actual.lower() not in {"-", "pass", "ok", "todo"}, f"{key} actual")
            if status != "PASS":
                need(step and step != "-", f"{key} next")
        if status == "PASS":
            need(re.fullmatch("[0-9a-f]{7,40}", rev) and rev.strip("0"), f"{key} revision")
            relative = Path(proof.split("#", 1)[0])
            file = (ROOT / relative).resolve()
            need(not relative.is_absolute() and ROOT.parents[1] in file.parents
                 and file.is_file() and file.stat().st_size > 0
                 and file not in {path.resolve(), OUT.resolve()}
                 and file.name not in INPUTS, f"{key} evidence")
        counts[status] += 1
    print(dict(counts))
    return 0 if counts["PASS"] == len(cases) else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--init", action="store_true")
    group.add_argument("--review", type=Path)
    args = parser.parse_args()
    cases = inputs()
    if args.init:
        with OUT.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(row + ["TODO", "", "", "", ""] for row in cases)
        print("Created", OUT)
    elif args.review:
        return review(args.review, {r[0]: r for r in cases})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error) as error:
        print("ERROR", error, file=sys.stderr)
        sys.exit(1)
