"""Clayzor launcher for Windows terminals. Python 3.9+. Run at the superproject root.

python -I scripts/agents/ClayzorStart.py check
python -I scripts/agents/ClayzorStart.py kimi
python -I scripts/agents/ClayzorStart.py codex
Optional profile after client: verify (default), review, audit, fix, goal, migration.
No repository or user configuration writes. Only use in trusted Clayzor worktrees.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ClayzorSession135 as session


ORDER = {
    "verify": "review architecture acceptance",
    "review": "review architecture acceptance",
    "audit": "review architecture legacy-audit acceptance",
    "fix": "architecture acceptance implementation review",
    "goal": "goal architecture acceptance implementation review",
    "migration": "goal architecture legacy-audit acceptance implementation review",
}
READ = {"verify", "review", "audit"}


def run_text(args):
    r = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                       encoding="utf-8", errors="replace", timeout=20)
    if r.returncode:
        raise ValueError(f"{Path(args[0]).name} {args[1]} failed ({r.returncode})")
    return r.stdout.strip()


def check():
    root = Path.cwd().resolve()
    if not (root / "Clayzor.sln").is_file() or not (root / "src").is_dir():
        raise ValueError("Откройте корень Clayzor с Clayzor.sln и src.")
    if not root.samefile(run_text(["git", "rev-parse", "--show-toplevel"])):
        raise ValueError("Текущий каталог не совпадает с корнем Git.")
    head = run_text(["git", "rev-parse", "--short=12", "HEAD"])
    print(f"Clayzor {root}  HEAD {head}", flush=True)
    docs = session.verified(root)
    pins = session.active_pins(root)
    tracked = run_text(["git", "ls-tree", "-r", "--name-only", "HEAD", "--", *pins])
    missing = set(pins) - set(tracked.splitlines())
    if missing:
        raise ValueError("Нет в HEAD: " + ", ".join(sorted(missing)))
    changed_files = run_text(["git", "diff", "--name-only", "HEAD", "--", *pins])
    if changed_files:
        raise ValueError("Отличаются от HEAD: " + changed_files)
    print(f"OK  AGENTS.md live / {len(docs)} SKILL.md / {len(pins)} pinned files verified", flush=True)
    return head, {name: doc[1] for name, doc in docs.items()}


def policy(profile, head):
    readonly = profile in READ
    scope = ("Только проверка подключения. Никаких задач по проекту, правок и возобновления старой цели."
             if profile == "verify" else
             "Только чтение. Не меняй файлы, статусы и данные." if readonly else
             "Дождись отдельного поручения. До него работа по проекту запрещена. "
             "Перед правкой выбери критерии. После правки повтори acceptance и сделай самопроверку review.")
    return (f"Clayzor / {profile} / {head}. {scope} "
            "Источник правил — корневой AGENTS.md и .agents/skills этого суперпроекта. "
            "На старте подтверди режим, HEAD и последний заголовок каждого указанного SKILL.md в заданном порядке. "
            "Назови ограничения на БД, ClayGrid и ClayTree и объясни, достаточно ли зелёной сборки для PASS. "
            "Если недоступен файл, укажи это. После проверки остановись. Не выполняй handoff. "
            "Смена режима требует нового запуска. Никаких разрешений на публикацию этот профиль не даёт.")


def executable(client):
    if os.name == "nt":
        os.environ["NoDefaultCurrentDirectoryInExePath"] = "1"
    path = shutil.which(client)
    if not path or Path(path).resolve().parent == Path.cwd().resolve():
        raise ValueError(f"Не найден установленный {client} в PATH вне текущего каталога.")
    return path


def modern_kimi(help_text):
    return ("--agent-file" in help_text and "--worktree-base" in help_text
            and "--work-dir" not in help_text and "--config-file" not in help_text)


def launch(client, profile, head, docs):
    exe = executable(client)
    names = ["clayzor-" + name for name in ORDER[profile].split()]
    names.append("clayzor-delegation")
    print(run_text([exe, "--version"]))
    print(profile, " -> ".join(names))
    for name in names:
        print(name, " | ", [l for l in docs[name].splitlines() if l.startswith("#")][-1])
    start = policy(profile, head)
    if client == "codex":
        args = [exe]
        if profile in READ:
            args += ["--sandbox", "read-only", "--ask-for-approval", "never"]
        # The startup message is fixed. Never forward user text through npm .cmd shims.
        msg = " ".join("$" + name for name in names) + " " + start
        msg += " Открой для проверки корневой AGENTS.md и файл SKILL.md каждого из этих навыков из .agents/skills в текущей копии."
        print("Проверка подключения отправляется первым сообщением.", flush=True)
        return subprocess.call(args + [msg])
    help_text = run_text([exe, "--help"])
    if "--skills-dir" not in help_text:
        raise ValueError("Эта версия Kimi не поддерживает --skills-dir.")
    args = [exe, "--skills-dir", ".agents/skills"]
    if profile in READ and "--plan" in help_text:
        args.append("--plan")
    body = "Правила только этой сессии. Материалы ниже служат справкой к AGENTS.md.\n" + start + "\n\n" + "\n\n".join(
        "## .agents/skills/" + name + "/SKILL.md\n\n" + docs[name] for name in names)
    body += "\n\n" + start + "\n"
    with tempfile.TemporaryDirectory(prefix="clayzor-") as work:
        if modern_kimi(help_text):
            path = Path(work) / "clayzor-session.md"
            limits = "tools: []\nsubagents: []\n" if profile == "verify" else ""
            path.write_text("---\nname: clayzor-session\ndescription: Clayzor project profile\n" + limits +
                            "---\n\n${base_prompt}\n\n" + body, encoding="utf-8")
            args += ["--agent-file", str(path)]
            print("В Kimi отправьте одно слово: Проверка", flush=True)
        else:
            # Older Kimi reads YAML agent definitions. Use its explicit skill command instead.
            path = Path(work) / "clayzor-start" / "SKILL.md"
            path.parent.mkdir()
            path.write_text("---\nname: clayzor-start\ndescription: Clayzor session check\n"
                            "---\n\n" + body, encoding="utf-8")
            args += ["--skills-dir", work]
            print("В Kimi первой командой введите /skill:clayzor-start", flush=True)
        return subprocess.call(args)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("client", choices=("check", "kimi", "codex"), nargs="?", default="check")
    parser.add_argument("profile", choices=ORDER, nargs="?", default="verify")
    options = parser.parse_args()
    head, docs = check()
    if options.client == "check":
        for cli in ("kimi", "codex"):
            try:
                exe = executable(cli)
                print(cli, run_text([exe, "--version"]), flush=True)
                if cli == "kimi":
                    flags = run_text([exe, "--help"])
                    if "--skills-dir" not in flags:
                        print("Kimi: нет --skills-dir, запуск через этот скрипт недоступен.")
                    elif modern_kimi(flags):
                        print("Kimi: режим --agent-file доступен для ручного запуска.")
                    else:
                        print("Kimi: /skill:clayzor-start применяется только при ручном запуске профиля.")
            except (ValueError, OSError, subprocess.SubprocessError) as err:
                print(cli, err, flush=True)
        return subprocess.call([sys.executable, "-B", ".agents/skills/clayzor-acceptance/scripts/test_check.py"])
    return launch(options.client, options.profile, head, docs)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print("STOP", error, file=sys.stderr)
        sys.exit(2)
