"""Проверка связности пакета. Запускать через python verify.py, Python 3.9+."""
import csv
import re
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent

HEADERS = {
    "Progress.csv": ["Порядок", "ID", "Задание", "Зависимости", "Статус", "Реализация", "Тесты", "Стенд", "Решение или блокер"],
    "Checks.csv": ["ID", "Задание", "Критерий", "Статус", "Тест или сценарий", "Фактический результат", "Сборка и свидетельство"],
    "Interfaces.csv": ["Задание", "Точка входа или операция", "Что установить", "Потребитель и ответственный", "Исходный стенд и версия", "Целевое решение", "Доказательство", "Статус"],
}
STATUSES = {"TODO", "ACTIVE", "IMPLEMENTED", "BLOCKED", "PASS", "DEFERRED", "SKIP"}


def require(test, message):
    if not test:
        raise ValueError(message)


def rows(name):
    with (root / name).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter=";")
        header = next(reader, None)
        require(header == HEADERS[name], f"{name}: неверный заголовок")
        result = []
        keys = set()
        for values in reader:
            line = reader.line_num
            require(len(values) == len(header), f"{name}:{line}: ожидается {len(header)} полей, получено {len(values)}")
            row = dict(zip(header, values))
            require(row["Статус"] in STATUSES, f"{name}:{line}: недопустимый статус {row['Статус']!r}")
            key_columns = ("Задание", "Точка входа или операция") if name == "Interfaces.csv" else ("ID",)
            key = tuple(row[column] for column in key_columns)
            require(key not in keys, f"{name}:{line}: повтор ключа {key}")
            keys.add(key)
            result.append(row)
        return result


def validate_pass_evidence(row):
    if row["Статус"] != "PASS":
        return
    references = re.findall(r"(?:evidence/[^;]+\.(?:md|txt|png)|Interfaces\.csv)", row["Сборка и свидетельство"])
    require(references, f"{row['ID']}: PASS без локального свидетельства")
    for reference in references:
        require((root / reference).is_file(), f"{row['ID']}: отсутствует свидетельство {reference}")

def main():
    plan, checks = rows("Progress.csv"), rows("Checks.csv")
    order = [row["ID"] for row in plan]
    expected = {f"{p}{i:02}" for p, count in (("P",45),("S",16),("Q",2)) for i in range(1,count+1)}
    require(set(order) == expected and len(order) == len(expected), "Нарушен состав заданий")
    orchestrator = (root / "00_Persons_Clayzor_Orchestrator.md").read_text(encoding="utf-8")
    files = re.findall(r"\]\((tasks/[PSQ]\d\d[^)]*\.md)\)", orchestrator)
    require([Path(f).stem[:3] for f in files] == order, "Порядок файлов отличается от плана")
    require(len(list((root / "tasks").glob("*.md"))) == len(order), "Лишние или потерянные файлы")
    seen = set()
    for pos,(row, filename) in enumerate(zip(plan,files),1):
        code = row["ID"]
        deps = set(filter(None, row["Зависимости"].split(", ")))
        require(deps <= seen and int(row["Порядок"]) == pos, f"{code} — неверный порядок или цикл")
        txt = (root / filename).read_text(encoding="utf-8")
        require(txt.startswith("# "+code+" · ") and f"Шаг {pos} из " in txt, filename)
        for suf in ("A","B"):
            require(code+"-"+suf in txt, filename+" — нет критерия")
        require("https://github.com/" in txt, filename+" — нет источника")
        seen.add(code)
    ids = Counter(row["ID"] for row in checks)
    for code in expected:
        for suf in ("A", "B"):
            require(ids[code+"-"+suf] == 1, code+" — критерий не уникален")
    require(all(ids[f"E{i:02}"] == 1 for i in range(1,57)), "Сквозные сценарии неполны")
    criteria = {rid for rid in ids if re.fullmatch(r"[PSQ]\d{2}-C",rid)}
    require(len(criteria) == 37 and len(checks) == 219 and len(ids) == len(checks), "Неполная матрица")
    review = (root / "04_Client_Review.md").read_text(encoding="utf-8")
    expected_ids = {code+"-"+suffix for code in order for suffix in "AB"} | criteria | {f"E{i:02}" for i in range(1,57)}
    require(set(ids)==expected_ids, "Неверные ID проверок")
    for row in checks:
        rid = row["ID"]
        validate_pass_evidence(row)
        if not rid.startswith("E"):
            doc = (root / files[order.index(rid[:3])]).read_text(encoding="utf-8")
            require("**"+rid+"**. "+row["Критерий"] in doc, rid+" — отличие текста промта от матрицы")
        if rid in criteria:
            require("**"+rid+"** · "+row["Критерий"] in review, rid+" — нет в дополнениях")
    acceptance = (root / "03_Acceptance.md").read_text(encoding="utf-8")
    require(re.findall(r"^\| (E\d{2}) \|",acceptance,re.M) == [f"E{i:02}" for i in range(1,57)], "Сценарии E")
    deps = {r["ID"]: set(r["Зависимости"].split(", ")) for r in plan}
    for owner,required in (("P05","P42"),("P09","P43"),("P10","P43"),("P45","P37"),("Q02","Q01")):
        require(required in deps[owner],owner+" — отсутствует "+required)
    require(deps["Q01"]=={i for i in order if not i.startswith("Q")}, "Q01 не охватывает все задания")
    require(all(i["Задание"] in expected for i in rows("Interfaces.csv")), "Неизвестный владелец интерфейса")
    replay = (root / "evidence/replay.txt").read_text(encoding="utf-8")
    require(re.findall(r"^JS(\d+)",replay,re.M) == [f"{i:02}" for i in range(1,11)], "Нет протокола JS")
    links = 0
    for doc in root.rglob("*.md"):
        content = doc.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", content):
            if target.startswith("https://"):
                continue
            path = (doc.parent / target.split("#")[0]).resolve()
            require(root in path.parents and path.is_file(), f"{doc.name} — {target}")
            links += 1
    print(f"OK. Заданий {len(plan)}, критериев и сценариев {len(checks)}, внутренних ссылок {links}.")
    print("Только проверка пакета. Продуктовые тесты не запускались.")
    print("Статусы заданий",dict(Counter(row["Статус"] for row in plan)))

if __name__ == "__main__":
    main()
