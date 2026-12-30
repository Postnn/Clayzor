#!/usr/bin/env python3
"""Проверяет полноту и принадлежность Browser04 evidence одному прогону."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import uuid
import xml.etree.ElementTree as ET

METHODS = {
    "B0401DossierPrintContainsSectionsAndAllRows": "b0401-print.json",
    "B0401ShortDossierPrintIsSingleReadablePage": "b0401-print-short.json",
    "B0401CollapsedSectionsPrintOnWhiteBackground": "b0401-print-collapsed.json",
    "B0401RepeatedPrintReplacesOnlyActiveRoot": "b0401-print-repeat.json",
    "B0401PersonChangeCancelsActivePrintBeforeNextPrint": "b0401-print-lifecycle.json",
    "B0401NativePrintFailureCleansAndRetries": "b0401-print-failure.json",
    "B0401EmptyDossierDoesNotPrint": "b0401-print-empty.json",
    "B0402NativeEnterOpensMenuOnce": "b0402-enter.json",
    "B0403EmptyTypesDoNotCreateAddressOrAllowSave": "b0403-contact-empty.json",
    "B0404MobileFiltersDoNotOverlapResults": "b0404-search-mobile.json",
}

PROFILES = {
    "r8": {"legacyScenarioFallback": True, "requireLf": False, "printEvidence": None},
    "r9": {"legacyScenarioFallback": False, "requireLf": True, "printEvidence": "r9"},
    "r10": {"legacyScenarioFallback": False, "requireLf": True, "printEvidence": "r10"},
}


def timestamp(value: str | None, label: str) -> datetime:
    assert value, f"Нет времени: {label}"
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    assert parsed.tzinfo is not None, f"Время без часового пояса: {label}"
    return parsed


STAGES = {
    "preflight": {"completed": False, "allow_open": False, "require_attempt": False},
    "sealed": {"completed": False, "allow_open": True, "require_attempt": False},
    "postflight": {"completed": True, "allow_open": False, "require_attempt": True},
    "completed": {"completed": True, "allow_open": False, "require_attempt": True},
    "final": {"completed": True, "allow_open": False, "require_attempt": True},
}


def is_integer(value) -> bool:
    return type(value) is int or type(value) is float and value.is_integer()


def check_stage(snapshot, stage: str) -> None:
    rule = STAGES[stage]
    assert isinstance(snapshot, dict), f"Нет снимка изоляции: {stage}"
    assert snapshot.get("isolated") is True and snapshot.get("requiredTransports") is True, stage
    assert snapshot.get("transport") == "Browser04GuardedConnection(ScriptedConnection)", stage
    assert snapshot.get("recipientPolicy") == "loopback-only" and snapshot.get("serverSettings") == "in-memory", stage
    assert isinstance(snapshot.get("backgroundOperations"), list) and len(snapshot["backgroundOperations"]) == 11, stage
    assert snapshot.get("transportTypes") == ["Browser04GuardedConnection"], stage
    assert snapshot.get("loggingProviders") == ["ConsoleLoggerProvider"], stage
    assert snapshot.get("unknownCommands") == [] and snapshot.get("blockedTransports") == [], stage
    assert "realSqlConnections" not in snapshot and "realRecipientCalls" not in snapshot, stage
    for field in ["backgroundOperationsPending", "openConnectionsAtSeal", "forcedConnectionCloses",
                  "connectionAttempts", "preferenceLoads", "preferenceSaves", "openConnections"]:
        assert is_integer(snapshot.get(field)) and snapshot[field] >= 0, f"{stage}.{field}"
    assert snapshot.get("postflightCompleted") is rule["completed"], f"{stage}.postflightCompleted"
    assert snapshot["backgroundOperationsPending"] == 0, f"{stage}.backgroundOperationsPending"
    if not rule["allow_open"]:
        assert snapshot["openConnections"] == 0, f"{stage}.openConnections"
    if rule["require_attempt"]:
        assert snapshot["connectionAttempts"] >= 1, f"{stage}.connectionAttempts"


def print_detail_matches(detail, expected, profile: str) -> bool:
    if profile == "r10":
        return (type(detail.get("step")) is int and detail["step"] == expected["step"] and
                detail.get("pdfName") == expected["name"])
    return (detail.get("step", expected["step"]) == expected["step"] and
            detail.get("pdfName", expected["name"]) == expected["name"])


def verify_print_operations(data, scenario, evidence: Path, name: str, sums, profile: str) -> None:
    if profile not in {"r9", "r10"}:
        return
    expected = [{"step": index, "name": step["pdf"],
                 "cancelled": step.get("cancelBeforePdf") is True,
                 "hold": step.get("holdAfterprintCleanup") is True}
                for index, step in enumerate(scenario, 1) if "pdf" in step]
    details = [step for step in data["steps"] if "pdf" in step]
    cancelled_details = [step for step in data["steps"] if "cancelledPdf" in step]
    auxiliaries = [step for step in data["steps"] if "pdfEvidence" in step]
    style_auxiliaries = [step for step in data["steps"] if "pdfStyle" in step]
    proof_details = [step for step in data["steps"] if "printEvidence" in step]
    positive_expected = [item for item in expected if not item["cancelled"]]
    cancelled_expected = [item for item in expected if item["cancelled"]]
    assert len(details) == len(positive_expected), f"Число PDF-деталей не совпадает: {name}"
    assert len(cancelled_details) == len(cancelled_expected), f"Число отмен PDF не совпадает: {name}"
    assert len(auxiliaries) == len(positive_expected), f"Число pdfEvidence не совпадает: {name}"
    assert len(style_auxiliaries) == len(positive_expected), f"Число pdfStyle не совпадает: {name}"
    assert len(proof_details) == len(expected), f"Число printEvidence не совпадает: {name}"
    for expected_step in expected:
        action = next(step for step in data["steps"]
                      if step.get("action") == "pdf" and step.get("step") == expected_step["step"])
        if expected_step["cancelled"]:
            detail = next((step for step in cancelled_details
                           if step.get("cancelledPdf") == expected_step["name"]), None)
            assert detail is not None, f"Нет отмены PDF {expected_step['name']}: {name}"
            assert "pdf" not in detail, f"Отмена PDF сохранена как штатная: {name}"
            assert "step" not in detail or detail["step"] == expected_step["step"], \
                f"Шаг отмены PDF не совпадает: {name}"
        else:
            detail = next((step for step in details if print_detail_matches(step, expected_step, profile)), None)
            assert detail is not None, f"Нет PDF {expected_step['name']} шага {expected_step['step']}: {name}"
            expected_file = f"{Path(name).stem}-{expected_step['step']}-{expected_step['name']}.pdf"
            assert PureWindowsPath(detail["pdf"]).name == expected_file, f"Имя PDF не совпадает: {name}"
            assert (evidence / expected_file).is_file(), f"PDF отсутствует: {expected_file}"
            assert f"{evidence.name}/{expected_file}" in sums, f"PDF отсутствует в SHA256SUMS: {expected_file}"
        assert data["steps"].index(detail) == data["steps"].index(action) - 1, \
            f"Результат PDF не принадлежит действию: {name}/{expected_step['step']}"
        if expected_step["cancelled"]:
            continue
        assert detail.get("printEvidence") is not None, f"Нет printEvidence: {name}"
        style = next((step for step in style_auxiliaries
                      if data["steps"].index(step) == data["steps"].index(detail) - 1), None)
        assert style is not None and style["pdfStyle"] == detail["printStyle"], f"Измерения pdfStyle расходятся: {name}"
        auxiliary = next((step for step in auxiliaries
                          if data["steps"].index(step) == data["steps"].index(detail) - 1), None)
        assert auxiliary is not None, f"Нет связанного pdfEvidence: {name}"
        assert auxiliary["pdfEvidence"] == detail["printEvidence"], f"Факты pdfEvidence расходятся: {name}"
        after = detail["printEvidence"]["after"]
        if after.get("completed") is True:
            continue
        if profile == "r10":
            before = detail["printEvidence"]["before"]
            assert after.get("completed") is False, f"Активный B не имеет completed=False: {name}"
            assert after.get("afterprintObserved") is False, f"Активный B уже наблюдал afterprint: {name}"
            assert after.get("cleanupObserved") is False, f"Активный B уже очищен: {name}"
            assert after["afterprintEventCount"] == before["afterprintEventCount"], \
                f"Активный B увеличил счётчик afterprint: {name}"
            assert after["afterprintWindowIds"] == [], f"Активный B содержит afterprintWindowIds: {name}"
        completion_step = next((index for index, step in enumerate(scenario, 1)
                                if index > expected_step["step"] and "afterprint" in step), None)
        assert completion_step is not None, f"Нет шага afterprint после PDF: {name}"
        completions = [step for step in data["steps"]
                       if step.get("step") == completion_step and "printCompletion" in step]
        assert len(completions) == 1, f"Нужен один printCompletion после PDF: {name}"
        afterprint_action = next(step for step in data["steps"]
                                 if step.get("action") == "afterprint" and step.get("step") == completion_step)
        assert data["steps"].index(completions[0]) == data["steps"].index(afterprint_action) - 1, \
            f"printCompletion не предшествует afterprint: {name}"
        completion = completions[0]["printCompletion"]
        before = detail["printEvidence"]["before"]
        assert completion["before"] == before, f"printCompletion baseline не совпадает: {name}"
        completed = completion["after"]
        assert completed.get("completed") is True, f"printCompletion не завершён: {name}"
        assert completed.get("afterprintObserved") is True, f"printCompletion afterprint не подтверждён: {name}"
        assert completed.get("cleanupObserved") is True, f"printCompletion cleanup не подтверждён: {name}"
        assert completed.get("completionStatus") == "completed", f"printCompletion completionStatus не совпадает: {name}"
        assert not completed["frameConnected"] and not completed["sourceRootPresent"] and \
            completed["listenerCount"] == 0 and completed["parentClassRestored"], \
            f"printCompletion DOM не очищен: {name}"
        assert completed["afterprintEventCount"] > before["afterprintEventCount"], \
            f"printCompletion afterprintEventCount не увеличился: {name}"
        assert completed["afterprintWindowIds"] and all(
            window_id == before["frameWindowId"] for window_id in completed["afterprintWindowIds"]), \
            f"printCompletion afterprint принадлежит другому окну: {name}"
    required_completions = sum(1 for item in positive_expected
                               if next(step for step in details
                                   if print_detail_matches(step, item, profile))
                               ["printEvidence"]["after"].get("completed") is not True)
    all_completions = [step for step in data["steps"] if "printCompletion" in step]
    assert len(all_completions) == required_completions, f"Лишние или пропущенные printCompletion: {name}"


def verify(evidence: Path, trx: Path, profile: str) -> tuple[int, int]:
    if not __debug__:
        raise RuntimeError("Проверки Browser04 отключены оптимизацией Python; запустите без -O.")
    assert profile in PROFILES, f"Неизвестный профиль Browser04: {profile}"
    rules = PROFILES[profile]
    root = ET.parse(trx).getroot()
    times = root.find("{*}Times")
    assert times is not None, "В TRX отсутствует Times"
    run_start = timestamp(times.get("start"), "Times.start")
    run_finish = timestamp(times.get("finish"), "Times.finish")
    definitions = {}
    method_names = set()
    for node in root.findall(".//{*}UnitTest"):
        test_id = node.get("id")
        assert test_id not in definitions, f"Дубль UnitTest: {test_id}"
        method = node.find("{*}TestMethod")
        definitions[test_id] = method
        if method is not None and method.get("name", "") in METHODS:
            name = method.get("name")
            assert name not in method_names, f"Дубль метода TRX: {name}"
            method_names.add(name)
    results = {}
    for test_id, method in definitions.items():
        if method is None or method.get("name", "") not in METHODS:
            continue
        name = method.get("name")
        matches = root.findall(f".//{{*}}UnitTestResult[@testId='{test_id}']")
        assert len(matches) == 1, f"Число результатов TRX не равно 1: {name}"
        result = matches[0]
        assert result.get("outcome") == "Passed", f"Неуспешный сценарий TRX: {name}"
        results[name] = result
    assert set(results) == set(METHODS), f"Несоответствие методов TRX: {sorted(set(METHODS) - set(results))}"

    manifest = evidence / "SHA256SUMS"
    sums = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        relative = Path(name)
        assert (len(relative.parts) == 2 and relative.parts[0] == evidence.name and
                relative.parts[1] == relative.name), f"Посторонний путь SHA256SUMS: {name}"
        assert name not in sums, f"Дубль SHA256SUMS: {name}"
        sums[name] = digest

    run_ids = set()
    for method, name in METHODS.items():
        path = evidence / name
        data = json.loads(path.read_text(encoding="utf-8"))
        execution = data["execution"]
        run_id = execution["runId"]
        assert run_id == str(uuid.UUID(run_id)), f"Недопустимый runId: {name}"
        assert run_id not in run_ids, f"Повторный runId: {run_id}"
        run_ids.add(run_id)
        assert execution["scenario"] == path.stem, f"Другой сценарий execution: {name}"
        result = results[method]
        test_start = timestamp(result.get("startTime"), f"{method}.startTime")
        test_finish = timestamp(result.get("endTime"), f"{method}.endTime")
        started = timestamp(execution.get("startedAt"), f"{name}.startedAt")
        finished = timestamp(execution.get("finishedAt"), f"{name}.finishedAt")
        assert run_start <= test_start <= started <= finished <= test_finish <= run_finish, \
            f"JSON не принадлежит результату TRX: {name}"
        stdout = result.find("{*}Output/{*}StdOut")
        stdout_lines = [] if stdout is None else (stdout.text or "").splitlines()
        assert f"Browser04-RunId: {run_id}" in stdout_lines, f"runId не принадлежит результату TRX: {name}"
        suffix = path.stem.split('-', 1)[1]
        expected_scenario_file = f"browser04-{profile}-{suffix}.json"
        if rules["legacyScenarioFallback"] and "scenarioFile" not in execution:
            scenario_file = expected_scenario_file
        else:
            scenario_file = execution.get("scenarioFile")
        assert scenario_file == expected_scenario_file and Path(scenario_file).name == scenario_file, \
            f"Сценарий не принадлежит профилю {profile} и методу {method}: {name}"
        scenario_path = evidence.parent / scenario_file
        if rules["requireLf"]:
            assert b"\r" not in scenario_path.read_bytes(), f"Сценарий {profile} должен быть LF: {name}"
        scenario_digest = execution.get("scenarioSha256")
        assert isinstance(scenario_digest, str) and re.fullmatch(r"[0-9a-f]{64}", scenario_digest), name
        published_digest = hashlib.sha256(scenario_path.read_bytes()).hexdigest()
        assert scenario_digest == published_digest, f"SHA-256 не совпадает с опубликованным сценарием: {name}"
        assert f"Browser04-ScenarioSha256: {run_id} {scenario_digest}" in stdout_lines, \
            f"SHA-256 сценария не привязан к runId в TRX: {name}"
        scenario = json.loads(scenario_path.read_text(encoding="utf-8"))
        action_steps = [step for step in data["steps"] if "action" in step]
        assert len(action_steps) == len(scenario), f"Число шагов сценария не совпадает: {name}"
        for index, (actual, expected) in enumerate(zip(action_steps, scenario), 1):
            assert actual["step"] == index, f"Порядок шагов сценария: {name}/{index}"
            assert actual["action"] == next(iter(expected)), f"Действие сценария: {name}/{index}"
            assert actual["result"] == "PASS", f"Шаг сценария не PASS: {name}/{index}"
        verify_print_operations(data, scenario, evidence, name, sums, profile)
        if rules["printEvidence"] in {"r9", "r10"}:
            for detail in (step for step in data["steps"] if "pdf" in step):
                style = detail["printStyle"]
                assert 0 < style["rowHeight"] < style["viewportHeight"], f"PDF измерения: {name}"
                proof = detail["printEvidence"]
                assert "CDP Page.printToPDF" in proof["source"], f"PDF источник: {name}"
                before, after = proof["before"], proof["after"]
                assert before["frameConnected"] and before["sourceRootPresent"], f"PDF iframe до: {name}"
                alive = after["frameConnected"] and after["sourceRootPresent"] and \
                    after["listenerCount"] == before["listenerCount"]
                completed = after.get("completed") is True and after["listenerCount"] == 0
                assert (alive or completed) and after["parentClassRestored"], f"PDF iframe после: {name}"
        if rules["printEvidence"] == "r10":
            for detail in (step for step in data["steps"] if "pdf" in step):
                proof = detail["printEvidence"]
                before, after = proof["before"], proof["after"]
                assert type(before.get("frameWindowId")) is int and before["frameWindowId"] > 0, name
                assert type(before.get("afterprintEventCount")) is int, name
                assert type(after.get("afterprintEventCount")) is int, name
                assert type(after.get("afterprintObserved")) is bool, name
                assert type(after.get("cleanupObserved")) is bool, name
                assert isinstance(after.get("afterprintWindowIds"), list), name
                alive = after["frameConnected"] and after["sourceRootPresent"] and \
                    after["listenerCount"] == before["listenerCount"]
                if after.get("completed") is True:
                    assert after["cleanupObserved"] and after["afterprintObserved"], \
                        f"Очистка iframe без afterprint B не завершение: {name}"
                    assert not after["frameConnected"] and not after["sourceRootPresent"] and after["listenerCount"] == 0, \
                        f"Завершённый PDF сохранил DOM: {name}"
                    assert after["afterprintEventCount"] > before["afterprintEventCount"], \
                        f"afterprint B не зафиксирован после начала PDF: {name}"
                    assert after["afterprintWindowIds"] and all(
                        window_id == before["frameWindowId"] for window_id in after["afterprintWindowIds"]), \
                        f"afterprint принадлежит другому окну: {name}"
                    assert after.get("completionStatus") == "completed", f"PDF completionStatus не совпадает: {name}"
                else:
                    assert alive, f"Нет положительного исхода PDF B: {name}"
                    assert after["frameWindowId"] == before["frameWindowId"], f"PDF окно не совпадает: {name}"
                    assert after.get("completionStatus") == "active", name
            cancelled = [step for step in data["steps"] if "cancelledPdf" in step]
            for detail in cancelled:
                proof = detail["printEvidence"]
                before, after = proof["before"], proof["after"]
                assert detail.get("rejected") is True and detail.get("pdfGenerated") is True, name
                assert after["cleanupObserved"] and not after["afterprintObserved"], name
                assert not after["frameConnected"] and not after["sourceRootPresent"] and after["listenerCount"] == 0, name
                assert after["afterprintEventCount"] == before["afterprintEventCount"], name
                assert after["afterprintWindowIds"] == [], name
                assert after["completed"] is False and after["completionStatus"] == "uncertain", name
            if name == "b0404-search-mobile.json":
                probes = [step["value"] for step in data["steps"]
                          if "window.__focusBackgroundProbeResults.push" in step.get("eval", "")]
                assert len(probes) == 4, f"Нет четырёх проб фона: {name}"
                assert {probe["direction"] for probe in probes} == {
                    "forced Tab", "forced Shift+Tab", "normal Tab", "normal Shift+Tab"}, name
                for probe in probes:
                    assert probe["accepted"] is False and probe["noOtherIndicator"], \
                        f"Рамка фона принята как видимый фокус: {name}"
                    assert probe["surroundingBackgroundColor"] == probe["panelColor"], \
                        f"Прозрачная обёртка скрыла фон: {name}"
        assert "error" not in data, f"Ошибка в успешном JSON: {name}"
        assert data["exceptions"] == [], f"Исключения страницы: {name}"
        assert data["networkFailures"] == [], f"Сетевые ошибки: {name}"

        isolation = data["isolation"]
        final = isolation["final"]
        seal = isolation["seal"]
        postflight = isolation["postflight"]
        observations = isolation["observations"]
        stop = isolation["stopEvidence"]
        check_stage(isolation.get("preflight"), "preflight")
        check_stage(seal, "sealed")
        check_stage(postflight, "postflight")
        check_stage(final, "final")
        assert seal["postflightCompleted"] is False and seal["isolated"] is True, name
        assert postflight["postflightCompleted"] is True and postflight["isolated"] is True, name
        assert type(postflight["openConnections"]) is int and postflight["openConnections"] == 0, name
        assert type(postflight["backgroundOperationsPending"]) is int and postflight["backgroundOperationsPending"] == 0, name
        assert len(observations) == 40, name
        for index, observation in enumerate(observations):
            phase = "sealed" if index < 20 else "completed"
            snapshot = observation["snapshot"]
            assert observation["phase"] == phase, f"{name}: фаза наблюдения {index}"
            check_stage(snapshot, phase)
            assert snapshot["postflightCompleted"] is (phase == "completed"), name
            assert snapshot["isolated"] is True, name
            assert type(snapshot["backgroundOperationsPending"]) is int and snapshot["backgroundOperationsPending"] == 0, name
        assert stop["stopFailure"] is False and stop["chromeStopped"] is True and stop["chromeExited"] is True, name
        assert stop["chromeError"] is None, name
        assert type(stop["chromeExitCode"]) is int and stop["chromeExitCode"] == 0, name
        assert "chromeSignal" in stop and stop["chromeSignal"] is None, name
        assert stop["profileQueryError"] is None and stop["ownerValidationErrors"] == [], name
        assert stop["taskkillError"] is None and stop["taskkillExitCode"] is None, name
        assert stop["terminationErrors"] == [], name
        for descendant in stop["descendantStops"]:
            assert type(descendant["exitCode"]) is int and descendant["exitCode"] in (0, 128), name
            assert descendant["error"] is None, name
        assert final["isolated"] is True and final["postflightCompleted"] is True, name
        assert type(final["openConnections"]) is int and final["openConnections"] == 0, name
        assert type(final["backgroundOperationsPending"]) is int and final["backgroundOperationsPending"] == 0, name
        assert stop["gracefulStopAttempted"] is True and stop["gracefulStopSucceeded"] is True, name
        assert stop["gracefulStopError"] is None and stop["profileChromeProcessIds"] == [], name
        assert isolation["cleanupErrors"] == [], name
        assert isolation.get("cleanupSkipped") == [], name
        assert observations[-1]["phase"] == "completed" and observations[-1]["snapshot"] == final, \
            f"Final не совпадает с последним наблюдением: {name}"
        assert isolation["passwordCache"]["blank"] is False, name
        assert isolation["passwordCache"]["timestampType"] == "string", name
        key = f"{evidence.name}/{name}"
        assert key in sums, f"Нет SHA256SUMS: {name}"

    manifest_names = {Path(name).name for name in sums}
    actual_names = {path.name for path in evidence.iterdir() if path.name != "SHA256SUMS"}
    assert actual_names == manifest_names, f"Манифест не совпадает с каталогом: {sorted(actual_names ^ manifest_names)}"
    for name, digest in sums.items():
        path = evidence / Path(name).name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"SHA256: {name}"
    return len(results), len(sums)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("evidence", type=Path)
    parser.add_argument("trx", type=Path)
    parser.add_argument("--profile", required=True, choices=sorted(PROFILES))
    args = parser.parse_args()
    methods, manifest = verify(args.evidence, args.trx, args.profile)
    print(f"EVIDENCE OK profile={args.profile} methods={methods} json={len(METHODS)} manifest={manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
