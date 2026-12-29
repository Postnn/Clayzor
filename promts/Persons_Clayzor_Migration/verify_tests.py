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

    @staticmethod
    def stage(completed, connection_attempts=2, open_connections=0):
        return {
            "isolated": True, "requiredTransports": True,
            "transport": "Browser04GuardedConnection(ScriptedConnection)",
            "transportTypes": ["Browser04GuardedConnection"], "recipientPolicy": "loopback-only",
            "serverSettings": "in-memory", "backgroundOperations": list(range(11)),
            "backgroundOperationsPending": 0, "loggingProviders": ["ConsoleLoggerProvider"],
            "openConnections": open_connections, "openConnectionsAtSeal": 0,
            "forcedConnectionCloses": 0, "connectionAttempts": connection_attempts,
            "preferenceLoads": 0, "preferenceSaves": 0, "postflightCompleted": completed,
            "unknownCommands": [], "blockedTransports": []
        }

    def write_fixture(self):
        run = ET.Element("TestRun")
        ET.SubElement(run, "Times", start="2026-12-29T00:00:00+00:00",
                      finish="2026-12-29T01:00:00+00:00")
        results = ET.SubElement(run, "Results")
        definitions = ET.SubElement(run, "TestDefinitions")
        scenario_text = json.dumps([{"key": "Tab", "shift": True}])
        scenario_digest = hashlib.sha256(scenario_text.encode("utf-8")).hexdigest()
        for index, (method, name) in enumerate(browser04_evidence.METHODS.items()):
            test_id = f"test-{index}"
            start = f"2026-12-29T00:{index:02d}:00+00:00"
            finish = f"2026-12-29T00:{index:02d}:30+00:00"
            result = ET.SubElement(results, "UnitTestResult", testId=test_id, testName=method,
                                   outcome="Passed", startTime=start, endTime=finish)
            output = ET.SubElement(result, "Output")
            ET.SubElement(output, "StdOut").text = (f"Browser04-RunId: {self.run_ids[index]}\n"
                f"Browser04-ScenarioSha256: {self.run_ids[index]} {scenario_digest}")
            definition = ET.SubElement(definitions, "UnitTest", id=test_id)
            ET.SubElement(definition, "TestMethod", name=method)
            data = {
                "execution": {
                    "runId": self.run_ids[index],
                    "scenario": Path(name).stem,
                    "scenarioFile": f"browser04-r8-{Path(name).stem.split('-', 1)[1]}.json",
                    "scenarioSha256": scenario_digest,
                    "startedAt": f"2026-12-29T00:{index:02d}:05+00:00",
                    "finishedAt": f"2026-12-29T00:{index:02d}:10+00:00",
                },
                "steps": [{"step": 1, "action": "key", "result": "PASS"}],
                "exceptions": [],
                "networkFailures": [],
                "isolation": {
                    "preflight": self.stage(False, connection_attempts=0),
                    "seal": self.stage(False, open_connections=2),
                    "postflight": self.stage(True),
                    "final": self.stage(True),
                    "observations": [
                        *[{"phase": "sealed", "snapshot": self.stage(False, open_connections=2)} for _ in range(20)],
                        *[{"phase": "completed", "snapshot": self.stage(True)} for _ in range(20)]
                    ],
                    "stopEvidence": {"profileQueryError": None, "taskkillError": None,
                                     "taskkillExitCode": None, "ownerValidationErrors": [], "descendantStops": [],
                                     "terminationErrors": [], "chromeStopped": True, "stopFailure": False,
                                     "chromeExited": True,
                                     "chromeError": None, "chromeExitCode": 0, "chromeSignal": None,
                                     "gracefulStopAttempted": True, "gracefulStopSucceeded": True,
                                     "gracefulStopError": None, "profileChromeProcessIds": []},
                    "passwordCache": {"blank": False, "timestampType": "string"},
                    "cleanupErrors": [],
                    "cleanupSkipped": [],
                },
            }
            (self.evidence / name).write_text(json.dumps(data), encoding="utf-8")
            scenario = self.root / f"browser04-r8-{Path(name).stem.split('-', 1)[1]}.json"
            scenario.write_text(scenario_text, encoding="utf-8")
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

    def test_stop_status_root_code_and_chrome_error_are_rejected(self):
        for field, value in [("stopFailure", True), ("taskkillExitCode", 255), ("chromeError", "spawn failed")]:
            with self.subTest(field=field):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["isolation"]["stopEvidence"].update(
                    **{field: value}))
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx)

    def test_non_isolated_final_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["isolation"]["final"].update(isolated=False))
        with self.assertRaises(AssertionError):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_descendant_and_owner_errors_are_rejected(self):
        mutations = [
            lambda stop: stop.update(descendantStops=[{"id": 200, "exitCode": 255, "error": None}]),
            lambda stop: stop.update(descendantStops=[{"id": 200, "exitCode": 0, "error": "denied"}]),
            lambda stop: stop.update(ownerValidationErrors=["mismatch"])
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: mutation(data["isolation"]["stopEvidence"]))
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx)

    def test_observation_phase_isolation_and_pending_are_rejected(self):
        mutations = [
            lambda data: data["isolation"]["observations"][0].update(phase="completed"),
            lambda data: data["isolation"]["observations"][5]["snapshot"].update(isolated=False),
            lambda data: data["isolation"]["observations"][5]["snapshot"].update(backgroundOperationsPending=1),
            lambda data: data["isolation"]["postflight"].update(backgroundOperationsPending=1)
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.write_fixture()
                self.update_json("b0402-enter.json", mutation)
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx)

    def test_replaced_run_id_is_rejected_after_manifest_recalculation(self):
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(
            runId="11111111-1111-4111-8111-111111111111"))
        with self.assertRaisesRegex(AssertionError, "runId не принадлежит результату TRX"):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_failed_or_reordered_scenario_step_is_rejected(self):
        for action, result in [("wait", "FAIL"), ("click", "PASS")]:
            with self.subTest(action=action, result=result):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["steps"][0].update(
                    action=action, result=result))
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx)

    def test_descendant_exit_zero_and_128_are_accepted(self):
        for exit_code in [0, 128]:
            with self.subTest(exit_code=exit_code):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["isolation"]["stopEvidence"].update(
                    descendantStops=[{"id": 200, "exitCode": exit_code, "error": None}]))
                self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx))

    def test_unlisted_log_is_rejected(self):
        (self.evidence / "untracked.log").write_text("unexpected", encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "Манифест не совпадает с каталогом"):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_missing_or_non_isolated_preflight_is_rejected(self):
        mutations = [
            lambda data: data["isolation"].pop("preflight"),
            lambda data: data["isolation"]["preflight"].update(isolated=False),
            lambda data: data["isolation"]["preflight"].update(requiredTransports=False),
            lambda data: data["isolation"]["preflight"].update(blockedTransports=["blocked"])
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.write_fixture()
                self.update_json("b0402-enter.json", mutation)
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx)

    def test_final_required_transports_and_blocked_transports_are_rejected(self):
        for field, value in [("requiredTransports", False), ("blockedTransports", ["blocked"])]:
            with self.subTest(field=field):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["isolation"]["final"].update(
                    **{field: value}))
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx)

    def test_shift_tab_to_tab_replacement_is_rejected(self):
        scenario = self.root / "browser04-r8-enter.json"
        scenario.write_text(json.dumps([{"key": "Tab"}]), encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "SHA-256 не совпадает"):
            browser04_evidence.verify(self.evidence, self.trx)
        digest = hashlib.sha256(scenario.read_bytes()).hexdigest()
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(scenarioSha256=digest))
        with self.assertRaisesRegex(AssertionError, "не привязан к runId в TRX"):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_missing_scenario_hash_in_trx_is_rejected(self):
        root = ET.parse(self.trx).getroot()
        for result in root.findall(".//{*}UnitTestResult"):
            if result.get("testName") == "B0402NativeEnterOpensMenuOnce":
                stdout = result.find("{*}Output/{*}StdOut")
                stdout.text = stdout.text.splitlines()[0]
        ET.ElementTree(root).write(self.trx, encoding="utf-8", xml_declaration=True)
        with self.assertRaisesRegex(AssertionError, "не привязан к runId в TRX"):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_uppercase_run_id_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(
            runId="AAAAAAAA-AAAA-4AAA-8AAA-AAAAAAAAAAAA"))
        with self.assertRaises(AssertionError):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_completed_observation_with_open_connections_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["isolation"]["observations"][20]["snapshot"].update(
            openConnections=1))
        with self.assertRaises(AssertionError):
            browser04_evidence.verify(self.evidence, self.trx)

    def test_shared_stage_matrix_has_identical_verifier_outcomes(self):
        cases_path = Path(__file__).parents[2] / "tests" / "Clayzor.Lib.Web.Controls.Tests" / "browser04-stage-cases.json"
        cases = json.loads(cases_path.read_text(encoding="utf-8"))
        for item in cases["stages"]:
            with self.subTest(case=item["name"]):
                snapshot = self.stage(False)
                snapshot.update(item["change"])
                if item["valid"]:
                    browser04_evidence.check_stage(snapshot, item["stage"])
                else:
                    with self.assertRaises(AssertionError):
                        browser04_evidence.check_stage(snapshot, item["stage"])

    def test_shared_stop_matrix_is_rejected_by_full_verifier(self):
        cases_path = Path(__file__).parents[2] / "tests" / "Clayzor.Lib.Web.Controls.Tests" / "browser04-stage-cases.json"
        cases = json.loads(cases_path.read_text(encoding="utf-8"))
        for item in cases["stop"]:
            with self.subTest(case=item["name"]):
                self.write_fixture()
                def mutate(data):
                    stop = data["isolation"]["stopEvidence"]
                    stop.update(item.get("change", {}))
                    if item.get("remove"):
                        stop.pop(item["remove"])
                self.update_json("b0402-enter.json", mutate)
                if item["valid"]:
                    self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx))
                else:
                    with self.assertRaises(AssertionError):
                        browser04_evidence.verify(self.evidence, self.trx)

    def test_shared_completion_matrix_is_rejected_by_full_verifier(self):
        cases_path = Path(__file__).parents[2] / "tests" / "Clayzor.Lib.Web.Controls.Tests" / "browser04-stage-cases.json"
        cases = json.loads(cases_path.read_text(encoding="utf-8"))
        for item in cases["completion"]:
            with self.subTest(case=item["name"]):
                self.write_fixture()
                def mutate(data):
                    isolation = data["isolation"]
                    isolation["final"].update(item.get("finalChange", {}))
                    observation = isolation["observations"][item.get("observationIndex", 39)]
                    observation["snapshot"].update(item.get("observationChange", {}))
                    if "observationPhase" in item:
                        observation["phase"] = item["observationPhase"]
                    if item.get("shortObservations"):
                        isolation["observations"] = isolation["observations"][:1]
                    if "cleanupSkipped" in item:
                        isolation["cleanupSkipped"] = item["cleanupSkipped"]
                self.update_json("b0402-enter.json", mutate)
                if item["valid"]:
                    self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx))
                else:
                    with self.assertRaises(AssertionError):
                        browser04_evidence.verify(self.evidence, self.trx)

    def test_r9_scenarios_use_lf_independently_of_evidence_directory_name(self):
        for method, name in browser04_evidence.METHODS.items():
            suffix = Path(name).stem.split('-', 1)[1]
            old_path = self.root / f"browser04-r8-{suffix}.json"
            new_path = self.root / f"browser04-r9-{suffix}.json"
            old_path.rename(new_path)
            result_path = self.evidence / name
            data = json.loads(result_path.read_text(encoding="utf-8"))
            data["execution"]["scenarioFile"] = new_path.name
            result_path.write_text(json.dumps(data), encoding="utf-8", newline="\n")
        self.write_manifest()
        self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx))
        changed = self.root / "browser04-r9-enter.json"
        changed.write_bytes(changed.read_bytes() + b"\r")
        with self.assertRaisesRegex(AssertionError, "должен быть LF"):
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
