"""Manage per-user Clayzor hooks. Run from a trusted checkout with python -I."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys

# -I omits the script directory. Import the sibling module from this checkout.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ClayzorSession135 as session

HOME = Path.home()
STATE = session.STATE
require = session.require
atomic = session.atomic
regular = session.regular
SOURCE = Path(session.__file__)
RUNTIME = STATE / "ClayzorSession135.py"
BEGIN = "# >>> Clayzor SessionStart 135 >>>"
END = "# <<< Clayzor SessionStart 135 <<<"

# Previous stand-alone releases, normalized to LF. Never replace a local fork.
PREVIOUS = {
    "f87dae63b99d165082aef836f928a79488f61bcd8d40a18da274c19a7075d016",  # SZ, ninth integration
    "327e2d59d9e07dc2202575eaafe61131fcdb502406e0898046aea3f81c6c301b",  # SZ, archive profile
    "3808bc9a9edb2fb34146bae8743d84a5b78f28105511339f1d94653a1bbc4586",  # SZ, print profile
    "31592e25837cdb76cba12798aea17cb9f64381c9420b525fa04509b5118af0d9",  # SZ, signature profile
    "34c1b5ee5ce1eab00828e137d517f4f5e3c0a60b41c105e6d3ba7541fb5a1e00",  # SZ, family profile
    "e833091163619645c5e30ec8883a483a1c161f1b3bffeff11118e264b83b75c9",  # SZ, editor profile
    "7d0d6a05dac10d28a0eef9f14e72e24ba8277585fe5f445c61a649a7f2c9c364",  # SZ, initial profile
    "e8f9dd8ecc0492b48ba10f4f410f826c9caac334b45c2e833f682afa8e44d825",  # eighth integration
    "50c8757970c453cb0e350bafbc8db4f2809c189c6d29eaa43bc6db6e7447929f",  # seventh integration, first full document profile + Persons
    "dce75fcfc9e9af1f7bccad911565282c205dc2f73289a6c8c2f1eaf559b447ac",  # document forms before Persons UI support
    "6465083e9ea093da45049630cec0c611290342432296be18a9ef0f50a2162a59",  # UI 1.2 before document forms
    "b2b246fd5f05dcd0212e856764e6383bcf3b4cc84d294ccf68b92cd8a64f66aa",  # UI 1.2 before direct table permissions
    "ed37aa89dc08725af988b0da038ecadf269bdc2794b6f851c6511b64b1cb36db",  # UI 1.2 with first dialog conventions
    "032074df3db5fd72fa9a195ffe21c9633e209ab3bb6362b3f7371e5aa6356dac",  # UI 1.2 before dialog conventions
    "4b4d7687c30531e3aa6e55a8b667d2cf8fa1b948a6513f5759f8db77df741d89",  # UI 1.2 with delegation, before editor conventions
    "9bcecc921efc878b46707c64ff2e0bfd4c757d0ed06b7ed1aec2e8fd466c70ce",  # UI 1.2 before delegation
    "3dae5f7ce069f433979bb621d96936d2588687d5f3e4d6b9be14e56fd4a9ca59",  # UI 1.1 at 66d0228
    "3adbbe919ea42fcb5f3456b07be93769c8b14e2d6a14fc8c4c8d930f78c98733",  # PR 142, 946f78c5
    "60c0ccd9e4cf32abc3cccc0781cb421cadd243d6fe5c70e08bef2346dbbe6a48",
    "e2b43ca3bf9eb5c3e17f68cc922706b75bbb630c7e95c7f1f8a28c8a906b1247",
    "26a2a281479f33368b80deaaa82122c279dd6d878ace11e13aa7fbad1890b574",
    "c66f646c14566534d7640a5a9b172cb4de4709e0786538f59e7f8d7eca47a429",
}
PRIOR = STATE / "previous.py.bak"


def config_path(client):
    key, default, name = (("KIMI_CODE_HOME", ".kimi-code", "config.toml") if client == "kimi"
                          else ("CODEX_HOME", ".codex", "hooks.json"))
    base = Path(os.environ.get(key) or HOME/default).expanduser()
    require(base.is_absolute(), key + " должен быть абсолютным путём.")
    return base / name


def command(client):
    exe = str(Path(sys.executable).absolute())
    script = str(RUNTIME)
    require(not any(ch in exe + script for ch in '"\r\n%!`$&|<>^'), "Необычные символы в пути Python или профиля.")
    require(Path(exe).is_absolute() and RUNTIME.is_absolute(), "Нужны абсолютные пути.")
    if os.name == "nt" and client == "codex":
        # A quoted first token is a string in PowerShell. Use a short executable
        # path on Windows when needed. The script argument stays double quoted.
        if any(c in exe for c in " ()'"):
            import ctypes
            from ctypes import wintypes
            short = ctypes.windll.kernel32.GetShortPathNameW
            short.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
            short.restype = wintypes.DWORD
            buf = ctypes.create_unicode_buffer(32768)
            n = short(exe, buf, len(buf))
            require(0 < n < len(buf) and Path(buf.value).samefile(exe),
                    "Не удаётся определить короткий путь Python для Codex.")
            exe = buf.value
        require(not any(c in exe for c in " ()';,{}#"), "Используйте Python по пути без пробелов.")
        return f'{exe} -I -S -B "{script}" hook {client}'
    return f'"{exe}" -I -S -B "{script}" hook {client}'


def toml_data(raw):
    try:
        import tomllib
    except ImportError:
        try:
            import tomli as tomllib
        except ImportError:
            from pip._vendor import tomli as tomllib
    try:
        return tomllib.loads(raw.decode("utf-8-sig"))
    except ValueError:
        raise ValueError("Ошибка разбора TOML. Конфигурация сохранена без изменений.") from None


def owned(command_text, client):
    # Allow removal after Python moves. Keep registrations for other paths intact.
    return command_text.endswith(f' -I -S -B "{RUNTIME}" hook {client}')


def kimi_config(raw, mode):
    parsed = toml_data(raw)
    hooks = parsed.get("hooks", [])
    require(isinstance(hooks, list) and all(isinstance(h, dict) for h in hooks), "Неизвестный формат hooks Kimi.")
    text = raw.decode("utf-8-sig")
    exists = [h for h in hooks if RUNTIME.name in h.get("command", "")]
    require(len(exists) <= 1, "Повторная регистрация в Kimi.")
    nl = "\r\n" if "\r\n" in text else "\n"
    if exists:
        require(exists[0].get("event") == "SessionStart", "Неизвестный обработчик Kimi.")
        require(owned(exists[0]["command"], "kimi"), "Обнаружена чужая регистрация Kimi.")
        if mode != "uninstall":
            require(exists[0]["command"] == command("kimi") and not exists[0].get("matcher"),
                    "Изменились условия запуска или путь Python в Kimi. Проверьте конфигурацию.")
            return raw, True
        require(text.count(BEGIN) == text.count(END) == 1, "Метки в Kimi изменены. Удалите только запись Clayzor вручную.")
        prefix, tail = text.split(BEGIN)
        _, suffix = tail.split(END)
        new = prefix + suffix
        wanted = [h for h in hooks if h not in exists]
    elif mode != "install":
        return raw, False
    else:
        require(BEGIN not in text and END not in text, "В Kimi найдены неполные метки.")
        if "hooks" in parsed and not hooks:
            # Empty inline list cannot coexist with an array of tables.
            text, count = re.subn(r"(?m)^[ \t]*hooks[ \t]*=[ \t]*\[[ \t]*\][ \t]*(?=#|\r?$)", "", text, count=1)
            require(count == 1, "Неизвестный формат пустого массива hooks в Kimi.")
        item = {"event": "SessionStart", "command": command("kimi"), "timeout": 10}
        new = text + nl + nl.join([
            BEGIN, "[[hooks]]", 'event = "SessionStart"',
            "command = " + json.dumps(item["command"], ensure_ascii=False),
            "timeout = 10", END, ""
        ])
        wanted = hooks + [item]
    data = (b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + new.encode("utf-8")
    after = toml_data(data)
    require(after.get("hooks", []) == wanted and
            {k: v for k,v in after.items() if k != "hooks"} ==
            {k: v for k,v in parsed.items() if k != "hooks"}, "Изменение других параметров Kimi запрещено.")
    return data, bool(exists)


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), "Повторяющийся ключ в hooks.json.")
    return obj


def codex_config(raw, mode):
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique) if raw.strip() else {}
    require(isinstance(data, dict), "Неизвестный формат hooks.json.")
    hooks = data.setdefault("hooks", {})
    require(isinstance(hooks, dict), "Неизвестный формат Codex hooks.")
    groups = hooks.setdefault("SessionStart", [])
    require(isinstance(groups, list), "Неизвестный формат Codex SessionStart.")
    found = [(g, h) for g in groups for h in g.get("hooks", []) if RUNTIME.name in h.get("command","")]
    require(len(found) <= 1, "Повторная регистрация в Codex.")
    if found:
        g, h = found[0]
        require(owned(h["command"], "codex") and h.get("type") == "command", "Обнаружена чужая регистрация Codex.")
        if mode != "uninstall":
            require(h["command"] == command("codex") and not g.get("matcher") and not h.get("async")
                    and h.get("additionalContextLimit") == 8192,
                    "Проверьте параметры SessionStart и путь Python в Codex.")
            return raw, True
        g["hooks"].remove(h)
        if not g["hooks"]:
            groups.remove(g)
        if not groups:
            del hooks["SessionStart"]
    elif mode != "install":
        return raw, False
    else:
        groups.append({"hooks": [{
            "type": "command", "command": command("codex"), "timeout": 10,
            "additionalContextLimit": 8192
        }]})
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"), bool(found)


def read(path):
    if not os.path.lexists(path):
        return None
    require(regular(path), "Ожидался обычный файл: "+str(path))
    return path.read_bytes()


def digest(raw):
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def apply_changes(changes):
    """Check all snapshots before replacing files. Keep backups private to the user."""
    completed = []
    try:
        for path, old, new in changes:
            require(read(path) == old, "Файл изменился параллельно: " + str(path))
            if old is not None and path not in (RUNTIME, PRIOR):
                backup = path.with_name(path.name + ".before-clayzor-" + secrets.token_hex(6) + ".bak")
                atomic(backup, old)
                require(read(backup) == old, "Ошибка резервного копирования.")
                print("Backup", backup)
            require(read(path) == old, "Файл изменился во время копирования: " + str(path))
            if new is None:
                path.unlink()
            else:
                atomic(path, new)
            completed.append((path, old, new))
            require(read(path) == new, "Ошибка записи: " + str(path))
    except BaseException:
        for path, old, new in reversed(completed):
            try:
                require(read(path) == new, "Параллельное изменение")
                if old is None:
                    path.unlink()
                else:
                    atomic(path, old)
            except (OSError, ValueError) as error:
                print("Проверьте вручную", path, error, file=sys.stderr)
        raise


def configure(mode):
    source = read(SOURCE)
    require(source is not None, "Нет файла обработчика.")
    require(STATE.resolve() == STATE, "Проверьте путь профиля " + str(STATE))
    installed = read(RUNTIME)
    current = installed is not None and digest(installed) == digest(source)
    known = installed is not None and digest(installed) in PREVIOUS
    if mode in ("install", "update"):
        root = session.project(Path.cwd())
        require(root is not None, "Запустите из рабочей копии Clayzor.")
        docs = session.verified(root)
        print("Skills OK", root, "/ context bytes", len(session.context(docs, "TEST").encode()))
    registrations = []
    changes = []
    for client, build in (("kimi", kimi_config), ("codex", codex_config)):
        path = config_path(client)
        old = read(path)
        if client == "kimi" and mode == "install":
            require(old is not None, f"Нет {path}. Сначала запустите Kimi и проверьте KIMI_CODE_HOME.")
        new, present = build(old or b"", mode)
        registrations.append(present)
        print(client, path, "registered" if present else "absent")
        if mode == "status":
            last = read(STATE / (client + ".last"))
            if last:
                print("Last hook:", last.decode("utf-8")[:180])
        if new != (old or b""):
            changes.append((path, old, new))
    if mode == "status":
        print("Runtime:", "OK" if current else "previous" if known else "missing or different")
        print(f"Source policy: AGENTS.md live / 9 base files including delegation + optional UI v{session.CURRENT} and editor + document profiles (complete v1.1 and v1 supported)")
        return 0 if all(registrations) and current else 1

    require(installed is None or current or known, "Неизвестный обработчик. Сверьте его вручную.")
    if mode == "install":
        require(not known, "Для перехода с прежней версии выполните update.")
        if installed is None:
            changes.insert(0, (RUNTIME, None, source))
    elif mode == "update":
        require(all(registrations) and installed is not None, "Для новой установки выполните install.")
        if not current:
            prior = read(PRIOR)
            require(prior is None or digest(prior) in PREVIOUS, "Проверьте сохранённую версию.")
            changes.extend([(PRIOR, prior, installed), (RUNTIME, installed, source)])
    elif mode == "rollback":
        prior = read(PRIOR)
        require(current and prior is not None and digest(prior) in PREVIOUS,
                "Нет подходящей предыдущей версии для отката.")
        changes.append((RUNTIME, installed, prior))
    elif mode == "uninstall":
        if installed is not None:
            changes.append((RUNTIME, installed, None))
        for client in session.CLIENTS:
            path = STATE / (client + ".last")
            last = read(path)
            if last is not None:
                changes.append((path, last, None))
    apply_changes(changes)
    print("OK", mode, "/ changed files:", len(changes))
    if mode in ("install", "update"):
        print("Codex: /hooks. Проверьте регистрацию", RUNTIME, "и начните новую сессию.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "status", "update", "rollback", "uninstall"))
    try:
        sys.exit(configure(parser.parse_args().action))
    except (ValueError, OSError, ImportError, AttributeError, TypeError, RuntimeError) as exc:
        print("STOP", exc, file=sys.stderr)
        sys.exit(2)
