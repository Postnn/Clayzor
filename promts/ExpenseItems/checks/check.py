"""Проверка комплекта ExpenseItems и реестра результатов. Python 3.9+."""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "id stage scenario action expected".split()
EXTRA = "status version method observed evidence next".split()
STAGES = {f"EI{i:02}" for i in range(1, 13)}
STATES = {"NOT_RUN", "PARTIAL", "FAIL", "BLOCKED", "PASS"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, columns):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        require(reader.fieldnames == columns, f"Неверные заголовки {path}")
        for row in reader:
            require(None not in row and None not in row.values(), f"Строка {reader.line_num}")
            key = row["id"]
            stage = row["stage"]
            require(stage in STAGES and re.fullmatch(stage + r"-[0-9]{2,}", key), f"ID {key}")
            require(key not in rows, f"Повтор {key}")
            require(all(row[k].strip() for k in BASE), f"Пустое поле {key}")
            rows[key] = row
    return rows


def verify_package():
    base = read(ROOT / "evidence/cases.csv", BASE)
    require(len(base) == 89 and {r["stage"] for r in base.values()} == STAGES, "Состав cases.csv")
    main = (ROOT / "00_ExpenseItems_Clayzor_Orchestrator.md").read_text(encoding="utf-8")
    for stage in STAGES:
        file = f"prompts/{stage}.md"
        require(file in main, f"Нет ссылки на {stage}")
        content = (ROOT / file).read_text(encoding="utf-8")
        for key, row in base.items():
            if row["stage"] == stage:
                line = "| {} | {} | {} |".format(key, row["action"], row["expected"])
                require(content.count(line) == 1, f"Расхождение с этапом {key}")
    for path in ROOT.rglob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if not target.startswith(("https://", "http://", "#")):
                require((path.parent / target.split("#")[0]).is_file(), f"Ссылка {path.name} → {target}")
    print(f"Комплект проверен. Этапов {len(STAGES)}, критериев {len(base)}.")
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true")
    mode.add_argument("--review", type=Path)
    args = parser.parse_args()
    base = verify_package()
    if args.init:
        path = ROOT / "evidence/review.csv"
        if path.exists():
            print("Существующий реестр сохранён.")
            return 0
        with path.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=BASE + EXTRA)
            writer.writeheader()
            for row in base.values():
                writer.writerow(dict(row, status="NOT_RUN", next=row["action"]))
        print("Создан evidence/review.csv")
    if not args.review:
        return 0
    rows = read(args.review, BASE + EXTRA)
    for key, original in base.items():
        require(key in rows and all(rows[key][k] == original[k] for k in BASE), f"Изменён или потерян {key}")
    for key, row in rows.items():
        status = row["status"]
        require(status in STATES, f"Неизвестный статус {key}")
        fields = {"PASS": EXTRA[1:5], "PARTIAL": EXTRA[1:], "FAIL": EXTRA[1:],
                  "BLOCKED": ["observed", "next"], "NOT_RUN": ["next"]}[status]
        for field in fields:
            require(row[field].strip() not in ("", "-", "—", "TODO"), f"{key} заполните {field}")
    totals = Counter(row["status"] for row in rows.values())
    print(f"Исходных {len(base)}, новых {len(rows)-len(base)}. {dict(totals)}")
    return 0 if totals["PASS"] == len(rows) else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error) as error:
        print(f"Ошибка проверки. {error}", file=sys.stderr)
        sys.exit(1)
