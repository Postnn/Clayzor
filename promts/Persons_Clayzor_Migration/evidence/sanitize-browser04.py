#!/usr/bin/env python3
"""Обезличивает Browser04 JSON/TRX без изменения смысла результатов."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import socket
import tempfile
import xml.etree.ElementTree as ET

TOKEN = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{32}(?![0-9a-fA-F])")
SID = re.compile(r"S-1-5-21(?:-\d+){3}(?!\d)")
CDP = re.compile(r"ws://127\.0\.0\.1:\d+/devtools/page/[0-9A-Fa-f]+")
SUFFIXES = {".json", ".trx", ".log", ".txt"}


def replacements() -> list[tuple[str, str]]:
    root = Path(__file__).resolve().parents[3]
    values = [(str(Path.home()), "[home]"), (tempfile.gettempdir(), "[temp]"),
              (str(root), "[workspace]"), (os.environ.get("USERNAME", ""), "[account]"),
              (socket.gethostname(), "[machine]"), (os.environ.get("COMPUTERNAME", ""), "[machine]")]
    result: list[tuple[str, str]] = []
    for value, replacement in values:
        if not value:
            continue
        variants = {value, value.replace("\\", "/"), value.replace("\\", "\\\\"),
                    value.replace("\\", "/").replace("/", "//")}
        for variant in variants:
            result.append((variant, replacement))
    return sorted(set(result), key=lambda item: len(item[0]), reverse=True)


def sanitize(text: str) -> str:
    for name in ("token", "sid", "cdp", "home", "temp", "workspace", "account", "machine"):
        text = text.replace(f"<{name}>", f"[{name}]")
    text = CDP.sub("[cdp]", text)
    text = SID.sub("[sid]", text)
    for value, replacement in replacements():
        text = re.sub(re.escape(value), replacement, text, flags=re.IGNORECASE)
    return TOKEN.sub("[token]", text)


def process(path: Path, check: bool) -> bool:
    text = path.read_text(encoding="utf-8-sig")
    clean = sanitize(text)
    if path.suffix.lower() == ".json":
        json.loads(clean)
    elif path.suffix.lower() == ".trx":
        ET.fromstring(clean)
    if not check and clean != text:
        path.write_text(clean, encoding="utf-8", newline="\n")
    return clean == text


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = [item for root in args.paths for item in
             (root.rglob("*") if root.is_dir() else [root]) if item.is_file() and item.suffix.lower() in SUFFIXES]
    clean = True
    for path in sorted(set(files)):
        unchanged = process(path, args.check)
        clean &= unchanged
        print(f"{'CLEAN' if unchanged else 'SANITIZED' if not args.check else 'SENSITIVE'} {path.name}")
    return 0 if clean or not args.check else 1


if __name__ == "__main__":
    raise SystemExit(main())
