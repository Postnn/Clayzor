"""Offline checks for the Clayzor UI toolkit. Uses only temporary source files."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ClayzorUiCheck as u


class Ui(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        self.capture=contextlib.redirect_stdout(io.StringIO())
        self.capture.__enter__()
        self.addCleanup(self.capture.__exit__,None,None,None)

    def test_scanner_errors(self):
        for code,value in [
            ("UI01","window.open(url)"),("UI02","await Dialogs.ShowAsync<Test>()"),
            ("UI06","<MudTable T=\"x\" />"),("UI08",'<ClayTextBox Style="height:16px" />'),
            ("UI20",'<ClaySelect TItem="Row" TValue="int" />')
        ]:
            with self.subTest(rule=code):
                found=list(u.issues("Test.razor",value))
                self.assertIn(("ERROR",code),[(x[2],x[3]) for x in found])

    def test_razor_comment_and_owner(self):
        self.assertFalse(list(u.issues("Test.razor","@*\n<table>\n*@ <!-- <MudTable /> -->")))
        self.assertFalse(list(u.issues("src/Clayzor.Lib.Web.Controls/wwwroot/js/clayFormWindow.js","window.open(url)")))
        self.assertFalse(list(u.issues("Test.razor",'<ClaySelect TValue="int?" /><ClaySearchPage Title="A"/>')))
        self.assertFalse(list(u.issues("Test.razor",'<ClayInventoryMainMenu /><ClaySearchPage HasMenu="@(!Hide)" />')))

    def test_actions(self):
        pair='<ClayPageHeader Title="T" /><ClayEntityForm>'
        self.assertIn("UI23",[x[3] for x in u.issues("Test.razor",pair)])
        self.assertFalse(list(u.issues("Test.razor",pair[:-1]+' ToolbarVisible="false">')))

    def test_review(self):
        p=self.root/"Поле.css"
        p.write_text(".x .clay-field {height:13px}",encoding="utf-8")
        self.assertEqual(0,u.scan(self.root,["."],False,False))
        self.assertEqual(1,u.scan(self.root,["."],False,True))

    def test_changed_including_untracked(self):
        def git(*args):
            subprocess.run(["git","-C",str(self.root),*args],check=True,capture_output=True)
        git("init","-q")
        (self.root/"A.razor").write_text("<table>")
        git("add",".")
        git("-c","user.name=Fixture","-c","user.email=test@example.invalid","commit","-qm","fixture")
        (self.root/"B.razor").write_text("<ClayGrid />")
        git("add","B.razor")
        (self.root/"C.razor").write_text("<MudTable />")
        self.assertEqual({"B.razor","C.razor"},{x.name for x in u.changed(self.root)})
        self.assertEqual(1,u.scan(self.root,["."],True,False))

    def test_unavailable_is_not_green(self):
        with self.assertRaises(ValueError):
            u.scan(self.root,["."],False,False)
        for value in ({},{"name":"t","source":"v","files":[]},{"name":"t","source":"v","files":[{"path":"../x.js","once":["a"]}]}):
            with self.assertRaises(ValueError):
                u.contract(self.root,value)

    def test_order_and_duplicates(self):
        spec={"name":"a","source":"V4","files":[{"path":"x.razor","ordered":["abc","xyz"],"once":["abc"],"forbid":["bad"]}]}
        for source,expected in [("abc xyz",0),("xyz abc",1),("abc abc xyz",1),("abc bad xyz",1),("abc @* xyz *@",1)]:
            (self.root/"x.razor").write_text(source)
            self.assertEqual(u.contract(self.root,spec),expected)

    def test_rendered_state(self):
        case={"source":"test","state":"edit","ordered":[{"tag":"input","match":{"id":"a"},"attrs":{"disabled":False,"required":True}},{"tag":"button","match":{"id":"b"}},{"tag":"button","match":{"id":"c"},"absent":True}]}
        i='<input id="a" required>'
        b='<button id="b"></button>'
        self.assertEqual(u.render(i+b,case),0)
        for raw in [i+i+b,b+i,i.replace('required','disabled')+b,i+b+b.replace('"b"','"c"'),i]:
            self.assertEqual(u.render(raw,case),1)

    def test_width_budget(self):
        data=[dict(state="compact",available=360,fixed=24,minima=[120,208],gap=8)]
        self.assertEqual(u.budget(data),0)
        data[0]["available"]=359
        self.assertEqual(u.budget(data),1)

    def test_paging_review_boundaries(self):
        def codes(source):
            return [x[3] for x in u.issues("Search.razor",source)]
        grid = '<ClayGrid TEntity="Row"\n TotalCount="n" OnQueryChanged="Changed" />'
        self.assertEqual(["UI24"], codes(grid))
        self.assertEqual(["UI24"], codes('<ClayGrid OnQueryChanged="x" TotalCount="n"/>'))
        self.assertEqual([], codes('<ClayGrid TotalCount="n"/><ClayGrid OnQueryChanged="x"/>'))
        self.assertEqual([], codes('@* '+grid+' *@'))
        self.assertEqual(["UI25"], codes('total = rows.FirstOrDefault()?.Total ?? 0;'))
        self.assertEqual([], codes('total = response.TotalCount;'))

    def test_overlap_review_once_per_consumer(self):
        grid = '<ClayGrid OnQueryChanged="Read" TotalCount="n" />'
        tree = '<ClayTreeView\n OnNodeClick="Choose" />'
        def hints(source, path="Search.razor"):
            return [(line, level) for _, line, level, code, _ in u.issues(path, source) if code == "UI26"]
        self.assertEqual([(2, "REVIEW")], hints(tree + "\n" + grid * 5))
        self.assertEqual([(1, "REVIEW")], hints('<ClayText ValueChanged="Edit" />' + grid))
        self.assertEqual([(1, "REVIEW")], hints('<ClayGrid OnQueryChanged="Read" OnRowActivate="Pick"/>'))
        self.assertFalse(hints(grid + '@* ' + tree + ' *@'))
        self.assertFalse(hints(tree + '<ClayGrid Items="items" />'))
        self.assertFalse(hints(tree + grid, "src/Clayzor.Lib.Web.Controls/Example.razor"))

    def test_vertical_budget(self):
        row=dict(state="two rows",axis="height",available=100,fixed=40,minima=[22,22],gap=16)
        self.assertEqual(0,u.budget([row]))
        self.assertEqual(1,u.budget([dict(row,available=99)]))
        with self.assertRaises(ValueError):
            u.budget([dict(row,axis="other")])

    def test_stores_contract_and_missing_pager(self):
        spec = json.loads((u.VALIDATION/"stores.json").read_text(encoding="utf-8"))
        self.assertIn("stores",u.PROFILES)
        self.assertIn("StoreEntryTests.MixedSearchCommand",u.METHODS["stores"])
        for part in spec["files"]:
            path=self.root/part["path"]
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(" ".join(part["ordered"]),encoding="utf-8")
        self.assertEqual(0,u.contract(self.root,spec))
        page=self.root/spec["files"][0]["path"]
        page.write_text(page.read_text(encoding="utf-8").replace("OnQueryChanged=", "NoEvent="),encoding="utf-8")
        self.assertEqual(1,u.contract(self.root,spec))

    def test_explicit_node_with_spaces_and_empty_path(self):
        for name in u.JS:
            path=self.root/u.TEST/(name+".test.mjs")
            path.parent.mkdir(parents=True,exist_ok=True)
            path.touch()
        node=self.root/"Node JS"/"node.exe"
        node.parent.mkdir()
        node.touch(mode=0o755)
        with patch.object(u.shutil,"which",return_value=None), patch.object(u.subprocess,"run") as call:
            for path in (None,Path("node"),node.parent,node.with_name("missing")):
                with self.assertRaises(ValueError):
                    u.run(self.root,"shared",False,path)
            call.assert_not_called()
            u.run(self.root,"shared",False,node)
            call.assert_called_once_with([str(node),"--test",*[
                str(self.root/u.TEST/(name+".test.mjs")) for name in u.JS
            ]],cwd=self.root,check=True)

    def test_nonpassing_or_partial_trx(self):
        file=self.root/"results.trx"
        def make(value):
            file.write_text('<TestRun xmlns="urn:t"><TestDefinitions><UnitTest id="a"><TestMethod className="Suite" name="Case"/></UnitTest></TestDefinitions><Results>'+value+'</Results></TestRun>')
        row='<UnitTestResult testId="a" outcome="Passed"/>'
        make(row)
        u.read_trx(file,["Suite.Case"])
        for bad in ["",row+row,row.replace("Passed","Failed"),row.replace("Passed","NotExecuted"),row.replace('id="a"','id="b"').replace('Id="a"','Id="b"')]:
            make(bad)
            with self.assertRaises(ValueError):
                u.read_trx(file,["Suite.Case"])


if __name__=="__main__":
    unittest.main()
