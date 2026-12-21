"""Local SessionStart handler. No dependency on the installer, Git or network."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import sys
import tempfile
import time

# Only the six skills and two acceptance scripts are pinned. AGENTS.md is live project policy.
PIN = {
    '.agents/skills/clayzor-acceptance/SKILL.md': '203aad571345d4c69277a97c130a76772a35642cf49e8704cd9ea0e278eadd0b',
    '.agents/skills/clayzor-acceptance/scripts/check.py': '9be212e17736566d0e79db98840c4917dace14c498e981bfdf419c3d9f1f6233',
    '.agents/skills/clayzor-acceptance/scripts/test_check.py': '6584095d50f936c062bc5a7d942b036e3debe89e28091ef875f55e841bec5b25',
    '.agents/skills/clayzor-architecture/SKILL.md': '2881f5abed8a532571754ef1a904088b6f55fa88e1a7dcecfec251f99f2dbc04',
    '.agents/skills/clayzor-goal/SKILL.md': '390924117b5712e75f6cf7e9ea513a22553a8d9dc1dfc40f356453aaf767e751',
    '.agents/skills/clayzor-implementation/SKILL.md': '4b7bb4191909571c2660c298d0df3f72ac74bbf7107357cfeeb61c518c9e8ded',
    '.agents/skills/clayzor-legacy-audit/SKILL.md': '765c865065472a40a5885acc06d744b637e2fda341953f343e253d95b1c1d82d',
    '.agents/skills/clayzor-review/SKILL.md': 'd4eb566bcd7aa7a92a19d9bff3e35fb2332bcd5341258f34f29b1d8bc982cc2e',
}
HOME = Path.home()
STATE = HOME / ".clayzor-start"
CORE = ("architecture", "acceptance")
EXTRA = ("goal", "review", "legacy-audit", "implementation")
CLIENTS = ("kimi", "codex")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def regular(path):
    info = path.lstat()
    return (stat.S_ISREG(info.st_mode) and not path.is_symlink()
            and not getattr(info, "st_file_attributes", 0) & 0x400)


def project(cwd):
    if not cwd.is_absolute():
        return None
    if os.name == "nt" and str(cwd).startswith("\\\\") and not str(cwd).startswith("\\\\?\\"):
        return None
    folder = cwd.resolve()
    for root in [folder, *folder.parents]:
        if ((root / "Clayzor.sln").is_file() and (root / "src").is_dir()
                and (root / ".git").exists()):
            return root
    return None


def verified(root):
    require(not os.path.lexists(root / "AGENTS.override.md"), "AGENTS.override.md")
    rules = root / "AGENTS.md"
    require(rules.is_file() and regular(rules) and rules.resolve() == rules, "AGENTS.md")
    docs = {}
    for rel, expected in PIN.items():
        path = root/rel
        require(
            path.is_file() and regular(path) and path.resolve() == path
            and path.stat().st_size <= 256 * 1024, rel
        )
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(raw).hexdigest() == expected, rel)
        if rel.endswith("/SKILL.md"):
            _, header, body = raw.decode("utf-8").split("---", 2)
            descr = next(i.partition(":")[2].strip().strip('"') for i in header.splitlines()
                         if i.startswith("description:"))
            docs[path.parent.name] = (descr, body.strip())
    return docs


def context(docs, code):
    parts = [
        "Clayzor. Шесть навыков и два скрипта приёмки сверены с PR 135. Задачу задаёт пользователь. "
        "Последнее явное поручение определяет режим. Не восстанавливай прежние цели по handoff. "
        "При проверке подключения без инструментов сообщи метку в конце, два встроенных навыка и их последние заголовки. "
        "При обычной работе служебную метку выводить не нужно.",
        "Для задач Clayzor сначала определи корень суперпроекта по Clayzor.sln и .agents/skills, "
        "применяй актуальный корневой AGENTS.md и правила затронутых модулей. Порядок ниже уточняй по действующему AGENTS.md. "
        "При смене задачи и после восстановления контекста снова проверь применимость правил. "
        "Используй только соответствующие режиму инструкции. "
        "Подключай дополнительные навыки автоматически, без команды пользователя. "
        "До действий полностью прочитай нужный файл .agents/skills/<имя>/SKILL.md из этого суперпроекта. "
        "Для явно заданного Goal сначала clayzor-goal, затем правила текущего шага. "
        "Review начинает clayzor-review, далее архитектура, при необходимости legacy, затем приёмка. "
        "При аудите миграции после архитектуры прочитай clayzor-legacy-audit. "
        "При реализации выбери критерии до правок, прочитай clayzor-implementation, после изменений повтори приёмку. "
        "Наличие контекста не разрешает код, запись, публикацию или переход к новой задаче.",
        "Дополнительные навыки. Ниже только описания. Читай полные инструкции по режиму."
    ]
    for key in EXTRA:
        name = "clayzor-" + key
        parts.append(name + " — " + docs[name][0])
    for key in CORE:
        name = "clayzor-" + key
        parts.append("Встроен .agents/skills/" + name + "/SKILL.md\n" + docs[name][1])
    parts.append("Метка запуска Clayzor " + code)
    result = "\n\n".join(parts)
    require(len(result.encode("utf-8")) < 24000, "Размер контекста")
    return result


def hook(client):
    # No shell, Git, network or repository code execution in this path.
    payload = json.loads(sys.stdin.buffer.read(262144).decode("utf-8-sig"))
    if not isinstance(payload, dict) or payload.get("hook_event_name") != "SessionStart":
        return
    cwd = payload.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return
    root = project(Path(cwd))
    if root is None:
        return
    code = "CZ135-" + client.upper() + "-" + secrets.token_hex(4).upper()
    try:
        docs = verified(root)
        message = context(docs, code)
        record = code
    except (OSError, ValueError, RuntimeError) as error:
        # Only disclose known relative paths, never OS messages or file contents.
        reason = str(error)
        allowed = set(PIN) | {"AGENTS.md", "AGENTS.override.md"}
        record = "MISMATCH " + (reason if reason in allowed else "validation")
        message = ("Проверка комплекта Clayzor PR 135 не пройдена. Автозагрузка пропущена. "
                   "Сообщи об этом пользователю, следуй доступным правилам. Не заменяй файлы автоматически.")
    try:
        if STATE.is_dir() and STATE.resolve() == STATE:
            stamp = time.strftime("%Y-%m-%d %H:%M:%S")
            atomic(STATE / (client + ".last"), f"{stamp} {record}".encode())
    except OSError:
        pass
    out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": message}}
    sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False).encode("utf-8"))


def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".cz135-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "hook" or sys.argv[2] not in CLIENTS:
        sys.exit("Expected hook kimi or hook codex")
    try:
        hook(sys.argv[2])
    except (OSError, ValueError, RuntimeError, AttributeError):
        # A profile-level hook must leave unrelated sessions alone.
        sys.exit(0)
