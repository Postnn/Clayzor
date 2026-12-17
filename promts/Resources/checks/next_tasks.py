"""Read-only, deterministic prompt scheduler. No automatic task completion."""
from pathlib import Path
import argparse, json, sys, csv
from release import BASE, validate

def schedule(plan, bad, changed):
    affected=set(changed)
    unknown=affected-{t['id'] for t in plan}
    if unknown:
        raise ValueError("Unknown ID "+','.join(sorted(unknown)))
    completed, result=set(), []
    for t in plan:
        tid=t['id']
        missing=[x for x in t['requires'] if x not in completed]
        if affected.intersection(t['requires']):
            affected.add(tid)
        problems=[x for x in t['cases'] if x in bad]
        if tid in affected:
            problems=t['cases']
        if not missing and not problems:
            completed.add(tid)
        else:
            result.append(dict(task=tid, prompt=t["file"], waits_for=missing,
                               check=problems, reopen=tid in affected))
    return dict(ready=[r for r in result if not r['waits_for']],
                waiting=[r for r in result if r['waits_for']],
                recheck=[r['task'] for r in result if r['reopen']])

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("review",type=Path)
    parser.add_argument("--changed",nargs="+",default=[])
    args=parser.parse_args()
    try:
        plan=json.loads((BASE/"manifest.json").read_text(encoding="utf-8"))
        result=schedule(plan,validate(args.review),args.changed)
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,csv.Error,IndexError,RuntimeError,KeyError) as exc:
        print("INVALID",exc,file=sys.stderr)
        return 2
    return 0
if __name__=="__main__":sys.exit(main())
