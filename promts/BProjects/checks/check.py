"""Validate the package and an optional completed working copy. Does not run application tests."""
import argparse
import csv
from collections import Counter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.reader(stream, delimiter=';'))

def require(ok, text):
    if not ok:
        raise SystemExit(text)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--review', type=Path)
    args = parser.parse_args()
    paths = sorted(ROOT.glob('**/*.md'))
    for path in paths:
        body = path.read_text(encoding='utf-8-sig')
        for link in re.findall(r'\]\(([^)]+)\)', body):
            if '://' not in link and not link.startswith('#'):
                require((path.parent / link.split('#')[0]).is_file(), f'{path.name}: {link}')
    data = read(ROOT / 'evidence/cases.csv')
    require(len(data) == 87, 'Unexpected number of baseline cases')
    ids = set()
    for row in data[1:]:
        require(len(row)==10 and row[4]=='NOT_RUN' and row[0] not in ids, str(row[:2]))
        ids.add(row[0])
        step = ROOT / 'prompts' / (row[1] + '.md')
        body = step.read_text(encoding='utf-8')
        require('**'+row[0]+'**' in body and row[3] in body, row[0])
    require(len(set(row[1] for row in data[1:]))==14, 'Missing step')
    print(f'Package OK: 14 steps, {len(ids)} cases')
    if not args.review:
        return
    review = read(args.review)
    require(review and review[0] == data[0], 'Unexpected header')
    index = {r[0]:r for r in review[1:] if len(r)==10}
    require(len(index) == len(review)-1, 'Duplicate ID or invalid column count')
    for base in data[1:]:
        require(index.get(base[0], [])[:4] == base[:4], 'Missing or changed '+base[0])
    for key, row in index.items():
        require(all(v.strip() for v in row[:4]), 'Missing case description')
        require(row[4] in {'NOT_RUN','PARTIAL','BLOCKED','FAIL','PASS'}, key)
        if row[4]=='PASS':
            require(all(v.strip() for v in row[5:9]), 'Incomplete evidence: '+key)
        else:
            require(row[9].strip(), 'Missing next action: '+key)
    counts = Counter(r[4] for r in index.values())
    print(dict(counts))
    if counts['PASS'] != len(index):
        sys.exit(2)

if __name__ == '__main__':
    main()
