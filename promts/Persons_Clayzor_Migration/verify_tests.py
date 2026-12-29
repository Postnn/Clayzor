"""Отрицательные и положительные проверки строгого чтения реестров."""
import hashlib
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET

import verify


spec = importlib.util.spec_from_file_location(
    "verify_browser04_evidence", Path(__file__).parent / "evidence" / "verify-browser04-evidence.py")
browser04_evidence = importlib.util.module_from_spec(spec)
spec.loader.exec_module(browser04_evidence)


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


class VerifyBrowser04EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.evidence = self.root / "browser04-test"
        self.evidence.mkdir()
        self.trx = self.root / "delivery.trx"
        self.run_ids = [f"00000000-0000-4000-8000-{index:012d}" for index in range(10)]
        self.write_fixture()

    def write_fixture(self):
        run = ET.Element("TestRun")
        ET.SubElement(run, "Times", start="2026-12-29T00:00:00+00:00",
                      finish="2026-12-29T01:00:00+00:00")
        results = ET.SubElement(run, "Results")
        definitions = ET.SubElement(run, "TestDefinitions")
        for index, (method, name) in enumerate(browser04_evidence.METHODS.items()):
            test_id = f"test-{index}"
            start = f"2026-12-29T00:{index:02d}:00+00:00"
            finish = f"2026-12-29T00:{index:02d}:30+00:00"
            ET.SubElement(results, "UnitTestResult", testId=test_id, testName=method,
                          outcome="Passed", startTime=start, endTime=finish)
            definition = ET.SubElement(definitions, "UnitTest", id=test_id)
            ET.SubElement(definition, "TestMethod", name=method)
            data = {
                "execution": {
                    "runId": self.run_ids[index],
                    "scenario": Path(name).stem,
                    "startedAt": f"2026-12-29T00:{index:02d}:05+00:00",
                    "finishedAt": f"2026-12-29T00:{index:02d}:10+00:00",
                },
                "isolation": {
                    "seal": {"postflightCompleted": False},
                    "postflight": {"postflightCompleted": True},
                    "final": {"postflightCompleted": True, "openConnections": 0,
                              "backgroundOperationsPending": 0},
                    "observations": [None] * 40,
                    "stopEvidence": {"profileQueryError": None, "taskkillError": None,
                                     "terminationErrors": [], "chromeStopped": True,
                                     "gracefulStopAttempted": True, "gracefulStopSucceeded": True,
                                     "gracefulStopError": None, "profileChromeProcessIds": []},
                    "passwordCache": {"blank": False, "timestampType": "string"},
                },
            }
            (self.evidence / name).write_text(json.dumps(data), encoding="utf-8")
        ET.ElementTree(run).write(self.trx, encoding="utf-8", xml_declaration=True)
        self.write_manifest()

    def write_manifest(self):
        lines = []
        for path in sorted(self.evidence.glob("*.json")):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            lines.append(f"{digest}  {self.evidence.name}/{path.name}")
        (self.evidence / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def update_json(self, name, update):
        path = self.evidence / name
        data = json.loads(path.read_text(encoding="utf-8"))
        update(data)
        path.write_text(json.dumps(data), encoding="utf-8")
        self.write_manifest()

    def test_valid_run_does_not_depend_on_copy_mtime(self):
        for path in self.evidence.glob("*.json"):
            os.utime(path, (0, 0))
        methods, manifest = browser04_evidence.verify(self.evidence, self.trx)
        self.assertEqual((10, 10), (methods, manifest))

    def test_json_without_execution_is_rejected(self):
        name = "b0401-print-failure.json"
        self.update_json(name, lambda data: data.pop("execution"))
        with self.assertRaises(KeyError):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_execution_outside_its_test_result_is_rejected(self):
        name = "b0401-print-failure.json"
        self.update_json(name, lambda data: data["execution"].update(
            startedAt="2026-12-29T02:00:00+00:00", finishedAt="2026-12-29T02:00:01+00:00"))
        with self.assertRaisesRegex(AssertionError, "не принадлежит результату TRX"):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_duplicate_run_id_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(
            runId=self.run_ids[0]))
        with self.assertRaisesRegex(AssertionError, "Повторный runId"):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_manifest_cannot_hash_another_directory(self):
        manifest = self.evidence / "SHA256SUMS"
        lines = manifest.read_text(encoding="utf-8").splitlines()
        lines[0] = lines[0].replace(f"{self.evidence.name}/", "other/")
        manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "Посторонний путь SHA256SUMS"):
            browser04_evidence.verify(self.evidence, self.trx)


if __name__ == "__main__":
    unittest.main()
