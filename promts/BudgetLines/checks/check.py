"""Проверка комплекта и реестра BudgetLines. Не запускает приложение."""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "evidence/cases.csv"
COLUMNS = "id stage method scenario expected status revision action actual evidence next".split()
STAGES = [f"BL{i:02}" for i in range(1, 13)]
STATUS = ("NOT_RUN", "PARTIAL", "BLOCKED", "FAIL", "PASS")
DIGEST = "595362368060e38bbb251782f5ffd05cc44889d4c9f06d759e849f5f042cd77d"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_rows(path):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src, strict=True)
        require(reader.fieldnames == COLUMNS, f"{path}: неверные столбцы")
        for row in reader:
            require(None not in row and None not in row.values(), f"CSV {reader.line_num}: число полей")
            key = row["id"]
            require(key not in rows, f"{key}: повтор")
            require(row["stage"] in STAGES and key.startswith(row["stage"] + "-"), f"{key}: этап")
            require(all(row[k].strip() for k in COLUMNS[:5]), f"{key}: пустой критерий")
            rows[key] = row
    return rows


def check_package():
    normalized = BASE.read_text(encoding="utf-8-sig").strip().encode()
    require(hashlib.sha256(normalized).hexdigest() == DIGEST, "Изменён исходный набор критериев")
    base = read_rows(BASE)
    require(len(base) == 88, "Нужны 88 исходных проверок")
    documents = ["START.md", "00_BudgetLines_Clayzor_Orchestrator.md", "01_Implementation.md",
                 "02_Legacy.md", "03_ClayTree.md", "04_Launcher.md", "05_Acceptance.md"]
    documents += [f"prompts/{stage}.md" for stage in STAGES]
    for name in documents:
        path = ROOT / name
        body = path.read_text(encoding="utf-8")
        require(body.strip(), f"{name}: пустой документ")
        for target in re.findall(r"\]\(([^)]+)\)", body):
            if target.startswith("https://"):
                continue
            link = (path.parent / target.split("#")[0]).resolve()
            require(ROOT in link.parents and link.is_file(), f"{name}: нет файла {target}")
    order = (ROOT / documents[1]).read_text(encoding="utf-8")
    for stage in STAGES:
        require(f"(prompts/{stage}.md)" in order, f"{stage}: отсутствует в оркестраторе")
        body = (ROOT / "prompts" / f"{stage}.md").read_text(encoding="utf-8")
        keys = re.findall(r"^\| (BL\d{2}-\d{2}) \|", body, re.MULTILINE)
        expected = [k for k in base if base[k]["stage"] == stage]
        require(keys and keys == expected, f"{stage}: разошлись ID")
        for key in keys:
            row = base[key]
            require(f"| {key} | {row['scenario']} | {row['expected']} |" in body, f"{key}: текст критерия")
    return base


def check_review(path, base):
    current = read_rows(path)
    require(base.keys() <= current.keys(), f"Пропуски: {sorted(base.keys() - current.keys())}")
    for key, row in current.items():
        if key in base:
            require(all(row[f] == base[key][f] for f in COLUMNS[:5]), f"{key}: критерий изменён")
        else:
            require(re.fullmatch(r"BL\d{2}-X\d{3}", key), f"{key}: неверный добавочный ID")
        status = row["status"]
        require(status in STATUS, f"{key}: неизвестный статус")
        if status == "PASS":
            for field in ("revision", "action", "actual", "evidence"):
                require(row[field].strip().lower() not in ("", "-", "—", "n/a", "todo", "tbd", "?"),
                        f"{key}: заполни {field}")
        elif status != "NOT_RUN":
            require(row["actual"].strip() and row["next"].strip(), f"{key}: заполни actual и next")
    for label, included in (("Исходные", True), ("Новые", False)):
        counts = Counter(v["status"] for k, v in current.items() if (k in base) == included)
        print(label, " ".join(f"{s}={counts[s]}" for s in STATUS))
    return 0 if all(row["status"] == "PASS" for row in current.values()) else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true")
    mode.add_argument("--review", type=Path)
    args = parser.parse_args()
    base = check_package()
    print("Комплект BL01–BL12 проверен. Критериев:", len(base))
    if args.init:
        path = ROOT / "evidence/review.csv"
        with path.open("xb") as dst:
            dst.write(BASE.read_bytes())
        print(path)
    if args.review:
        require(args.review.resolve() != BASE.resolve(), "Укажи рабочий review.csv")
        return check_review(args.review, base)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        sys.exit(1)
