"""Check completeness of a local review. Never deploy or connect to a server."""
from pathlib import Path
import csv, json, sys, collections
BASE = Path(__file__).resolve().parents[1]
def rows(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.reader(stream, delimiter=";", strict=True))
def validate(file):
    plan = json.loads((BASE/"manifest.json").read_text(encoding="utf-8"))
    expected = [(k,t["id"]) for t in plan for k in t["cases"]]
    header, *records = rows(file)
    reference = rows(BASE/"evidence/cases.csv")
    if header != reference[0] or len(header)!=8 or any(len(row)!=8 for row in records):
        raise ValueError("Invalid columns")
    if [(r[0],r[1]) for r in records] != expected or [r[:3] for r in records]!=[r[:3] for r in reference[1:]]:
        raise ValueError("Changed task, expectation, missing, repeated or reordered case")
    fixes = {k:r[0] for r in rows(BASE/"evidence/fixes.csv")[1:] for k in r[2].split()}
    if not fixes or not set(fixes)<=set(k for k,t in expected):
        raise ValueError("Invalid correction map")
    bad = {}
    for key,task,goal,status,old,new,path,note in records:
        rule = fixes.get(key)
        if status not in ("PASS","FIX_VERIFIED","ACCEPTED_CHANGE"):
            bad[key] = status or "EMPTY"
        elif rule and (status!="FIX_VERIFIED" or not note.startswith(rule+" ") or not note[4:].strip()):
            bad[key] = "REQUIRES "+rule+" + explanation"
        elif status=="FIX_VERIFIED" and not rule:
            bad[key]="UNMAPPED_FIX"
        elif status=="ACCEPTED_CHANGE" and not note.strip():
            bad[key]="NO_DECISION"
        elif not all(s.strip() for s in (old,new,path)):
            bad[key]="INCOMPLETE"
        else:
            target=(file.parent/path).resolve()
            if (Path(path).is_absolute() or file.parent.resolve() not in target.parents or
                    not target.is_file() or target==file.resolve() or not target.stat().st_size):
                bad[key]="NO_LOCAL_EVIDENCE"
    return bad
def main(argv):
    if len(argv)!=2:
        print("Usage: python checks/release.py path/to/review.csv")
        return 2
    try:
        problems=validate(Path(argv[1]))
    except (OSError,ValueError,csv.Error,IndexError,RuntimeError,KeyError) as exc:
        print("INVALID",exc)
        return 2
    print("Unresolved:",len(problems),dict(collections.Counter(problems.values())))
    for key in list(problems)[:12]:print(key,problems[key])
    print("INCOMPLETE" if problems else "COMPLETE FOR MANUAL REVIEW ONLY")
    return int(bool(problems))
if __name__=="__main__":sys.exit(main(sys.argv))
