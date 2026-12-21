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
        self.assertEqual(len(docs),9)
        for client in session.CLIENTS:
            message=self.fire(client)
            self.assertIn("CZ135-"+client.upper(),message)
            self.assertLess(len(message.encode()),24000)
            for name in session.UI_EXTRA:
                desc,body=docs["clayzor-"+name]
                self.assertIn(desc,message)
                self.assertNotIn(body,message)
            self.assertNotIn("Local modifications",message)
        (self.root/"AGENTS.md").write_text("New local edits")
        self.assertIn("UI v1",self.fire("codex"))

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
