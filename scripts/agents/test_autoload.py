"""Offline regression tests in a disposable profile. No real CLI, user settings or application data."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import ClayzorAuto as setup
import ClayzorSession135 as session
import ClayzorStart as launcher
import ClayzorUpdateBoth as updater
import Clayzor_Skills_Both as sync


class AutoTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "Тест профиля"
        self.root = self.home / "Clayzor"
        self.child = self.root / "src" / "Module"
        self.child.mkdir(parents=True)
        (self.root / ".git").touch()  # Linked worktrees have a file here.
        (self.root / "Clayzor.sln").touch()
        self.rules = self.root / "AGENTS.md"
        self.rules.write_text("Test policy", encoding="utf-8")
        for rel in session.PIN:
            dest = self.root / rel
            dest.parent.mkdir(exist_ok=True, parents=True)
            data = (REPO / rel).read_bytes().replace(b"\r\n", b"\n")
            dest.write_bytes(data.replace(b"\n", b"\r\n"))
        self.k = self.home / "kimi" / "config.toml"
        self.c = self.home / "codex" / "hooks.json"
        self.k.parent.mkdir()
        self.c.parent.mkdir()
        self.before = b'# preserved\r\n[[hooks]]\r\nevent="Stop"\r\ncommand="dummy"\r\n'
        self.k.write_bytes(self.before)
        self.other = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "dummy"}]}]}}
        self.c.write_text(json.dumps(self.other), encoding="utf-8")
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        KIMI_CODE_HOME=str(self.k.parent), CODEX_HOME=str(self.c.parent))
        self.runtime = self.home / ".clayzor-start" / "ClayzorSession135.py"

    def cli(self, mode, rc=0):
        proc = subprocess.run([sys.executable, "-I", str(HERE / "ClayzorAuto.py"), mode],
                              cwd=self.root, env=self.env, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, rc, proc.stderr)
        return proc.stdout

    def fire(self, client, cwd=None, event="SessionStart", source="startup"):
        payload = {"hook_event_name": event, "cwd": str(cwd or self.root), "source": source}
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(self.runtime), "hook", client],
                              input=json.dumps(payload).encode(), cwd=self.home, env=self.env,
                              check=True, capture_output=True, timeout=15)
        if not proc.stdout:
            return ""
        result = json.loads(proc.stdout)["hookSpecificOutput"]
        self.assertEqual(result["hookEventName"], "SessionStart")
        return result["additionalContext"]

    def test_install_status_repeat_remove_preserves_other_hooks(self):
        self.cli("status", 1)
        self.cli("install")
        self.assertIn(b"changed files: 0", self.cli("install"))
        self.assertIn(b"Runtime: OK", self.cli("status"))
        self.assertTrue(self.k.read_bytes().startswith(self.before))
        for path, client, cmd in (
            (self.k, "kimi", setup.toml_data(self.k.read_bytes())["hooks"][-1]),
            (self.c, "codex", json.loads(self.c.read_bytes())["hooks"]["SessionStart"][-1]["hooks"][0]),
        ):
            self.assertIn(str(self.runtime), cmd["command"])
            self.assertTrue(cmd["command"].endswith("hook " + client))
            self.assertEqual(len(list(path.parent.glob("*.bak"))), 1)
        self.k.write_bytes(self.k.read_bytes() + b'\n[added]\nkeep=1\n')
        self.cli("uninstall")
        self.cli("uninstall")
        self.assertEqual(json.loads(self.c.read_bytes()), self.other)
        expected = setup.toml_data(self.before)
        expected["added"] = {"keep": 1}
        self.assertEqual(setup.toml_data(self.k.read_bytes()), expected)
        self.assertFalse(self.runtime.exists())

    def test_editor_installed_payload_and_update(self):
        for rel in {**session.UI_PIN, **session.EDITOR_PIN, **session.DOCUMENT_PIN}:
            path = self.root/rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((REPO/rel).read_bytes())
        self.rules.write_bytes((REPO/"AGENTS.md").read_bytes())
        self.cli("install")
        self.cli("update")
        for client in session.CLIENTS:
            for source in ("startup", "resume"):
                msg = self.fire(client, self.child, source=source)
                self.assertIn("clayzor-editor-conventions", msg)
                self.assertIn("Встроен .agents/skills/clayzor-document-forms/SKILL.md", msg)
                self.assertIn("## Проверка следующего типа", msg)
                self.assertIn("CZ135-" + client.upper(), msg)
                self.assertNotIn("StoreActual", msg)
        self.cli("uninstall")

    def test_secondary_model_preserved(self):
        raw = self.before + b'\n[secondary_model]\ndefault_model = "kimi-code/k3.2-flash"\n'
        self.k.write_bytes(raw)
        self.cli("install")
        self.cli("update")
        self.assertEqual(setup.toml_data(self.k.read_bytes())["secondary_model"],
                         setup.toml_data(raw)["secondary_model"])
        self.cli("uninstall")
        self.assertEqual(setup.toml_data(self.k.read_bytes()), setup.toml_data(raw))

    def test_new_config_and_empty_list(self):
        self.c.unlink()
        self.k.write_bytes(b"hooks = []\n")
        self.cli("install")
        self.assertEqual(len(setup.toml_data(self.k.read_bytes())["hooks"]), 1)
        self.assertEqual(len(json.loads(self.c.read_bytes())["hooks"]["SessionStart"]), 1)

    def test_no_partial_install_on_invalid_configs(self):
        for config, raw in [(self.k, b"hooks = ["), (self.c, b"{"), (self.c, b'{"hooks":{},"hooks":{}}')]:
            original = config.read_bytes()
            config.write_bytes(raw)
            before = self.k.read_bytes(), self.c.read_bytes()
            self.cli("install", 2)
            self.assertEqual((self.k.read_bytes(), self.c.read_bytes()), before)
            self.assertFalse(self.runtime.exists())
            config.write_bytes(original)

    def test_context_two_clients_and_live_rules(self):
        self.cli("install")
        docs = session.verified(self.root)
        for client in session.CLIENTS:
            for path, reason in [(self.root, "startup"), (self.child, "resume")]:
                self.rules.write_text("PRIVATE_SENTINEL " + reason, encoding="utf-8")
                msg = self.fire(client, path, source=reason)
                self.assertNotIn("PRIVATE_SENTINEL", msg)
                for key in session.CORE:
                    self.assertIn(docs["clayzor-" + key][1], msg)
                for key in session.EXTRA:
                    desc, body = docs["clayzor-" + key]
                    self.assertIn(desc, msg)
                    self.assertNotIn(body, msg)
                marker = msg.split()[-1]
                self.assertTrue(marker.startswith("CZ135-" + client.upper() + "-"))
                self.assertIn(marker.encode(), self.cli("status"))

    def test_unrelated_folder_and_wrong_event_are_silent(self):
        self.cli("install")
        self.assertEqual(self.fire("kimi", self.home), "")
        self.assertEqual(self.fire("codex", event="UserPromptSubmit"), "")
        self.assertNotIn(b"Last hook", self.cli("status"))

    def test_reject_all_base_changes_and_override(self):
        self.cli("install")
        self.assertEqual(len(session.PIN), 9)
        for rel in session.PIN:
            path = self.root / rel
            old = path.read_bytes()
            path.write_bytes(b"PRIVATE_SENTINEL")
            result = self.fire("kimi")
            self.assertNotIn("PRIVATE_SENTINEL", result)
            self.assertNotIn("CZ135-", result)
            self.assertIn(("MISMATCH " + rel).encode(), self.cli("status"))
            path.write_bytes(old)
        (self.root / "AGENTS.override.md").touch()
        self.assertNotIn("CZ135-", self.fire("codex"))

    def test_unknown_runtime_is_not_overwritten(self):
        self.cli("install")
        self.runtime.write_bytes(b"custom")
        for mode in ("install", "update", "rollback", "uninstall"):
            self.cli(mode, 2)
            self.assertEqual(self.runtime.read_bytes(), b"custom")

    def test_update_chain_from_seventh_integration(self):
        self.assertIn("e8f9dd8ecc0492b48ba10f4f410f826c9caac334b45c2e833f682afa8e44d825", setup.PREVIOUS)
        self.assertIn("50c8757970c453cb0e350bafbc8db4f2809c189c6d29eaa43bc6db6e7447929f", setup.PREVIOUS)
        self.assertEqual(sync.PINS, {**updater.HASHES, sync.BOTH: sync.UPDATER})
        for path, digest in sync.PINS.items():
            with self.subTest(path=path):
                self.assertEqual(sync.digest((REPO/path).read_bytes()), digest)

    def test_update_and_rollback(self):
        self.cli("install")
        original = self.runtime.read_bytes()
        config = self.k.read_bytes(), self.c.read_bytes()
        previous = b"previous\r\n"
        self.runtime.write_bytes(previous)
        backup = self.runtime.with_suffix(".bak")
        older = b"older\r\n"
        backup.write_bytes(older)
        with patch.dict(os.environ, self.env), patch.object(setup, "RUNTIME", self.runtime), \
                patch.object(setup, "PRIOR", backup), \
                patch.object(setup, "STATE", self.runtime.parent), \
                patch.object(setup, "PREVIOUS", {setup.digest(previous), setup.digest(older)}), \
                patch.object(Path, "cwd", return_value=self.root):
            setup.configure("update")
            self.assertEqual(self.runtime.read_bytes(), original)
            self.assertEqual(backup.read_bytes(), previous)
            setup.configure("update")
            self.assertEqual(backup.read_bytes(), previous)
            setup.configure("rollback")
            self.assertEqual(self.runtime.read_bytes(), previous)
        self.assertEqual((self.k.read_bytes(), self.c.read_bytes()), config)

    def test_atomic_rollback_on_write_error(self):
        def fail(path, data):
            if path == self.c:
                raise OSError("test sharing violation")
            session.atomic(path, data)

        with patch.object(setup, "atomic", side_effect=fail), self.assertRaises(OSError):
            setup.apply_changes([(self.runtime, None, b"temp"), (self.k, self.before, b"temp"),
                                 (self.c, self.c.read_bytes(), b"temp")])
        self.assertFalse(self.runtime.exists())
        self.assertEqual(self.k.read_bytes(), self.before)

    def test_manual_check_only_compares_pinned_files(self):
        def git(args):
            if args[1] == "rev-parse":
                return str(self.root) if "--show-toplevel" in args else "1234567"
            if args[1] == "ls-tree":
                return "\n".join(session.PIN)
            self.assertEqual(args[1:5], ["diff", "--name-only", "HEAD", "--"])
            self.assertEqual(set(args[5:]), set(session.PIN))
            return ""

        with patch.object(Path, "cwd", return_value=self.root), patch.object(launcher, "run_text", side_effect=git):
            self.assertEqual(len(launcher.check()[1]), 7)


if __name__ == "__main__":
    unittest.main()
