"""Проверка комплекта Transactions, статусов и фактического результата поиска. Python 3.9+."""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"
FILES = {"cases.csv": "d11f69ce745955788b9402893a05b0da3f468fe28afa0b6b98c1cc3d3bb58550",
         "filter-vectors.json": "5f27cc2997ddebd4f188f9a79df2f2dd18f1e953f6558393a77bcacc741136d2"}
FIELDS = ["id", "status", "version", "method", "observed", "proof", "next"]
STATES = {"NOT_RUN", "IMPLEMENTED", "PARTIAL", "BLOCKED", "FAIL", "PASS"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def csv_rows(file, columns):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == columns, f"Неверные поля {file.name}")
        rows = list(reader)
        require(all(None not in row and None not in row.values() for row in rows), "Ошибка CSV")
        return rows


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Повтор JSON-ключа {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def check_pack():
    for name, digest in FILES.items():
        data = (EV / name).read_text(encoding="utf-8-sig").encode()
        require(hashlib.sha256(data).hexdigest() == digest, f"Изменён исходный набор {name}")
    rows = csv_rows(EV / "cases.csv", ["id", "stage", "subject", "action", "expected", "evidence"])
    ids = [row["id"] for row in rows]
    require(len(ids) == len(set(ids)) == 114, "Нарушена нумерация")
    orchestration = (ROOT / "00_Transactions_Clayzor_Orchestrator.md").read_text(encoding="utf-8")
    ordered = []
    for i in range(1, 15):
        stage = f"TX{i:02}"
        filename = f"prompts/{stage}.md"
        require(filename in orchestration, f"Нет ссылки на {stage}")
        spec = (ROOT / filename).read_text(encoding="utf-8")
        found = re.findall(r"^\| (TX\d{2}-\d{2}) \|", spec, re.M)
        require(found and found == [r["id"] for r in rows if r["stage"] == stage], stage)
        ordered.extend(found)
    require(ordered == ids, "Сценарии и этапы не совпадают")
    vectors = read_json(EV / "filter-vectors.json")
    data = {row["id"]: row for row in vectors["rows"]}
    reference = {case["case"]: case["expected"] for case in vectors["cases"]}
    require(list(reference) == [f"Q{i:02}" for i in range(1, 47)], "Неверные Q")
    for key, value in reference.items():
        result = value["ids"]
        require(result == sorted(set(result), reverse=True) and len(result) == value["count"], key)
        sums = {}
        for ident in result:
            row = data[ident]
            if row["amount"] is not None:
                currency = str(row["currency"])
                sums[currency] = sums.get(currency, Decimal(0)) + Decimal(row["amount"])
        require(sums == {k: Decimal(v) for k, v in value["sums"].items()}, f"Суммы {key}")
    print("Комплект согласован. 14 этапов, 114 критериев, 46 примеров поиска.")
    return ids, reference


def compare(path, reference):
    results = read_json(path)
    require(isinstance(results, dict) and set(results) == set(reference), "Нужны все Q01–Q46 ровно один раз")
    errors = []
    for key, expected in reference.items():
        actual = results[key]
        require(isinstance(actual, dict) and set(actual) == set(expected), key)
        require(isinstance(actual["ids"], list) and all(type(i) is int for i in actual["ids"]), key)
        require(type(actual["count"]) is int and isinstance(actual["sums"], dict), key)
        require(all(isinstance(v, str) and re.fullmatch(r"-?\d+(?:\.\d+)?", v)
                    for v in actual["sums"].values()), f"{key} — нужны десятичные строки")
        for field in ("ids", "count", "sums"):
            left, right = actual[field], expected[field]
            if field == "sums":
                left = {k: Decimal(v) for k, v in left.items()}
                right = {k: Decimal(v) for k, v in right.items()}
            if left != right:
                errors.append(f"{key}.{field}")
    require(not errors, "Расхождения в " + ", ".join(errors))
    print("Предоставленные ID, количество и суммы совпали по 46 примерам.")


def review(path, ids, final):
    rows = csv_rows(path, FIELDS)
    require(Counter(row["id"] for row in rows) == Counter(ids), "Потерян, добавлен или повторён исходный ID")
    counts = Counter()
    for row in rows:
        key, status = row["id"], row["status"]
        require(status in STATES, f"{key} — неверный статус")
        counts[status] += 1
        if status != "NOT_RUN":
            for col in ("version", "method", "observed", "proof"):
                require(row[col].strip().lower() not in ("", "-", "todo", "tbd", "…"), f"{key} — заполните {col}")
        if status != "PASS" and (final or status != "NOT_RUN"):
            require(row["next"].strip(), f"{key} — нужен следующий шаг")
    print(dict(sorted(counts.items())))
    return 0 if counts["PASS"] == len(ids) else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init", action="store_true")
    parser.add_argument("--review", type=Path)
    parser.add_argument("--actual", type=Path)
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    ids, reference = check_pack()
    if args.init:
        try:
            with (EV / "review.csv").open("x", encoding="utf-8", newline="") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(FIELDS)
                writer.writerows([key, "NOT_RUN", "", "", "", "", ""] for key in ids)
            print("Создан evidence/review.csv")
        except FileExistsError:
            print("Сохранён существующий evidence/review.csv")
    if args.actual:
        compare(args.actual, reference)
    if args.final:
        require(args.review and args.actual, "--final требует --review и --actual")
    return review(args.review, ids, args.final) if args.review else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError, csv.Error, ArithmeticError) as error:
        print("Ошибка проверки —", error, file=sys.stderr)
        sys.exit(1)
