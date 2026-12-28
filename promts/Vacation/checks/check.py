"""Проверка комплекта и реестра без доступа к Git, БД и сети. Python 3.8+."""
import argparse
import collections
import csv
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'evidence' / 'cases.csv'
WORK = ROOT / 'evidence' / 'review.csv'
FIELDS = 'ID Level Action Expected Status Version Observed Evidence Next'.split()
LEVELS = set('SRC GIT BUILD UNIT UI WEB VM DB'.split())
STATES = 'NOT_RUN PARTIAL BLOCKED FAIL PASS'.split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    result = {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        require(next(reader, []) == FIELDS, f'{path.name} — проверьте заголовок и запятые')
        for row in reader:
            location = f'{path.name}, строка {reader.line_num}'
            require(len(row) == len(FIELDS), location + ' — требуется 9 столбцов')
            key, level, action, expected, state, rev, seen, evidence, todo = row
            require(key and key not in result, location + ' — пустой или повторённый ID ' + key)
            require(level in LEVELS and action.strip() and expected.strip(),
                    key + ' — проверьте уровень, действие и ожидание')
            require(state in STATES, key + ' — недопустимый статус ' + state)
            if state == 'PASS':
                require(all(s.strip() and s.strip() not in ('-', '—', '?') for s in (rev, seen, evidence)),
                        key + ' — для PASS заполните Version, Observed и Evidence')
            elif state != 'NOT_RUN':
                require(seen.strip() and todo.strip(), key + ' — заполните Observed и Next')
            result[key] = row
    return result


def baseline():
    table = rows(BASE)
    require(len(table) == 155, 'В эталоне должно быть 155 проверок')
    master = (ROOT / '00_Vacation_Clayzor_Orchestrator.md').read_text(encoding='utf-8')
    expected_keys = set()
    for number in range(1, 21):
        name = f'DV{number:02d}'
        ref = f'prompts/{name}.md'
        require(f'[{name}]({ref})' in master, name + ' — отсутствует в оркестраторе')
        prompt = (ROOT / ref).read_text(encoding='utf-8')
        cases = [line.strip('|').strip().split(' | ') for line in prompt.splitlines()
                 if line.startswith('| DV')]
        require(cases, name + ' — пустая карточка')
        for index, case in enumerate(cases, 1):
            key = f'{name}-{index:02d}'
            require(case[0] == key and key in table and table[key][:4] == case,
                    key + ' — расхождение карточки и эталонной таблицы')
            require(table[key][4:] == ['NOT_RUN', '', '', '', ''], key + ' — изменён эталон')
            expected_keys.add(key)
    require(set(table) == expected_keys, 'Несовпадение ID в эталоне и карточках')
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--init', action='store_true', help='создать рабочий реестр, если отсутствует')
    mode.add_argument('--review', type=Path, help='проверить рабочий CSV')
    args = parser.parse_args()
    base = baseline()
    print('Комплект проверен. Этапов 20, проверок', len(base))
    if args.init:
        try:
            with WORK.open('xb') as target:
                target.write(BASE.read_bytes())
            print('Создан', WORK)
        except FileExistsError:
            print('Существующий рабочий реестр сохранён без изменений', WORK)
        return 0
    if args.review is None:
        return 0
    working = rows(args.review)
    missing = sorted(set(base) - set(working))
    require(not missing, 'Пропущены проверки ' + ', '.join(missing))
    for key, row in working.items():
        if key in base:
            require(row[:4] == base[key][:4], key + ' — изменение эталонного условия')
        else:
            require(re.fullmatch(r'EX-[0-9]{3,}', key), key + ' — ожидается EX-001 или аналог')
    counts = collections.Counter(row[4] for row in working.values())
    print(' '.join(f'{state}={counts[state]}' for state in STATES))
    unconfirmed = sorted(key for key, row in working.items() if row[4] != 'PASS')
    if unconfirmed:
        print('Остались открытыми', ', '.join(unconfirmed))
        return 2
    print('Строки заполнены. Подлинность доказательств и результаты испытаний проверяются отдельно.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error) as error:
        print('Ошибка.', error, file=sys.stderr)
        sys.exit(1)
