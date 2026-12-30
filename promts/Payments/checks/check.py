"""Структура входов и отчёта Payments. Запуск из любого каталога, Python 3.9+."""
import argparse
import csv
import hashlib
import io
import re
import sys
from collections import Counter
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
FILES = {
    "bc-format.csv": (86, "d2682233de63ebd16dee3ca522c5f092c873647587d62cf7b67882edde5bb52f"),
    "cases.csv": (175, "785922a3e82e6ea44b0c1b0165a5837c06e8fe4fd675a5909fa6fc272bc8b527"),
    "sources.csv": (231, "432c5d0b9639407fc534dedcc2ee941a967bb887f6e621a857a9a25eec593229"),
    "sz-open.csv": (15, "017e83fbb550bdf8c53e14f5d7191e4d1d650ec866fd05f9154cf136552abcfd"),
    "v3-fields.csv": (111, "8c75c668152c4624ca9bc28dae2c0c8d28b7f6e32c3e1424a67928b75e873147"),
    "v3-handlers.csv": (309, "6f032b652a551d138dc60d4c3322af709f88bc9743bb1174ccf76ab4ae7d3afc"),
    "v3-ui.csv": (149, "892263c9fb7e65c101ca2c9055d75ff7b6d5060448426c8246a79b595093b894"),
}
COUNTS = [7, 6, 12, 14, 13, 13, 15, 12, 14, 12, 16, 18, 10, 8, 5]
BASE = ["id", "area", "action", "expected", "proof"]
REPORT = BASE + ["status", "actual", "evidence", "revision", "next"]
ALLOWED = ("TODO", "PASS", "PARTIAL", "FAIL", "BLOCKED")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(path, digest=None):
    data = path.read_text(encoding="utf-8-sig")
    if digest:
        require(hashlib.sha256(data.encode("utf-8")).hexdigest() == digest,
                f"{path.name} — исходный файл изменён")
    result = list(csv.reader(io.StringIO(data), strict=True))
    require(result and result[0], f"{path.name} — нет заголовка")
    for pos, row in enumerate(result, 1):
        require(len(row) == len(result[0]), f"{path.name} — число полей в записи {pos}")
    return result


def inputs():
    source = {}
    for name, (size, digest) in FILES.items():
        table = rows(EVIDENCE / name, digest)
        require(len(table) == size + 1, f"{name} — число записей")
        source[name] = table
    head, *cases = source["cases.csv"]
    require(head == BASE, "cases.csv — столбцы")
    ids = [f"PY{i:02}-{j:02}" for i, count in enumerate(COUNTS, 1)
           for j in range(1, count + 1)]
    require([r[0] for r in cases] == ids, "cases.csv — идентификаторы")
    require(all(v.strip() for row in cases for v in row), "cases.csv — пустое поле")
    print(f"INPUT OK | files={len(source)} cases={len(cases)} stages={len(COUNTS)}")
    return cases


def review(path, cases):
    head, *table = rows(path)
    require(head == REPORT, "review — неверные столбцы")
    reference = {r[0]: r for r in cases}
    counts = Counter()
    for row in table:
        key = row[0]
        require(key in reference, f"{key} — повтор или неизвестный ID")
        require(reference.pop(key) == row[:5], f"{key} — изменено условие")
        status, actual, proof, rev, todo = (v.strip() for v in row[5:])
        require(status in ALLOWED, f"{key} — неверный статус")
        if status != "TODO":
            require(actual and proof and re.fullmatch(r"[a-fA-F0-9]{7,40}", rev),
                    f"{key} — нужны actual, evidence и SHA")
        if status != "PASS":
            require(todo, f"{key} — заполни next")
        counts[status] += 1
    require(not reference, "review — пропущены " + ", ".join(sorted(reference)))
    print(" | ".join(f"{key}={counts[key]}" for key in ALLOWED))
    return 0 if counts["PASS"] == len(cases) else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true", help="Создать review.csv ровно один раз")
    mode.add_argument("--review", type=Path, help="Сверить указанный отчёт")
    args = parser.parse_args()
    cases = inputs()
    if args.init:
        with (EVIDENCE / "review.csv").open("x", encoding="utf-8", newline="") as file:
            output = csv.writer(file, lineterminator="\n")
            output.writerow(REPORT)
            for row in cases:
                output.writerow(row + ["TODO", "", "", "", "Выполнить сценарий и сверить " + row[4]])
        print("Created evidence/review.csv")
    if args.review:
        return review(args.review, cases)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, csv.Error) as error:
        print(f"ERROR {error}", file=sys.stderr)
        sys.exit(1)
