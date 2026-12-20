"""Отрицательные и положительные проверки строгого чтения реестров."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify


class VerifyRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.patch = patch.object(verify, "root", self.root)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def write(self, name, body):
        (self.root / name).write_text(body, encoding="utf-8-sig", newline="")

    def checks(self, row):
        self.write("Checks.csv", ";".join(verify.HEADERS["Checks.csv"]) + "\n" + row)
        return verify.rows("Checks.csv")

    def test_extra_delimiter_is_rejected_with_line(self):
        with self.assertRaisesRegex(ValueError, r"Checks\.csv:2.*получено 8"):
            self.checks("P01-A;Задание;Критерий;TODO;Тест;Результат;лишний;evidence/x.md")

    def test_missing_column_is_rejected(self):
        with self.assertRaisesRegex(ValueError, r"Checks\.csv:2.*получено 6"):
            self.checks("P01-A;Задание;Критерий;TODO;Тест;Результат")

    def test_unknown_status_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "недопустимый статус"):
            self.checks("P01-A;Задание;Критерий;UNKNOWN;Тест;Результат;evidence/x.md")

    def test_quoted_delimiter_is_preserved(self):
        row = self.checks('P01-A;Задание;"Критерий; с разделителем";TODO;Тест;Результат;evidence/x.md')[0]
        self.assertEqual("Критерий; с разделителем", row["Критерий"])

    def test_interface_operation_pair_must_be_unique(self):
        header = ";".join(verify.HEADERS["Interfaces.csv"])
        row = "P05;search.aspx;Что;Кто;Стенд;Решение;Доказательство;TODO"
        self.write("Interfaces.csv", header + "\n" + row + "\n" + row)
        with self.assertRaisesRegex(ValueError, "повтор ключа"):
            verify.rows("Interfaces.csv")

    def test_pass_requires_existing_local_evidence(self):
        row = {"ID": "P01-A", "Статус": "PASS", "Сборка и свидетельство": "evidence/missing.md"}
        with self.assertRaisesRegex(ValueError, "отсутствует свидетельство"):
            verify.validate_pass_evidence(row)
        (self.root / "evidence").mkdir()
        (self.root / "evidence/missing.md").write_text("fixture", encoding="utf-8")
        verify.validate_pass_evidence(row)


if __name__ == "__main__":
    unittest.main()
