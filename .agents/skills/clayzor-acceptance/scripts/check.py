"""Read-only evidence checks for Clayzor. Python 3.9+, standard library."""
import argparse
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def table(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        header, *rows = csv.reader(stream, delimiter=';', strict=True)
    require(rows and all(header) and len(set(header)) == len(header), f'Empty or duplicate header: {file}')
    for number, row in enumerate(rows, 2):
        require(len(row) == len(header), f'{file} record {number}: expected {len(header)} fields')
    return [dict(zip(header, row)) for row in rows]


def unique(rows, *columns):
    keys = [tuple(row[c].strip() for c in columns) for row in rows]
    require(all(all(k) for k in keys) and len(keys) == len(set(keys)),
            f'Blank or duplicate key: {columns}')


def evidence(base, reference):
    # Only inspect non-empty local files, allowing a sibling handoff for Themes.
    ref = Path(reference)
    path = (base / ref).resolve()
    allowed = [base.resolve(), (base.parent / '_handoff').resolve()]
    return (not ref.is_absolute() and not ref.drive and
            any(folder in path.parents for folder in allowed) and
            path.is_file() and path.stat().st_size > 0)


def registry(root):
    plan = table(root / 'Progress.csv')
    checks = table(root / 'Checks.csv')
    contracts = table(root / 'Interfaces.csv')
    english = 'Task' in plan[0] and 'Status' in plan[0]
    key, status, owner, action = (('Task', 'Status', 'Task', 'Вход') if english else
                                    ('ID', 'Статус', 'Задание', 'Точка входа или операция'))
    unique(plan, key)
    unique(checks, 'ID')
    unique(contracts, owner, action)
    phases = {r[key]: r[status] for r in plan}
    states = {}
    issues = []
    print(root, 'Checks', dict(Counter(r[status] for r in checks)))
    for row in checks:
        rid = row['ID']
        stage = row['Task'] if english else rid.split('-')[0]
        if not english and re.fullmatch(r'E\d+', rid):
            stage = row['Задание'].split()[0] if row.get('Задание') else None
            if stage not in phases:
                stage = None  # cross-project scenario, no single owner
        require(stage is None or stage in phases, f'{rid}: unknown task {stage}')
        states.setdefault(stage, set()).add(row[status])
        if row[status] != 'PASS':
            continue
        fields = ['Evidence'] if english else ['Тест или сценарий', 'Фактический результат',
                                               'Сборка и свидетельство']
        for field in fields:
            if row[field].strip().upper() in ('', '-', 'TODO', 'TBD'):
                issues.append(f'MISSING {rid} {field}')
        text = row[fields[-1]]
        refs = ([text.split(' — ', 1)[0].strip()] if english else
                re.findall(r'(?:evidence/[^;\n]+?\.(?:md|png|txt)\b|Interfaces\.csv\b)', text))
        if not refs:
            issues.append(f'NO LOCAL REFERENCE {rid}')
        for ref in refs:
            if not evidence(root, ref):
                issues.append(f'MISSING {rid} {ref}')
    for task, state in phases.items():
        if state == 'PASS' and states.get(task) != {'PASS'}:
            issues.append(f'REVIEW {task} PASS with missing or unfinished checks')
    for row in contracts:
        code = row[owner]
        require(code in phases, f'Unknown interface task: {code}')
        if (phases[code] in ('IMPLEMENTED', 'PASS') and 'PASS' in states.get(code, set())
                and row[status] in ('TODO', 'OPEN', 'BLOCKED')):
            issues.append(f"REVIEW {code} {row[status]} {row[action]}")
    return issues


def manifest(root):
    plan = json.loads((root / 'manifest.json').read_text(encoding='utf-8-sig'))
    reference = table(root / 'evidence/cases.csv')
    review = root / 'work/review.csv'
    rows = table(review)
    require(isinstance(plan, list) and plan, 'Unsupported manifest')
    unique(plan, 'id')
    unique(rows, 'ID')
    expected = [(case, t['id']) for t in plan for case in t['cases']]
    require(expected == [(r['ID'], r['Задача']) for r in rows], 'Case ID, owner or order changed')
    require(list(reference[0]) == list(rows[0]), 'Review columns changed')
    require([list(r.values())[:3] for r in rows] == [list(r.values())[:3] for r in reference],
            'Original case or expectation changed')
    issues = []
    print(root, 'Review', dict(Counter(r['Статус'] for r in rows)))
    for row in rows:
        state, rid = row['Статус'], row['ID']
        if state not in ('PASS', 'FIX_VERIFIED', 'ACCEPTED_CHANGE'):
            issues.append(f'REVIEW {rid} {state}')
            continue
        if not row['Legacy'].strip() or not row['Clayzor'].strip():
            issues.append(f'INCOMPLETE {rid}')
        if state != 'PASS' and not row['Отклонение'].strip():
            issues.append(f'NO EXPLANATION {rid}')
        ref = row['Доказательство'].strip()
        target = (review.parent / ref).resolve()
        if (target == review.resolve() or review.parent.resolve() not in target.parents or
                not evidence(review.parent, ref)):
            issues.append(f'MISSING {rid} {ref}')
    print('Also run the package release validator for its fix mapping and decisions.')
    return issues


def audit(root):
    if (root / 'Progress.csv').is_file():
        issues = registry(root)
    elif (root / 'manifest.json').is_file():
        issues = manifest(root)
    else:
        raise ValueError(f'Unsupported package: {root}. Use its own checks and manual review.')
    for line in issues:
        print(line)
    print('Review flags:', len(issues), 'Manual triage only. No status edits.')
    return int(bool(issues))


def discover():
    # Keep audit without arguments usable in a single-package checkout.
    folder = Path('promts')
    candidates = sorted(p for p in folder.glob('*') if (p / 'Progress.csv').is_file()
                        or (p / 'manifest.json').is_file())
    require(len(candidates) == 1, 'Specify audit <package>. Found: '+', '.join(map(str, candidates)))
    return candidates[0]


def results(path):
    tree = ET.parse(path)
    require(tree.getroot().tag.split('}')[-1] == 'TestRun', 'Expected TRX TestRun')
    rows = [(n.get('testName', ''), n.get('outcome', '')) for n in tree.iter()
            if n.tag.split('}')[-1] == 'UnitTestResult']
    require(rows and all(name and outcome for name, outcome in rows), f'Incomplete TRX: {path}')
    return rows


def proof(red, green, names):
    require(not red.samefile(green), 'Use different TRX files')
    before, after = results(red), results(green)
    ok = True
    for name in names:
        a = [state for n, state in before if n == name]
        b = [state for n, state in after if n == name]
        print(name, a, '=>', b)
        if a != ['Failed'] or b != ['Passed']:
            ok = False
    if any(v != 'Passed' for _, v in after):
        print('Non-passing result in the focused green run')
        ok = False
    for n in ET.parse(green).getroot().iter():
        if n.tag.split('}')[-1] == 'ResultSummary' and n.get('outcome') not in ('Passed', 'Completed'):
            print('Green run summary is not successful')
            ok = False
    print('Named transitions verified' if ok else 'Insufficient or ambiguous evidence')
    print('Review cause of failure, assertions, versions and integration separately.')
    return int(not ok)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('audit').add_argument('package', type=Path, nargs='?')
    b = sub.add_parser('proof')
    b.add_argument('red', type=Path)
    b.add_argument('green', type=Path)
    b.add_argument('names', nargs='+')
    sub.add_parser('list').add_argument('trx', type=Path)
    args = parser.parse_args()
    if args.cmd == 'audit':
        return audit(args.package or discover())
    if args.cmd == 'list':
        for name, state in results(args.trx):
            print(state, name)
        return 0
    return proof(args.red, args.green, args.names)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, ET.ParseError, csv.Error) as exc:
        print('ERROR', exc, file=sys.stderr)
        sys.exit(2)
