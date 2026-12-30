"""Clayzor UI 1.2 + delegation + editor + documents. Windows, Python 3.9+.

python -I ClayzorUpdateBoth.py           # read-only preflight
python -I ClayzorUpdateBoth.py --apply   # both clients, one Windows user
No checkout, fetch, patch, client launch, model change or new registration.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
CODEX = Path(r"C:\CLAYZOR-CODEX\Clayzor")
KIMI = Path(r"C:\CLAYZOR-KIMI\Clayzor")
AUTO = "scripts/agents/ClayzorAuto.py"
HOOK = "scripts/agents/ClayzorSession135.py"
HASHES = {
    AUTO: "287b3d0feb39c3a5172dfe1ae33f664d35bf4027de619bf28e7092882192a856",
    HOOK: "327e2d59d9e07dc2202575eaafe61131fcdb502406e0898046aea3f81c6c301b",
}
SKILLS = ("clayzor-delegation", "clayzor-editor-conventions", "clayzor-document-forms")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def git(root, *args):
    command = ["git", "--no-optional-locks", "-C", str(root), *args]
    p = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True,
                       timeout=40, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    need(p.returncode == 0, f"{root} / git {args[0]} / exit {p.returncode}")
    return p.stdout


def line(root, *args):
    return git(root, *args).decode("utf-8").strip()


def base_check(root, branch):
    need(root.is_absolute() and root.is_dir(), f"Нет рабочей копии {root}")
    need(root.samefile(line(root, "rev-parse", "--show-toplevel")), f"Корень Git {root}")
    need(line(root, "branch", "--show-current") == branch, f"Ожидалась ветка {branch} в {root}")
    head = line(root, "rev-parse", "HEAD")
    print(branch, head, root, flush=True)
    for rel in HASHES:
        f = root / rel
        need(f.is_file() and f.resolve() == f and digest(f.read_bytes()) == HASHES[rel],
             f"{root} / {rel} не соответствует выпуску. Сверьте обе рабочие копии с выбранной интеграцией.")
    return head


def load_installer(root):
    # Import the two verified scripts from the same trusted checkout.
    spec = importlib.util.spec_from_file_location("ClayzorAuto", root / AUTO)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    need(mod.SOURCE.samefile(root / HOOK), "Неверный источник SessionStart")
    return mod


def verify_tree(root, auto):
    s = auto.session
    need(s.project(root) == root, f"Не найден проект в {root}")
    docs = s.verified(root)
    pins = s.active_pins(root)
    need(s.CURRENT == "1.2" and len(docs) == 12 and len(pins) == 40
         and all(name in docs for name in SKILLS), f"Нужны 12 навыков и 40 файлов в {root}")
    files = [*pins, *HASHES, "AGENTS.md"]
    listed = set(line(root, "ls-tree", "-r", "--name-only", "HEAD", "--", *files).splitlines())
    need(set(files) == listed, f"Неполный комплект в HEAD {root}")
    need(not git(root, "diff", "--no-ext-diff", "--no-textconv", "--name-only",
                 "HEAD", "--", *files), f"Локальные изменения в комплекте {root}")
    rules = (root / "AGENTS.md").read_text(encoding="utf-8-sig")
    need(all(name in rules for name in SKILLS), f"Нет указаний в AGENTS.md в {root}")
    # Recheck committed launch scripts even in sparse or assume-unchanged setups.
    for rel, expected in HASHES.items():
        need(digest(git(root, "show", "HEAD:" + rel)) == expected, f"Версия HEAD {rel}")
    print("OK 12 SKILL.md / 40 pinned / UI 1.2", root)
    return docs


def registrations(auto):
    snapshots = {}
    for client, parse in (("codex", auto.codex_config), ("kimi", auto.kimi_config)):
        path = auto.config_path(client)
        old = auto.read(path)
        need(old is not None, f"Не найден профиль {client}")
        new, present = parse(old, "update")
        need(present and old == new, f"Нет штатной регистрации {client}. Нужна проверка профиля.")
        snapshots[path] = old
    return snapshots


def smoke(auto, script, roots, docs):
    # No real last markers, client activity or working-profile writes.
    with tempfile.TemporaryDirectory(prefix="cz-hook-") as tmp:
        home = str(Path(tmp).resolve())
        env = dict(os.environ, HOME=home, USERPROFILE=home)
        for root, _ in roots:
            for client in ("codex", "kimi"):
                data = {"hook_event_name": "SessionStart", "cwd": str(root), "source": "startup"}
                p = subprocess.run([sys.executable, "-I", "-S", "-B", str(script), "hook", client],
                                   input=json.dumps(data).encode(), cwd=home, env=env,
                                   capture_output=True, timeout=15, check=True)
                payload = json.loads(p.stdout)["hookSpecificOutput"]
                ctx = payload["additionalContext"]
                marker = ctx.split()[-1]
                need(payload["hookEventName"] == "SessionStart" and
                     marker.startswith("CZ135-" + client.upper() + "-") and
                     ctx == auto.session.context(docs[root], marker) and
                     docs[root][SKILLS[0]][1] in ctx and docs[root][SKILLS[1]][0] in ctx and
                     docs[root][SKILLS[1]][1] not in ctx and
                     ctx.count(docs[root][SKILLS[2]][1]) == 1 and len(ctx.encode()) < 24000,
                     f"Ошибка SessionStart {root} / {client}")
                print("OK SessionStart", root, client, len(ctx.encode()), "bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Обновить общий обработчик")
    parser.add_argument("--codex-root", type=Path, default=CODEX)
    parser.add_argument("--kimi-root", type=Path, default=KIMI)
    args = parser.parse_args()
    need(sys.flags.isolated, "Используйте python -I для запуска")
    need(sys.version_info >= (3, 9), "Нужен Python 3.9 или новее")
    need(not any(key in os.environ for key in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE")),
         "Запустите из обычного терминала без перенаправления Git")
    roots = [(args.codex_root, "main"), (args.kimi_root, "kimi")]
    print("APPLY" if args.apply else "CHECK / без изменения профиля", flush=True)
    heads = [base_check(r, b) for r, b in roots]
    source = roots[0][0]
    auto = load_installer(source)
    docs = {r: verify_tree(r, auto) for r, _ in roots}
    need(auto.STATE.resolve() == auto.STATE, "Проверьте путь ~/.clayzor-start")
    configs = registrations(auto)
    old = auto.read(auto.RUNTIME)
    need(old is not None, "Обработчик не установлен. Этот скрипт только для обновления.")
    current = digest(old) == HASHES[HOOK]
    need(current or digest(old) in auto.PREVIOUS, "Неизвестный обработчик. Замена запрещена.")
    prior = auto.read(auto.PRIOR)
    need(current or prior is None or digest(prior) in auto.PREVIOUS, "Проверьте previous.py.bak")
    print("Codex + Kimi registered /", "CURRENT" if current else "UPDATE AVAILABLE")
    if not args.apply:
        for root, _ in roots:
            auto.session.context(docs[root], "CZ135-CODEX-00000000")
        print("CHECK OK / no changes")
        return

    smoke(auto, auto.SOURCE, roots, docs)
    need(heads == [line(r, "rev-parse", "HEAD") for r, _ in roots], "HEAD изменился")
    need(registrations(auto) == configs and auto.read(auto.RUNTIME) == old and
         auto.read(auto.PRIOR) == prior and digest(auto.read(auto.SOURCE)) == HASHES[HOOK],
         "Изменение во время проверки")
    os.chdir(source)
    updated = False
    try:
        # ClayzorAuto handles snapshots, backups and atomic replacement.
        need(auto.configure("update") == 0, "Ошибка update")
        updated = not current
        need(auto.configure("status") == 0, "Ошибка status")
        need(registrations(auto) == configs, "Конфигурация клиента изменилась")
        need(digest(auto.read(auto.RUNTIME)) == HASHES[HOOK], "Не совпала версия обработчика")
        if updated:
            need(auto.read(auto.PRIOR) == old, "Нет подтверждённой резервной копии")
        smoke(auto, auto.RUNTIME, roots, docs)
    except BaseException:
        if updated:
            if (auto.read(auto.RUNTIME) == auto.read(auto.SOURCE)
                    and auto.read(auto.PRIOR) == old):
                auto.configure("rollback")
                need(auto.read(auto.RUNTIME) == old, "Проверьте восстановление обработчика")
                print("ROLLBACK OK / восстановлена предыдущая версия")
            else:
                print("STOP / параллельное изменение, проверьте обработчик и резервную копию")
        raise
    print("PASS 4/4 SessionStart | 12 skills | 40 pins |",
          "UPDATED" if updated else "ALREADY CURRENT")
    print("Откройте новые сессии Codex и Kimi. Доставка контекста в CLI проверяется отдельно.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError,
            RuntimeError, ImportError, subprocess.SubprocessError) as err:
        print("STOP", err, file=sys.stderr)
        sys.exit(2)
