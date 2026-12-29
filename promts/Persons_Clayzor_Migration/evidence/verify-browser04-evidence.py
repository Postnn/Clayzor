#!/usr/bin/env python3
"""Проверяет полноту и принадлежность Browser04 evidence одному прогону."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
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


def timestamp(value: str | None, label: str) -> datetime:
    assert value, f"Нет времени: {label}"
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    assert parsed.tzinfo is not None, f"Время без часового пояса: {label}"
    return parsed


def verify(evidence: Path, trx: Path) -> tuple[int, int]:
    root = ET.parse(trx).getroot()
    times = root.find("{*}Times")
    assert times is not None, "В TRX отсутствует Times"
    timestamp(times.get("start"), "Times.start")
    timestamp(times.get("finish"), "Times.finish")
    definitions = {node.get("id"): node.find("{*}TestMethod") for node in root.findall(".//{*}UnitTest")}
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
        assert str(uuid.UUID(run_id)) == run_id.lower(), f"Недопустимый runId: {name}"
        assert run_id not in run_ids, f"Повторный runId: {run_id}"
        run_ids.add(run_id)
        assert execution["scenario"] == path.stem, f"Другой сценарий execution: {name}"
        result = results[method]
        test_start = timestamp(result.get("startTime"), f"{method}.startTime")
        test_finish = timestamp(result.get("endTime"), f"{method}.endTime")
        started = timestamp(execution.get("startedAt"), f"{name}.startedAt")
        finished = timestamp(execution.get("finishedAt"), f"{name}.finishedAt")
        assert test_start <= started <= finished <= test_finish, f"JSON не принадлежит результату TRX: {name}"

        isolation = data["isolation"]
        final = isolation["final"]
        assert isolation["seal"]["postflightCompleted"] is False, name
        assert isolation["postflight"]["postflightCompleted"] is True, name
        assert len(isolation["observations"]) == 40, name
        assert isolation["stopEvidence"].get("profileQueryError") is None, name
        assert isolation["stopEvidence"].get("taskkillError") is None, name
        assert isolation["stopEvidence"].get("terminationErrors", []) == [], name
        assert final["postflightCompleted"] is True, name
        assert final["openConnections"] == 0, name
        assert final["backgroundOperationsPending"] == 0, name
        assert isolation["stopEvidence"]["chromeStopped"] is True, name
        assert isolation["stopEvidence"]["gracefulStopAttempted"] is True, name
        assert isolation["stopEvidence"]["gracefulStopSucceeded"] is True, name
        assert isolation["stopEvidence"]["gracefulStopError"] is None, name
        assert isolation["stopEvidence"]["profileChromeProcessIds"] == [], name
        assert isolation["passwordCache"]["blank"] is False, name
        assert isolation["passwordCache"]["timestampType"] == "string", name
        key = f"{evidence.name}/{name}"
        assert key in sums, f"Нет SHA256SUMS: {name}"

    manifest_names = {Path(name).name for name in sums}
    actual_names = {path.name for path in evidence.iterdir()
                    if path.is_file() and path.suffix.lower() in {".json", ".trx", ".png", ".pdf"}}
    assert actual_names == manifest_names, f"Манифест не совпадает с каталогом: {sorted(actual_names ^ manifest_names)}"
    for name, digest in sums.items():
        path = evidence / Path(name).name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"SHA256: {name}"
    return len(results), len(sums)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("evidence", type=Path)
    parser.add_argument("trx", type=Path)
    args = parser.parse_args()
    methods, manifest = verify(args.evidence, args.trx)
    print(f"EVIDENCE OK methods={methods} json={len(METHODS)} manifest={manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
