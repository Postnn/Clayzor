"""Отрицательные и положительные проверки строгого чтения реестров."""
import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path, PureWindowsPath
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
        paths = [*self.evidence.glob("*.json")]
        if (self.evidence / "b0401-print-1-synthetic.pdf").exists():
            paths.append(self.evidence / "b0401-print-1-synthetic.pdf")
        for path in sorted(paths):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            lines.append(f"{digest}  {self.evidence.name}/{path.name}")
        (self.evidence / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def update_json(self, name, update):
        path = self.evidence / name
        data = json.loads(path.read_text(encoding="utf-8"))
        update(data)
        path.write_text(json.dumps(data), encoding="utf-8")
        self.write_manifest()

    def use_profile(self, profile):
        for name in browser04_evidence.METHODS.values():
            suffix = Path(name).stem.split('-', 1)[1]
            source = self.root / f"browser04-r8-{suffix}.json"
            source_bytes = source.read_bytes()
            (self.root / f"browser04-{profile}-{suffix}.json").write_bytes(source_bytes)
            result_path = self.evidence / name
            data = json.loads(result_path.read_text(encoding="utf-8"))
            data["execution"]["scenarioFile"] = f"browser04-{profile}-{suffix}.json"
            result_path.write_text(json.dumps(data), encoding="utf-8")
        self.write_manifest()

    def test_valid_run_does_not_depend_on_copy_mtime(self):
        for path in self.evidence.glob("*.json"):
            os.utime(path, (0, 0))
        methods, manifest = browser04_evidence.verify(self.evidence, self.trx, "r8")
        self.assertEqual((10, 10), (methods, manifest))

    def test_json_without_execution_is_rejected(self):
        name = "b0401-print-failure.json"
        self.update_json(name, lambda data: data.pop("execution"))
        with self.assertRaises(KeyError):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_execution_outside_its_test_result_is_rejected(self):
        name = "b0401-print-failure.json"
        self.update_json(name, lambda data: data["execution"].update(
            startedAt="2026-12-29T02:00:00+00:00", finishedAt="2026-12-29T02:00:01+00:00"))
        with self.assertRaisesRegex(AssertionError, "не принадлежит результату TRX"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_duplicate_run_id_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(
            runId=self.run_ids[0]))
        with self.assertRaisesRegex(AssertionError, "Повторный runId"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_stop_status_root_code_and_chrome_error_are_rejected(self):
        for field, value in [("stopFailure", True), ("taskkillExitCode", 255), ("chromeError", "spawn failed")]:
            with self.subTest(field=field):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["isolation"]["stopEvidence"].update(
                    **{field: value}))
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_non_isolated_final_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["isolation"]["final"].update(isolated=False))
        with self.assertRaises(AssertionError):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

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
                    browser04_evidence.verify(self.evidence, self.trx, "r8")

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
                    browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_replaced_run_id_is_rejected_after_manifest_recalculation(self):
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(
            runId="11111111-1111-4111-8111-111111111111"))
        with self.assertRaisesRegex(AssertionError, "runId не принадлежит результату TRX"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_failed_or_reordered_scenario_step_is_rejected(self):
        for action, result in [("wait", "FAIL"), ("click", "PASS")]:
            with self.subTest(action=action, result=result):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["steps"][0].update(
                    action=action, result=result))
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_descendant_exit_zero_and_128_are_accepted(self):
        for exit_code in [0, 128]:
            with self.subTest(exit_code=exit_code):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["isolation"]["stopEvidence"].update(
                    descendantStops=[{"id": 200, "exitCode": exit_code, "error": None}]))
                self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx, "r8"))

    def test_unlisted_log_is_rejected(self):
        (self.evidence / "untracked.log").write_text("unexpected", encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "Манифест не совпадает с каталогом"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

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
                    browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_final_required_transports_and_blocked_transports_are_rejected(self):
        for field, value in [("requiredTransports", False), ("blockedTransports", ["blocked"])]:
            with self.subTest(field=field):
                self.write_fixture()
                self.update_json("b0402-enter.json", lambda data: data["isolation"]["final"].update(
                    **{field: value}))
                with self.assertRaises(AssertionError):
                    browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_shift_tab_to_tab_replacement_is_rejected(self):
        scenario = self.root / "browser04-r8-enter.json"
        scenario.write_text(json.dumps([{"key": "Tab"}]), encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "SHA-256 не совпадает"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")
        digest = hashlib.sha256(scenario.read_bytes()).hexdigest()
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(scenarioSha256=digest))
        with self.assertRaisesRegex(AssertionError, "не привязан к runId в TRX"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_missing_scenario_hash_in_trx_is_rejected(self):
        root = ET.parse(self.trx).getroot()
        for result in root.findall(".//{*}UnitTestResult"):
            if result.get("testName") == "B0402NativeEnterOpensMenuOnce":
                stdout = result.find("{*}Output/{*}StdOut")
                stdout.text = stdout.text.splitlines()[0]
        ET.ElementTree(root).write(self.trx, encoding="utf-8", xml_declaration=True)
        with self.assertRaisesRegex(AssertionError, "не привязан к runId в TRX"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_uppercase_run_id_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["execution"].update(
            runId="AAAAAAAA-AAAA-4AAA-8AAA-AAAAAAAAAAAA"))
        with self.assertRaises(AssertionError):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

    def test_completed_observation_with_open_connections_is_rejected(self):
        self.update_json("b0402-enter.json", lambda data: data["isolation"]["observations"][20]["snapshot"].update(
            openConnections=1))
        with self.assertRaises(AssertionError):
            browser04_evidence.verify(self.evidence, self.trx, "r8")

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
                    self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx, "r8"))
                else:
                    with self.assertRaises(AssertionError):
                        browser04_evidence.verify(self.evidence, self.trx, "r8")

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
                    self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx, "r8"))
                else:
                    with self.assertRaises(AssertionError):
                        browser04_evidence.verify(self.evidence, self.trx, "r8")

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
        self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx, "r9"))
        changed = self.root / "browser04-r9-enter.json"
        changed.write_bytes(changed.read_bytes() + b"\r")
        with self.assertRaisesRegex(AssertionError, "должен быть LF"):
            browser04_evidence.verify(self.evidence, self.trx, "r9")

    def test_explicit_r8_profile_keeps_legacy_scenario_fallback(self):
        self.update_json("b0402-enter.json", lambda data: data["execution"].pop("scenarioFile"))
        self.assertEqual((10, 10), browser04_evidence.verify(self.evidence, self.trx, "r8"))

    def test_r9_requires_exact_scenario_before_reading_substitute(self):
        mutations = [
            lambda execution: execution.pop("scenarioFile"),
            lambda execution: execution.update(scenarioFile=""),
            lambda execution: execution.update(scenarioFile="browser04-r8-enter.json"),
            lambda execution: execution.update(scenarioFile="browser04-r9-print.json"),
            lambda execution: execution.update(scenarioFile="../browser04-r9-enter.json"),
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.write_fixture()
                self.use_profile("r9")
                self.update_json("b0402-enter.json", lambda data: mutation(data["execution"]))
                (self.root / "browser04-r9-enter.json").unlink()
                with self.assertRaisesRegex(AssertionError, "принадлежит профилю r9"):
                    browser04_evidence.verify(self.evidence, self.trx, "r9")

    def test_r10_requires_exact_scenario_before_reading_substitute(self):
        mutations = [
            lambda execution: execution.pop("scenarioFile"),
            lambda execution: execution.update(scenarioFile="browser04-r9-enter.json"),
            lambda execution: execution.update(scenarioFile="browser04-r10-print.json"),
            lambda execution: execution.update(scenarioFile="../browser04-r10-enter.json"),
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.write_fixture()
                self.prepare_r10()
                self.update_json("b0402-enter.json", lambda data: mutation(data["execution"]))
                (self.root / "browser04-r10-enter.json").unlink()
                with self.assertRaisesRegex(AssertionError, "принадлежит профилю r10"):
                    browser04_evidence.verify(self.evidence, self.trx, "r10")

    def test_unknown_profile_and_optimized_python_never_pass(self):
        with self.assertRaisesRegex(AssertionError, "Неизвестный профиль"):
            browser04_evidence.verify(self.evidence, self.trx, "unknown")
        script = Path(browser04_evidence.__file__)
        completed = subprocess.run(
            [sys.executable, "-O", str(script), str(self.evidence), str(self.trx), "--profile", "r8"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertNotEqual(0, completed.returncode)
        self.assertNotIn("EVIDENCE OK", completed.stdout)

    def test_real_r9_package_rejects_missing_and_r8_scenarios_for_every_method(self):
        source = Path(__file__).parent / "evidence"
        original = source / "browser04-r9"
        self.assertEqual((10, 28), browser04_evidence.verify(
            original, original / "browser04-r9-delivery.trx", "r9"))
        for mode in ("missing", "r8"):
            for name in browser04_evidence.METHODS.values():
                with self.subTest(mode=mode, name=name):
                    work = Path(self.temp.name) / f"{mode}-{name}"
                    work.mkdir()
                    evidence = work / "browser04-r9"
                    shutil.copytree(original, evidence)
                    for scenario in source.glob("browser04-r[89]-*.json"):
                        shutil.copy2(scenario, work / scenario.name)
                    result_path = evidence / name
                    data = json.loads(result_path.read_text(encoding="utf-8"))
                    suffix = Path(name).stem.split('-', 1)[1]
                    if mode == "missing":
                        data["execution"].pop("scenarioFile")
                    else:
                        data["execution"]["scenarioFile"] = f"browser04-r8-{suffix}.json"
                    result_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
                    manifest = evidence / "SHA256SUMS"
                    key = f"browser04-r9/{name}"
                    digest = hashlib.sha256(result_path.read_bytes()).hexdigest()
                    lines = [f"{digest}  {key}" if line.endswith("  " + key) else line
                             for line in manifest.read_text(encoding="utf-8").splitlines()]
                    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                    with self.assertRaisesRegex(AssertionError, "принадлежит профилю r9"):
                        browser04_evidence.verify(evidence, evidence / "browser04-r9-delivery.trx", "r9")

    def prepare_r10(self):
        self.use_profile("r10")
        before = {"frameConnected": True, "sourceRootPresent": True, "listenerCount": 1,
                  "frameWindowId": 2, "afterprintEventCount": 0}
        completed = {"frameConnected": False, "sourceRootPresent": False, "listenerCount": 0,
                     "frameWindowId": None, "afterprintEventCount": 1, "afterprintObserved": True,
                     "afterprintWindowIds": [2], "cleanupObserved": True, "completed": True,
                     "completionStatus": "completed", "parentClassRestored": True}
        scenario_path = self.root / "browser04-r10-print.json"
        scenario_path.write_text(
            json.dumps([{"pdf": "synthetic", "holdAfterprintCleanup": True}, {"afterprint": True}]), encoding="utf-8")
        scenario_digest = hashlib.sha256(scenario_path.read_bytes()).hexdigest()
        result_path = self.evidence / "b0401-print.json"
        result_data = json.loads(result_path.read_text(encoding="utf-8"))
        run_id = result_data["execution"]["runId"]
        result_data["execution"]["scenarioSha256"] = scenario_digest
        result_path.write_text(json.dumps(result_data), encoding="utf-8")
        trx_root = ET.parse(self.trx).getroot()
        for result in trx_root.findall(".//{*}UnitTestResult"):
            if result.get("testName") == "B0401DossierPrintContainsSectionsAndAllRows":
                stdout = result.find("{*}Output/{*}StdOut")
                lines = stdout.text.splitlines()
                stdout.text = "\n".join(
                    f"Browser04-ScenarioSha256: {run_id} {scenario_digest}"
                    if line.startswith("Browser04-ScenarioSha256:") else line for line in lines)
        ET.ElementTree(trx_root).write(self.trx, encoding="utf-8", xml_declaration=True)
        (self.evidence / "b0401-print-1-synthetic.pdf").write_bytes(b"synthetic PDF")
        def add_pdf(data):
            data["steps"] = [
                {"pdfStyle": {"rowHeight": 21, "viewportHeight": 1080},
                 "pdfEvidence": {"source": "CDP Page.printToPDF", "before": before, "after": completed}},
                {"step": 1, "pdf": "b0401-print-1-synthetic.pdf", "pdfName": "synthetic",
                 "printStyle": {"rowHeight": 21, "viewportHeight": 1080},
                 "printEvidence": {"source": "CDP Page.printToPDF", "before": before, "after": completed}},
                {"step": 1, "action": "pdf", "result": "PASS"},
                {"step": 2, "action": "afterprint", "result": "PASS"},
            ]
        self.update_json("b0401-print.json", add_pdf)
        probes = [{"direction": direction, "accepted": False, "noOtherIndicator": True,
                   "surroundingBackgroundColor": "rgb(12, 34, 56)", "panelColor": "rgb(12, 34, 56)"}
                  for direction in ("forced Tab", "forced Shift+Tab", "normal Tab", "normal Shift+Tab")]
        def add_probes(data):
            for probe in probes:
                data["steps"].append({
                    "eval": "(window.__focusBackgroundProbeResults.push(probe),window.__focusBackgroundProbeResults.at(-1))",
                    "value": probe})
        self.update_json("b0404-search-mobile.json", add_probes)

    def activate_r10_pdf(self, data):
        detail = next(step for step in data["steps"] if "pdf" in step)
        before = detail["printEvidence"]["before"]
        after = detail["printEvidence"]["after"]
        after.update(frameConnected=True, sourceRootPresent=True, listenerCount=1,
                     frameWindowId=before["frameWindowId"], afterprintObserved=False,
                     afterprintEventCount=before["afterprintEventCount"], afterprintWindowIds=[],
                     cleanupObserved=False, completed=False, completionStatus="active")
        auxiliary = next(step for step in data["steps"] if "pdfEvidence" in step)
        auxiliary["pdfEvidence"]["after"] = copy.deepcopy(after)
        if not any("printCompletion" in step for step in data["steps"]):
            completed = dict(after, frameConnected=False, sourceRootPresent=False,
                             listenerCount=0, frameWindowId=None, afterprintObserved=True,
                             afterprintEventCount=before["afterprintEventCount"] + 1,
                             afterprintWindowIds=[before["frameWindowId"]], cleanupObserved=True,
                             completed=True, completionStatus="completed")
            afterprint = next(step for step in data["steps"] if step.get("action") == "afterprint")
            data["steps"].insert(data["steps"].index(afterprint), {
                "step": afterprint["step"], "printCompletion": {"before": dict(before), "after": completed}})

    def test_r10_verifier_requires_positive_afterprint_b(self):
        self.prepare_r10()
        self.assertEqual((10, 11), browser04_evidence.verify(self.evidence, self.trx, "r10"))
        def remove_event(data):
            detail = next(step for step in data["steps"] if "pdf" in step)
            detail["printEvidence"]["after"].update(afterprintObserved=False)
            auxiliary = next(step for step in data["steps"] if "pdfEvidence" in step)
            auxiliary["pdfEvidence"]["after"].update(afterprintObserved=False)
        self.update_json("b0401-print.json", remove_event)
        with self.assertRaisesRegex(AssertionError, "afterprint B"):
            browser04_evidence.verify(self.evidence, self.trx, "r10")

    def test_r10_verifier_rejects_late_a_and_background_matching_outline(self):
        self.prepare_r10()
        def late_a(data):
            detail = next(step for step in data["steps"] if "pdf" in step)
            detail["printEvidence"]["after"].update(afterprintWindowIds=[1])
            auxiliary = next(step for step in data["steps"] if "pdfEvidence" in step)
            auxiliary["pdfEvidence"]["after"].update(afterprintWindowIds=[1])
        self.update_json("b0401-print.json", late_a)
        with self.assertRaisesRegex(AssertionError, "другому окну"):
            browser04_evidence.verify(self.evidence, self.trx, "r10")
        self.write_fixture()
        self.prepare_r10()
        def accept_background(data):
            probe = next(step for step in data["steps"] if "window.__focusBackgroundProbeResults.push" in step.get("eval", ""))
            probe["value"]["accepted"] = True
        self.update_json("b0404-search-mobile.json", accept_background)
        with self.assertRaisesRegex(AssertionError, "Рамка фона"):
            browser04_evidence.verify(self.evidence, self.trx, "r10")

    def test_r10_active_b_passes_with_later_completion(self):
        self.prepare_r10()
        self.update_json("b0401-print.json", self.activate_r10_pdf)
        self.assertEqual((10, 11), browser04_evidence.verify(self.evidence, self.trx, "r10"))

    def test_r10_print_completion_requires_later_same_baseline_and_cleanup(self):
        mutations = ["reorder", "rawDom", "baseline"]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.write_fixture()
                self.prepare_r10()
                def mutate(data):
                    self.activate_r10_pdf(data)
                    detail = next(step for step in data["steps"] if "pdf" in step)
                    if mutation == "reorder":
                        completion = next(step for step in data["steps"] if "printCompletion" in step)
                        data["steps"].remove(completion)
                        data["steps"].insert(0, completion)
                    elif mutation == "rawDom":
                        completion = next(step for step in data["steps"] if "printCompletion" in step)
                        completion["printCompletion"]["after"].update(
                            frameConnected=True, sourceRootPresent=True, listenerCount=1)
                    else:
                        completion = next(step for step in data["steps"] if "printCompletion" in step)
                        completion["printCompletion"]["before"]["afterprintEventCount"] = 99
                self.update_json("b0401-print.json", mutate)
                message = {"reorder": "printCompletion не предшествует afterprint",
                           "rawDom": "printCompletion DOM не очищен",
                           "baseline": "printCompletion baseline"}[mutation]
                with self.assertRaisesRegex(AssertionError, message):
                    browser04_evidence.verify(self.evidence, self.trx, "r10")

    def test_r10_verifier_preserves_r9_print_dom_guards(self):
        mutations = [
            ("parentClassRestored", "PDF iframe после"),
            ("beforeFrame", "PDF iframe до"),
            ("completedDom", "Завершённый PDF сохранил DOM"),
        ]
        for mutation, message in mutations:
            with self.subTest(mutation=mutation):
                self.write_fixture()
                self.prepare_r10()
                def mutate(data):
                    proof = next(step for step in data["steps"] if "pdf" in step)["printEvidence"]
                    auxiliary = next(step for step in data["steps"] if "pdfEvidence" in step)["pdfEvidence"]
                    if mutation == "parentClassRestored":
                        proof["after"]["parentClassRestored"] = False
                        auxiliary["after"]["parentClassRestored"] = False
                    elif mutation == "beforeFrame":
                        proof["before"]["frameConnected"] = False
                        auxiliary["before"]["frameConnected"] = False
                    else:
                        proof["after"].update(frameConnected=True, sourceRootPresent=True, listenerCount=1)
                        auxiliary["after"].update(frameConnected=True, sourceRootPresent=True, listenerCount=1)
                self.update_json("b0401-print.json", mutate)
                with self.assertRaisesRegex(AssertionError, message):
                    browser04_evidence.verify(self.evidence, self.trx, "r10")

    def copy_r10_package(self, label):
        source = Path(__file__).parent / "evidence"
        work = Path(self.temp.name) / label
        pack = work / "browser04-r10"
        shutil.copytree(source / "browser04-r10", pack)
        for scenario in source.glob("browser04-r10-*.json"):
            shutil.copy2(scenario, work / scenario.name)
        return pack

    def update_r10(self, pack, name, update):
        path = pack / name
        old = path.read_bytes()
        data = json.loads(old)
        update(data)
        new = json.dumps(data, ensure_ascii=False, indent=2).encode()
        path.write_bytes(new)
        manifest = pack / "SHA256SUMS"
        old_digest = hashlib.sha256(old).hexdigest().encode()
        new_digest = hashlib.sha256(new).hexdigest().encode()
        content = manifest.read_bytes()
        self.assertEqual(1, content.count(old_digest))
        manifest.write_bytes(content.replace(old_digest, new_digest))

    @staticmethod
    def activate_r10_detail(data, detail):
        after = detail["printEvidence"]["after"]
        before = detail["printEvidence"]["before"]
        after.update(frameConnected=True, sourceRootPresent=True, listenerCount=1,
                     frameWindowId=before["frameWindowId"], afterprintObserved=False,
                     afterprintEventCount=before["afterprintEventCount"], afterprintWindowIds=[],
                     cleanupObserved=False, completed=False, completionStatus="active")
        auxiliary = next(step for step in data["steps"] if "pdfEvidence" in step)
        auxiliary["pdfEvidence"]["after"] = copy.deepcopy(after)

    @staticmethod
    def sync_r10_evidence(data, detail):
        auxiliary = next(step for step in data["steps"] if "pdfEvidence" in step)
        auxiliary["pdfEvidence"] = copy.deepcopy(detail["printEvidence"])

    @staticmethod
    def completion_r10_detail(data, detail):
        completion_step = next(step["step"] for step in data["steps"]
                               if step.get("action") == "afterprint" and step["step"] > detail["step"])
        before = copy.deepcopy(detail["printEvidence"]["before"])
        after = copy.deepcopy(detail["printEvidence"]["after"])
        after.update(frameConnected=False, sourceRootPresent=False, listenerCount=0,
                     frameWindowId=None, afterprintObserved=True,
                     afterprintEventCount=before["afterprintEventCount"] + 1,
                     afterprintWindowIds=[before["frameWindowId"]], cleanupObserved=True, completed=True,
                     completionStatus="completed", parentClassRestored=True)
        return {"step": completion_step, "printCompletion": {"before": before, "after": after}}

    def test_r11_real_r10_positive_and_negative_controls(self):
        pack = self.copy_r10_package("r11-controls")
        self.assertEqual((10, 30), browser04_evidence.verify(
            pack, pack / "browser04-r10-delivery.trx", "r10"))
        messages = {
            "remove-evidence": "Число printEvidence не совпадает",
            "wrong-window": "afterprint принадлежит другому окну",
            "zero-count": "afterprint B не зафиксирован",
            "active-missing": "Нужен один printCompletion",
            "cancelled-step": "Шаг отмены PDF не совпадает",
            "completed-uncertain": "PDF completionStatus не совпадает",
        }
        for case, message in messages.items():
            with self.subTest(case=case):
                pack = self.copy_r10_package("r11-" + case)
                def mutate(data):
                    if case == "cancelled-step":
                        detail = next(step for step in data["steps"] if "cancelledPdf" in step)
                        detail["step"] = 999
                        return
                    detail = next(step for step in data["steps"] if "pdf" in step)
                    if case == "remove-evidence":
                        detail.pop("printEvidence")
                    elif case == "wrong-window":
                        detail["printEvidence"]["after"]["afterprintWindowIds"] = [999]
                        self.sync_r10_evidence(data, detail)
                    elif case == "zero-count":
                        detail["printEvidence"]["after"]["afterprintEventCount"] = 0
                        self.sync_r10_evidence(data, detail)
                    elif case == "active-missing":
                        self.activate_r10_detail(data, detail)
                        data["steps"] = [step for step in data["steps"] if "printCompletion" not in step]
                    elif case == "completed-uncertain":
                        detail["printEvidence"]["after"]["completionStatus"] = "uncertain"
                        self.sync_r10_evidence(data, detail)
                self.update_r10(pack, "b0401-print-lifecycle.json", mutate)
                with self.assertRaisesRegex(AssertionError, message):
                    browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")
        messages = {
            "wrong-window": "printCompletion afterprint принадлежит другому окну",
            "reorder": "printCompletion не предшествует afterprint",
            "no-event": "printCompletion afterprint не подтверждён",
            "bad-cleanup": "printCompletion DOM не очищен",
        }
        for case, message in messages.items():
            with self.subTest(case=case):
                pack = self.copy_r10_package("r11-completion-" + case)
                def mutate(data):
                    detail = next(step for step in data["steps"] if "pdf" in step)
                    self.activate_r10_detail(data, detail)
                    data["steps"] = [step for step in data["steps"] if "printCompletion" not in step]
                    completion = self.completion_r10_detail(data, detail)
                    afterprint = next(step for step in data["steps"]
                                      if step.get("action") == "afterprint" and step["step"] > detail["step"])
                    data["steps"].insert(data["steps"].index(afterprint), completion)
                    if case == "wrong-window":
                        completion["printCompletion"]["after"]["afterprintWindowIds"] = [999]
                    elif case == "reorder":
                        data["steps"].remove(completion)
                        data["steps"].insert(0, completion)
                    elif case == "no-event":
                        completion["printCompletion"]["after"]["afterprintObserved"] = False
                    else:
                        completion["printCompletion"]["after"].update(
                            frameConnected=True, sourceRootPresent=True, listenerCount=1)
                self.update_r10(pack, "b0401-print-lifecycle.json", mutate)
                with self.assertRaisesRegex(AssertionError, message):
                    browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")

    def test_r11_real_r10_requires_every_pdf_detail_and_consistent_duplicate(self):
        messages = {
            "remove-positive": "Число PDF-деталей не совпадает",
            "duplicate-pdf-detail": "Число PDF-деталей не совпадает",
            "substitute-duplicated-facts": "Факты pdfEvidence расходятся",
            "remove-pdf-key": "Число PDF-деталей не совпадает",
            "remove-pdf-name": "Нет PDF",
            "remove-step": "Нет PDF",
        }
        for name in ("b0401-print.json", "b0401-print-short.json",
                     "b0401-print-collapsed.json", "b0401-print-lifecycle.json"):
            for case, message in messages.items():
                with self.subTest(name=name, case=case):
                    pack = self.copy_r10_package(f"r11-{case}-{name}")
                    def mutate(data):
                        detail = next(step for step in data["steps"] if "pdf" in step)
                        if case == "remove-positive":
                            data["steps"] = [step for step in data["steps"]
                                             if "pdf" not in step and "pdfEvidence" not in step]
                        elif case == "duplicate-pdf-detail":
                            data["steps"].insert(data["steps"].index(detail) + 1, copy.deepcopy(detail))
                        elif case == "substitute-duplicated-facts":
                            auxiliary = next(step for step in data["steps"] if "pdfEvidence" in step)
                            auxiliary["pdfEvidence"]["before"]["frameWindowId"] += 100
                        elif case == "remove-pdf-name":
                            detail.pop("pdfName")
                        elif case == "remove-step":
                            detail.pop("step")
                        else:
                            detail.pop("pdf")
                    self.update_r10(pack, name, mutate)
                    with self.assertRaisesRegex(AssertionError, message):
                        browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")

    def test_r11_real_r10_active_b_rejects_cancelled_name_and_bad_completions(self):
        messages = {
            "active-cancelled-name": "Нет PDF lifecycle-a4",
            "remove-pdf-name-active": "Нет PDF lifecycle-a4",
            "remove-step-active": "Нет PDF lifecycle-a4",
            "completion-status-uncertain": "printCompletion completionStatus не совпадает",
            "completion-missing-status": "printCompletion completionStatus не совпадает",
            "completion-wrong-step": "Нужен один printCompletion",
            "completion-duplicate": "Нужен один printCompletion",
        }
        for case, message in messages.items():
            with self.subTest(case=case):
                pack = self.copy_r10_package("r11-" + case)
                def mutate(data):
                    detail = next(step for step in data["steps"] if "pdf" in step)
                    self.activate_r10_detail(data, detail)
                    data["steps"] = [step for step in data["steps"] if "printCompletion" not in step]
                    if case == "active-cancelled-name":
                        detail["pdfName"] = "cancelled-b"
                        return
                    completion = self.completion_r10_detail(data, detail)
                    afterprint = next(step for step in data["steps"]
                                      if step.get("action") == "afterprint" and step["step"] > detail["step"])
                    data["steps"].insert(data["steps"].index(afterprint), completion)
                    if case == "remove-pdf-name-active":
                        detail.pop("pdfName")
                    elif case == "remove-step-active":
                        detail.pop("step")
                    elif case == "completion-status-uncertain":
                        completion["printCompletion"]["after"]["completionStatus"] = "uncertain"
                    elif case == "completion-missing-status":
                        completion["printCompletion"]["after"].pop("completionStatus")
                    elif case == "completion-wrong-step":
                        completion["step"] = 19
                    else:
                        data["steps"].insert(data["steps"].index(completion) + 1, copy.deepcopy(completion))
                self.update_r10(pack, "b0401-print-lifecycle.json", mutate)
                with self.assertRaisesRegex(AssertionError, message):
                    browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")

    def test_r11_real_r10_pdf_files_and_manifest_entries_are_required(self):
        for name in ("b0401-print.json", "b0401-print-short.json",
                     "b0401-print-collapsed.json", "b0401-print-lifecycle.json"):
            with self.subTest(name=name):
                pack = self.copy_r10_package("r11-delete-" + name)
                detail = next(step for step in json.loads((pack / name).read_text(encoding="utf-8"))["steps"]
                              if "pdf" in step)
                pdf = pack / PureWindowsPath(detail["pdf"]).name
                pdf.unlink()
                manifest = pack / "SHA256SUMS"
                lines = [line for line in manifest.read_text(encoding="utf-8").splitlines()
                         if not line.endswith("  browser04-r10/" + pdf.name)]
                manifest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                with self.assertRaisesRegex(AssertionError, "PDF отсутствует:"):
                    browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")

    def test_r12_real_r10_layout_and_specific_rejections(self):
        for case, message in (
            ("swap", "Результат PDF не принадлежит действию"),
            ("style", "Измерения pdfStyle расходятся"),
            ("extra-proof", "Число printEvidence не совпадает"),
            ("before-action", "printCompletion не предшествует afterprint"),
            ("after-final", "printCompletion не предшествует afterprint"),
        ):
            with self.subTest(case=case):
                pack = self.copy_r10_package("r12-" + case)
                data = json.loads((pack / "b0401-print-lifecycle.json").read_text(encoding="utf-8"))
                steps = data["steps"]
                cancel_action = next(index for index, step in enumerate(steps)
                                     if step.get("action") == "pdf" and step.get("step") == 19)
                positive_action = next(index for index, step in enumerate(steps)
                                       if step.get("action") == "pdf" and step.get("step") == 28)
                if case == "swap":
                    steps[cancel_action - 1:positive_action] = (
                        steps[positive_action - 2:positive_action] +
                        steps[cancel_action:positive_action - 2] + steps[cancel_action - 1:cancel_action])
                elif case == "style":
                    steps[positive_action - 2]["pdfStyle"]["rowHeight"] = 9999
                elif case == "extra-proof":
                    steps.insert(positive_action, {"step": 28, "printEvidence": copy.deepcopy(
                        steps[cancel_action - 1]["printEvidence"])})
                elif case == "before-action":
                    detail = steps[positive_action - 1]
                    self.activate_r10_detail(data, detail)
                    completion = self.completion_r10_detail(data, detail)
                    steps.insert(positive_action - 2, completion)
                else:
                    detail = steps[positive_action - 1]
                    self.activate_r10_detail(data, detail)
                    completion = self.completion_r10_detail(data, detail)
                    steps.append(completion)
                self.update_r10(pack, "b0401-print-lifecycle.json", lambda data: data.update(steps=steps))
                with self.assertRaisesRegex(AssertionError, message):
                    browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")

    def test_r12_active_b_rejects_observed_afterprint_and_cleanup(self):
        messages = {
            "observed": "Активный B уже наблюдал afterprint",
            "cleanup": "Активный B уже очищен",
            "count": "Активный B увеличил счётчик afterprint",
            "window": "Активный B содержит afterprintWindowIds",
            "completed-missing": "Активный B не имеет completed=False",
            "completed-null": "Активный B не имеет completed=False",
        }
        for case, message in messages.items():
            with self.subTest(case=case):
                pack = self.copy_r10_package("r12-active-" + case)
                def mutate(data):
                    detail = next(step for step in data["steps"] if "pdf" in step)
                    self.activate_r10_detail(data, detail)
                    after = detail["printEvidence"]["after"]
                    if case == "observed":
                        after["afterprintObserved"] = True
                    elif case == "cleanup":
                        after["cleanupObserved"] = True
                    elif case == "count":
                        after["afterprintEventCount"] += 1
                    elif case == "window":
                        after["afterprintWindowIds"] = [after["frameWindowId"]]
                    elif case == "completed-missing":
                        after.pop("completed")
                    else:
                        after["completed"] = None
                    self.sync_r10_evidence(data, detail)
                self.update_r10(pack, "b0401-print-lifecycle.json", mutate)
                with self.assertRaisesRegex(AssertionError, message):
                    browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")

    def test_r12_active_b_outside_hold_requires_completion(self):
        self.prepare_r10()
        scenario_path = self.root / "browser04-r10-print.json"
        scenario = json.loads(scenario_path.read_text(encoding="utf-8"))
        scenario[0].pop("holdAfterprintCleanup")
        scenario_path.write_text(json.dumps(scenario), encoding="utf-8")
        digest = hashlib.sha256(scenario_path.read_bytes()).hexdigest()
        run_id = self.run_ids[0]
        trx_root = ET.parse(self.trx).getroot()
        for result in trx_root.findall(".//{*}UnitTestResult"):
            if result.get("testName") == "B0401DossierPrintContainsSectionsAndAllRows":
                stdout = result.find("{*}Output/{*}StdOut")
                stdout.text = "\n".join(
                    f"Browser04-ScenarioSha256: {run_id} {digest}"
                    if line.startswith("Browser04-ScenarioSha256:") else line
                    for line in stdout.text.splitlines())
        ET.ElementTree(trx_root).write(self.trx, encoding="utf-8", xml_declaration=True)
        def active_without_completion(data):
            data["execution"]["scenarioSha256"] = digest
            self.activate_r10_pdf(data)
            data["steps"] = [step for step in data["steps"] if "printCompletion" not in step]
        self.update_json("b0401-print.json", active_without_completion)
        with self.assertRaisesRegex(AssertionError, "Нужен один printCompletion"):
            browser04_evidence.verify(self.evidence, self.trx, "r10")

    def test_r12_pdf_manifest_entry_is_required_separately_from_file(self):
        for name in ("b0401-print.json", "b0401-print-short.json",
                     "b0401-print-collapsed.json", "b0401-print-lifecycle.json"):
            with self.subTest(name=name):
                pack = self.copy_r10_package("r12-manifest-" + name)
                detail = next(step for step in json.loads((pack / name).read_text(encoding="utf-8"))["steps"]
                              if "pdf" in step)
                pdf = pack / PureWindowsPath(detail["pdf"]).name
                self.assertTrue(pdf.is_file())
                manifest = pack / "SHA256SUMS"
                lines = [line for line in manifest.read_text(encoding="utf-8").splitlines()
                         if not line.endswith("  browser04-r10/" + pdf.name)]
                manifest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                with self.assertRaisesRegex(AssertionError, "PDF отсутствует в SHA256SUMS"):
                    browser04_evidence.verify(pack, pack / "browser04-r10-delivery.trx", "r10")

    def test_r12_r9_accepts_legacy_pdf_detail_fallback(self):
        source = Path(__file__).parent / "evidence"
        for field in ("pdfName", "step"):
            with self.subTest(field=field):
                work = Path(self.temp.name) / ("r12-r9-fallback-" + field)
                pack = work / "browser04-r9"
                shutil.copytree(source / "browser04-r9", pack)
                for scenario in source.glob("browser04-r9-*.json"):
                    shutil.copy2(scenario, work / scenario.name)
                data = json.loads((pack / "b0401-print-lifecycle.json").read_text(encoding="utf-8"))
                detail = next(step for step in data["steps"] if "pdf" in step)
                self.assertNotIn(field, detail)
                self.assertEqual((10, 28), browser04_evidence.verify(
                    pack, pack / "browser04-r9-delivery.trx", "r9"))

    def test_r12_valid_deferred_and_windows_path_separators(self):
        pack = self.copy_r10_package("r12-valid-deferred")
        data = json.loads((pack / "b0401-print-lifecycle.json").read_text(encoding="utf-8"))
        detail = next(step for step in data["steps"] if "pdf" in step)
        self.activate_r10_detail(data, detail)
        completion = self.completion_r10_detail(data, detail)
        afterprint = next(step for step in data["steps"]
                          if step.get("action") == "afterprint" and step["step"] > detail["step"])
        data["steps"].insert(data["steps"].index(afterprint), completion)
        self.update_r10(pack, "b0401-print-lifecycle.json", lambda data: data.update(steps=data["steps"]))
        self.assertEqual((10, 30), browser04_evidence.verify(
            pack, pack / "browser04-r10-delivery.trx", "r10"))
        for name in ("b0401-print.json", "b0401-print-short.json",
                     "b0401-print-collapsed.json", "b0401-print-lifecycle.json"):
            with self.subTest(path=name):
                pack = self.copy_r10_package("r12-posix-" + name)
                def posix(data):
                    detail = next(step for step in data["steps"] if "pdf" in step)
                    detail["pdf"] = PureWindowsPath(detail["pdf"]).as_posix()
                self.update_r10(pack, name, posix)
                self.assertEqual((10, 30), browser04_evidence.verify(
                    pack, pack / "browser04-r10-delivery.trx", "r10"))

    def test_r11_r8_git_bytes_and_crlf_diagnostic_are_distinct(self):
        source = Path(__file__).parent / "evidence"
        work = Path(self.temp.name) / "r11-r8"
        evidence = work / "browser04-r8"
        evidence.mkdir(parents=True)
        repository = Path(__file__).parents[2]
        prefix = "d8887a566fe982b5c8426db1d2eba595f9036a90:promts/Persons_Clayzor_Migration/evidence"
        names = subprocess.run(["git", "ls-tree", "--name-only", prefix + "/browser04-r8"],
                               cwd=repository, text=True, capture_output=True, check=True).stdout.splitlines()
        for name in names:
            blob = subprocess.run(["git", "show", f"{prefix}/browser04-r8/{name}"],
                                  cwd=repository, capture_output=True, check=True).stdout
            (evidence / name).write_bytes(blob)
        for scenario in source.glob("browser04-r8-*.json"):
            blob = subprocess.run(["git", "show", f"{prefix}/{scenario.name}"],
                                  cwd=repository, capture_output=True, check=True).stdout
            (work / scenario.name).write_bytes(blob)
        with self.assertRaisesRegex(AssertionError, "b0402-enter.json|b0403-contact-empty.json"):
            browser04_evidence.verify(evidence, evidence / "browser04-r8-delivery.trx", "r8")
        for name in ("browser04-r8-enter.json", "browser04-r8-contact-empty.json"):
            path = work / name
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual((10, 33), browser04_evidence.verify(
            evidence, evidence / "browser04-r8-delivery.trx", "r8"))

    def test_manifest_cannot_hash_another_directory(self):
        manifest = self.evidence / "SHA256SUMS"
        lines = manifest.read_text(encoding="utf-8").splitlines()
        lines[0] = lines[0].replace(f"{self.evidence.name}/", "other/")
        manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "Посторонний путь SHA256SUMS"):
            browser04_evidence.verify(self.evidence, self.trx, "r8")


if __name__ == "__main__":
    unittest.main()
