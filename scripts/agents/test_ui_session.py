"""No agent is started. Exercise both SessionStart payloads and the previous profile."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE))
sys.dont_write_bytecode=True
import ClayzorSession135 as session


class UiSession(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home=Path(temp.name).resolve()/"Тест папка"
        self.root=home/"Clayzor"
        self.env=dict(os.environ,HOME=str(home),USERPROFILE=str(home))
        (self.root/"src").mkdir(parents=True)
        (self.root/".git").touch()
        (self.root/"Clayzor.sln").touch()
        (self.root/"AGENTS.md").write_text("Local modifications")
        self.copy(session.PIN)

    def copy(self,paths):
        for path in paths:
            p=self.root/path
            p.parent.mkdir(parents=True,exist_ok=True)
            data=(REPO/path).read_bytes().replace(b"\r\n",b"\n")
            p.write_bytes(data.replace(b"\n",b"\r\n"))

    def fire(self,client):
        r=subprocess.run([sys.executable,"-I","-S","-B",str(HERE/"ClayzorSession135.py"),"hook",client],
                         input=json.dumps(dict(hook_event_name="SessionStart",cwd=str(self.root/"src"))).encode(),
                         capture_output=True,check=True,env=self.env)
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]

    def test_base_and_full(self):
        for client in session.CLIENTS:
            self.assertNotIn("clayzor-ui-",self.fire(client))
        self.copy(session.UI_PIN)
        docs=session.verified(self.root)
        self.assertEqual(len(docs),10)
        for client in session.CLIENTS:
            message=self.fire(client)
            self.assertIn("CZ135-"+client.upper(),message)
            self.assertLess(len(message.encode()),24000)
            self.assertIn("Действия во время ожидания", message)
            self.assertEqual(message.count(docs["clayzor-delegation"][1]),1)
            self.assertEqual(message.count("Встроен .agents/skills/"),3)
            self.assertTrue(message.split()[-1].startswith("CZ135-"+client.upper()+"-"))
            self.assertIn("UI v1.2 проверен", message)
            for name in session.UI_EXTRA:
                desc,body=docs["clayzor-"+name]
                self.assertIn(desc,message)
                self.assertNotIn(body,message)
            self.assertNotIn("Local modifications",message)
        (self.root/"AGENTS.md").write_text("New local edits")
        self.assertIn("UI v1.2 проверен",self.fire("codex"))

    def test_editor_context_both_clients(self):
        self.copy(session.UI_PIN)
        for client in session.CLIENTS:
            self.assertNotIn("clayzor-editor-conventions", self.fire(client))
        self.copy(session.EDITOR_PIN)
        (self.root/"AGENTS.md").write_bytes(b"clayzor-editor-conventions")
        docs = session.verified(self.root)
        self.assertEqual(len(docs), 11)
        self.assertEqual(len(session.active_pins(self.root)), 32)
        self.assertIn("TablePermissions", docs["clayzor-implementation"][1])
        desc, body = docs["clayzor-editor-conventions"]
        self.assertIn("вспомогательных диалогов редактирования", desc)
        self.assertIn("OK → Применить → Обновить → Отмена", body)
        self.assertIn("ClayDialogActions", body)
        self.assertIn("ClayToolbarButton", body)
        self.assertIn("ClayErrorBar", desc)
        self.assertIn("SQL 229/230", body)
        self.assertIn("ровно один ClayErrorBar", docs["clayzor-ui-validation"][1])
        for client in session.CLIENTS:
            message = self.fire(client)
            self.assertIn("CZ135-" + client.upper(), message)
            self.assertLess(len(message.encode()), 24000)
            self.assertEqual(message.count("Встроен .agents/skills/"), 3)
            self.assertIn(desc, message)
            self.assertNotIn(body, message)
            self.assertNotIn("StoreActual", message)
            self.assertIn("UI v1.2 проверен", message)

    def test_document_forms_embedded_in_both_clients(self):
        self.copy({**session.UI_PIN, **session.EDITOR_PIN, **session.DOCUMENT_PIN})
        (self.root/"AGENTS.md").write_bytes((REPO/"AGENTS.md").read_bytes())
        docs = session.verified(self.root)
        self.assertEqual(len(docs), 12)
        self.assertEqual(len(session.active_pins(self.root)), 40)
        body = docs["clayzor-document-forms"][1]
        for client in session.CLIENTS:
            message = self.fire(client)
            self.assertEqual(message.count("Встроен .agents/skills/"), 4)
            self.assertEqual(message.count(body), 1)
            self.assertIn("## Проверка следующего типа", message)
            self.assertEqual(message.count("ReconcileAsync"), 1)
            self.assertIn("повтор при потере фокуса", message)
            self.assertIn("основания своего типа и поля", message)
            self.assertIn("затем результат у владельца", message)
            self.assertNotIn("# Как подключать семейство", message)
            self.assertTrue(message.split()[-1].startswith("CZ135-"+client.upper()+"-"))
            self.assertLess(len(message.encode()), 24000)

    def test_document_files_cannot_silently_disappear_or_change(self):
        self.copy({**session.UI_PIN, **session.EDITOR_PIN, **session.DOCUMENT_PIN})
        (self.root/"AGENTS.md").write_bytes((REPO/"AGENTS.md").read_bytes())
        for rel in session.DOCUMENT_PIN:
            with self.subTest(path=rel):
                p = self.root/rel
                p.unlink()
                self.assertNotIn("CZ135-", self.fire("kimi"))
                p.write_bytes(b"untrusted sentinel")
                msg = self.fire("codex")
                self.assertNotIn("CZ135-", msg)
                self.assertNotIn("untrusted sentinel", msg)
                self.copy([rel])
        shutil.rmtree(self.root/session.DOCUMENT_DIR)
        self.assertNotIn("CZ135-", self.fire("codex"))

    def test_document_profile_requires_complete_editor_profile(self):
        self.copy({**session.UI_PIN, **session.DOCUMENT_PIN})
        self.assertNotIn("CZ135-", self.fire("codex"))

    def test_ninth_profile_is_atomic(self):
        self.check_document_profile("SZ_NINTH_DOCUMENT_PIN", {"SKILL.md", "implementation.md", "families.md", "sections.md"})

    def test_archive_profile_is_atomic(self):
        self.check_document_profile("SZ_ARCHIVE_DOCUMENT_PIN", {"SKILL.md", "implementation.md", "families.md", "sections.md"})

    def test_print_profile_is_atomic(self):
        self.check_document_profile("SZ_PRINT_DOCUMENT_PIN", {"SKILL.md", "implementation.md", "families.md", "signatures.md", "sections.md"})

    def check_document_profile(self, attribute, filenames):
        self.copy({**session.UI_PIN, **session.EDITOR_PIN, **session.DOCUMENT_PIN})
        (self.root/"AGENTS.md").write_bytes((REPO/"AGENTS.md").read_bytes())
        pins = dict(getattr(session, attribute))
        changed = [p for p, sha in pins.items() if session.DOCUMENT_PIN[p] != sha]
        self.assertEqual({Path(p).name for p in changed}, filenames)
        old = {key: ("old " + key).encode() for key in changed}
        old[session.DOCUMENT_DIR + "/SKILL.md"] = (
            b"---\nname: clayzor-document-forms\ndescription: prior release\n---\nPRIOR PROFILE\n"
        )
        pins.update({k: hashlib.sha256(v).hexdigest() for k,v in old.items()})
        with patch.object(session, attribute, pins):
            for path, data in old.items():
                (self.root/path).write_bytes(data)
                with self.assertRaises(ValueError):
                    session.session_context(self.root,"MIXED")
                self.copy([path])
            for path, data in old.items():
                (self.root/path).write_bytes(data)
            with self.assertRaises(ValueError):
                session.verified(self.root)
            for client in session.CLIENTS:
                marker="CZ135-" + client.upper() + "-00000000"
                result=session.session_context(self.root,marker)
                self.assertIn("PRIOR PROFILE",result)
                self.assertTrue(result.endswith(marker))

    def test_eighth_profile_is_atomic(self):
        self.copy({**session.UI_PIN, **session.EDITOR_PIN, **session.DOCUMENT_PIN})
        (self.root/"AGENTS.md").write_bytes((REPO/"AGENTS.md").read_bytes())
        changed = [p for p, sha in session.EIGHTH_DOCUMENT_PIN.items() if session.DOCUMENT_PIN[p] != sha]
        self.assertEqual({Path(p).name for p in changed}, {"SKILL.md", "families.md", "implementation.md", "signatures.md", "sections.md"})
        old = {p: ("previous " + p).encode() for p in changed}
        old[session.DOCUMENT_DIR + "/SKILL.md"] = (
            b"---\nname: clayzor-document-forms\ndescription: prior release\n---\nEIGHTH BODY\n"
        )
        pins = dict(session.EIGHTH_DOCUMENT_PIN)
        pins.update({p: hashlib.sha256(data).hexdigest() for p, data in old.items()})
        with patch.object(session, "EIGHTH_DOCUMENT_PIN", pins):
            for path, data in old.items():
                (self.root/path).write_bytes(data)
                with self.assertRaises(ValueError):
                    session.session_context(self.root, "TEST")
                self.copy([path])
            for path, data in old.items():
                (self.root/path).write_bytes(data)
            with self.assertRaises(ValueError):
                session.verified(self.root)
            for client in session.CLIENTS:
                marker = "CZ135-" + client.upper() + "-00000000"
                result = session.session_context(self.root, marker)
                self.assertTrue(result.endswith(marker))
                self.assertEqual(result.count("EIGHTH BODY"), 1)
                self.assertNotIn("ReconcileAsync", result)

    def test_previous_document_release_is_all_or_nothing(self):
        self.copy({**session.UI_PIN, **session.EDITOR_PIN, **session.DOCUMENT_PIN})
        (self.root/"AGENTS.md").write_bytes((REPO/"AGENTS.md").read_bytes())
        # Model a previous body and one previous reference without shipping
        # duplicate skill files. Each mixed combination must fail closed.
        skill = session.DOCUMENT_DIR + "/SKILL.md"
        ref = session.DOCUMENT_DIR + "/references/sections.md"
        old = {skill: b"---\nname: clayzor-document-forms\ndescription: prior release\n---\nPREVIOUS\n",
               ref: b"PREVIOUS reference only\n"}
        previous = dict(session.DOCUMENT_PIN)
        previous.update({rel: hashlib.sha256(data).hexdigest() for rel, data in old.items()})
        with patch.object(session, "PREVIOUS_DOCUMENT_PIN", previous):
            for rel, data in old.items():
                with self.subTest(mixed=rel):
                    (self.root/rel).write_bytes(data)
                    with self.assertRaises(ValueError):
                        session.session_context(self.root, "TEST")
                    self.copy([rel])
            for rel, data in old.items():
                (self.root/rel).write_bytes(data.replace(b"\n", b"\r\n"))
            with self.assertRaises(ValueError):
                session.verified(self.root)
            for client in session.CLIENTS:
                marker = "CZ135-" + client.upper() + "-00000000"
                result = session.session_context(self.root, marker)
                self.assertEqual(result.count("Встроен .agents/skills/"), 4)
                self.assertEqual(result.count("PREVIOUS"), 1)
                self.assertTrue(result.endswith(marker))
            (self.root/ref).unlink()
            with self.assertRaises(ValueError):
                session.session_context(self.root, "TEST")

    def test_previous_vacation_and_mixed_profile(self):
        self.copy({**session.UI_PIN, **session.EDITOR_PIN, **session.VACATION_PIN})
        (self.root/"AGENTS.md").write_bytes(b"clayzor-document-forms")
        # Simulate the old text only in this test. Never compute trusted pins at runtime.
        pin = session.DOCUMENT_DIR + "/SKILL.md"
        data = (self.root/pin).read_bytes().replace(b"\r\n", b"\n") + b" old"
        (self.root/pin).write_bytes(data)
        simulated = {rel: session.DOCUMENT_PIN[rel] for rel in session.VACATION_PIN}
        simulated[pin] = hashlib.sha256(data).hexdigest()
        with patch.object(session, "VACATION_PIN", simulated):
            result = session.session_context(self.root, "TEST")
            self.assertIn("clayzor-document-forms — ", result)
            self.assertEqual(result.count("Встроен .agents/skills/"), 3)
            self.copy([session.DOCUMENT_DIR + "/references/workflow.md"])
            with self.assertRaises(ValueError):
                session.session_context(self.root, "TEST")

    def test_editor_partial_or_changed_never_falls_back(self):
        self.copy(session.UI_PIN)
        self.copy(session.EDITOR_PIN)
        for rel in session.EDITOR_PIN:
            path = self.root/rel
            path.unlink()
            for client in session.CLIENTS:
                self.assertNotIn("CZ135-", self.fire(client))
            path.write_bytes(b"sentinel untrusted")
            for client in session.CLIENTS:
                message = self.fire(client)
                self.assertNotIn("CZ135-", message)
                self.assertNotIn("sentinel untrusted", message)
            self.copy([rel])
        shutil.rmtree(self.root/session.EDITOR_DIR)
        (self.root/"AGENTS.md").write_bytes((REPO/"AGENTS.md").read_bytes())
        for client in session.CLIENTS:
            self.assertNotIn("CZ135-", self.fire(client))

    def test_editor_requires_ui_and_delegation(self):
        self.copy(session.EDITOR_PIN)
        self.assertNotIn("CZ135-", self.fire("kimi"))
        self.copy(session.UI_PIN)
        self.remove_delegation()
        self.assertNotIn("CZ135-", self.fire("codex"))

    def remove_delegation(self):
        shutil.rmtree((self.root/session.DELEGATION).parent)

    def test_previous_v12_and_incomplete_delegation(self):
        self.copy(session.UI_PIN)
        path=self.root/session.DELEGATION
        for data in (b"untrusted sentinel", None):
            if data is None:
                path.unlink()
            else:
                path.write_bytes(data)
            for client in session.CLIENTS:
                message=self.fire(client)
                self.assertNotIn("CZ135-",message)
                self.assertNotIn("untrusted sentinel",message)
        self.remove_delegation()
        with self.assertRaises(ValueError):
            session.verified(self.root)
        for client in session.CLIENTS:
            message=self.fire(client)
            self.assertIn("UI v1.2 проверен",message)
            self.assertEqual(message.count("Встроен .agents/skills/"),2)
            self.assertNotIn("clayzor-delegation",message)
        (self.root/"AGENTS.md").write_bytes((REPO/"AGENTS.md").read_bytes())
        for client in session.CLIENTS:
            self.assertNotIn("CZ135-",self.fire(client))

    def test_v11_and_mixed_worktrees(self):
        self.remove_delegation()
        self.copy(session.UI_PIN)
        # Stand in for 1.1 bytes in this test only. Even one 1.2 file must fail.
        old = {}
        for rel in session.V11_HASHES:
            path = self.root / rel
            data = path.read_bytes() + b"\r\n"
            path.write_bytes(data)
            old[rel] = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()
        with patch.object(session, "V11_HASHES", old):
            with self.assertRaises(ValueError):
                session.verified(self.root)
            self.assertIn("UI v1.1 проверен", session.session_context(self.root, "TEST"))
            for rel in old:
                saved = (self.root / rel).read_bytes()
                self.copy([rel])
                with self.assertRaises(ValueError):
                    session.session_context(self.root, "TEST")
                (self.root / rel).write_bytes(saved)

    def test_previous_is_a_whole_release(self):
        self.copy(session.UI_PIN)
        self.assertEqual(len(session.active_pins(self.root)),30)
        self.remove_delegation()
        # Simulate previous hashes without shipping executable copies of old tools.
        old = {}
        for rel in session.V1_HASHES:
            path=self.root/rel
            raw=path.read_bytes()+b"\r\n"
            path.write_bytes(raw)
            old[rel]=hashlib.sha256(raw.replace(b"\r\n",b"\n")).hexdigest()
        with patch.object(session,"V1_HASHES",old):
            with self.assertRaises(ValueError):
                session.verified(self.root,version="1")
            for rel in session.V11_ADDED:
                (self.root/rel).unlink()
            with self.assertRaises(ValueError):
                session.verified(self.root)
            docs=session.verified(self.root,version="1")
            self.assertEqual(len(docs),9)
            self.assertIn("UI v1 проверен",session.session_context(self.root,"TEST"))
            self.copy([".agents/skills/clayzor-review/SKILL.md"])
            with self.assertRaises(ValueError):
                session.verified(self.root,version="1")
            self.assertNotIn("CZ135-",self.fire("codex"))

    def test_missing_stores_is_not_v1(self):
        self.copy(session.UI_PIN)
        (self.root/session.V11_ADDED[0]).unlink()
        for client in session.CLIENTS:
            self.assertNotIn("CZ135-",self.fire(client))

    def test_partial_and_changed(self):
        self.copy(list(session.UI_PIN)[:1])
        self.assertNotIn("CZ135-",self.fire("kimi"))
        self.copy(session.UI_PIN)
        for path in session.UI_PIN:
            p=self.root/path
            saved=p.read_bytes()
            p.write_bytes(saved+b"x")
            with self.assertRaises(ValueError):
                session.verified(self.root)
            p.write_bytes(saved)
        (self.root/"scripts/agents/ClayzorUiCheck.py").unlink()
        self.assertNotIn("CZ135-",self.fire("codex"))


if __name__=="__main__":
    unittest.main()
