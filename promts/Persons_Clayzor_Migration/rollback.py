"""Изолированная репетиция плана Q02. Только память процесса и чтение CSV."""
from pathlib import Path
import csv


class Pilot:
    def __init__(self):
        self.route = "legacy"
        self.owner = None
        self.history = [(7, "первое")]
        self.calls = []
        self.pending = False

    def switch(self, target):
        if self.pending:
            raise RuntimeError("Требуется сверка исхода")
        self.route = target

    def begin(self):
        if self.pending:
            raise RuntimeError("Команда уже начата")
        self.pending = True
        self.owner = self.route

    def dispatch(self, caller, action):
        if not self.pending or caller != self.owner or self.calls:
            raise RuntimeError("Нет права повторной отправки")
        self.calls.append((caller, action))
        if action == "изменение":
            self.history.append((7, "второе"))

    def read(self, caller):
        if self.route != caller:
            raise RuntimeError("Переход не завершён")
        return tuple(self.history)


def reject(command, *args):
    try:
        command(*args)
    except RuntimeError:
        return
    raise AssertionError("Ожидался отказ")


def main():
    if not __debug__:
        raise RuntimeError("Запустите без -O")
    with Path(__file__).with_name("Progress.csv").open(encoding="utf-8-sig") as file:
        ids = [row["ID"] for row in csv.DictReader(file, delimiter=";")]
    assert len(set(ids)) == len(ids) == 63
    with Path(__file__).with_name("Rollback.csv").open(encoding="utf-8-sig") as file:
        plan = list(csv.DictReader(file, delimiter=";"))
    assert [row["ID"] for row in plan] == ids
    for row in plan:
        assert all(row.values())
        if row["ID"].startswith("S"):
            assert row["До"] == row["После"] == "URI_person_srv"
        assert row["Контроль"].startswith(row["ID"] + "-")
    print("Маршруты и контрольные примеры", len(plan))
    for action in ("изменение", "удаление", "звонок"):
        pilot = Pilot()
        original = pilot.read("legacy")
        pilot.switch("pilot")
        assert pilot.read("pilot") == original
        pilot.begin()
        reject(pilot.dispatch, "legacy", action)
        pilot.dispatch("pilot", action)
        reject(pilot.switch, "legacy")
        reject(pilot.dispatch, "pilot", action)
        # Исход подтверждён имитатором, после чего старый маршрут только читает.
        assert pilot.calls == [("pilot", action)]
        pilot.pending = False
        pilot.switch("legacy")
        reject(pilot.dispatch, "legacy", action)
        expected = original + (((7, "второе"),) if action == "изменение" else ())
        assert pilot.read("legacy") == expected
        assert len(pilot.calls) == 1
        print(action, "модель перехода OK")


if __name__ == "__main__":
    main()
