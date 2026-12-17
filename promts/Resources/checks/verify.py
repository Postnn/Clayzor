"""Validate the static pack. No connection to either application."""
import csv, json,sys,unittest
from pathlib import Path
from compare import read, diffs, clean
p=Path(__file__).resolve().parents[1]
def rows(name):
    with (p/"evidence"/(name+".csv")).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.reader(f,delimiter=";"))[1:]
def different(a,b):
    return bool(list(diffs(clean(a),clean(b),"")))
class Pack(unittest.TestCase):
    def test_graph(self):
        manifest=json.loads((p/"manifest.json").read_text(encoding="utf-8"))
        seen=set()
        allcases=[]
        for t in manifest:
            self.assertNotIn(t["id"],seen)
            self.assertTrue(set(t["requires"])<=seen)
            seen.add(t["id"])
            memo=(p/t["file"]).read_text(encoding="utf-8")
            self.assertTrue(t["cases"])
            for c in t["cases"]:
                self.assertIn(c,memo)
                allcases.append(c)
        self.assertEqual(len(seen),36)
        self.assertEqual(len(set(allcases)),147)
        self.assertEqual(allcases,[r[0] for r in rows("cases")])
        self.assertEqual(len(rows("pages")),12)
        for name,idx in [("pages",4),("commands",2),("sources",0)]:
            for row in rows(name):
                self.assertTrue(row[idx].split() and set(row[idx].split())<=seen)
        graph={t["id"]:set(t["requires"]) for t in manifest}
        active={"E02"}
        for k in reversed(list(graph)):
            if k in active: active.update(graph[k])
        self.assertEqual(active,seen)
    def test_xml_attributes(self):
        self.assertFalse(different({"$xml":'<Row ID="1" Name="A"/>'},{"$xml":'<Row Name="A" ID="1"></Row>'}))
    def test_xml_order(self):
        self.assertTrue(different({"$xml":"<R><A/><B/></R>"},{"$xml":"<R><B/><A/></R>"}))
    def test_types_and_missing(self):
        self.assertTrue(different(1,True))
        self.assertTrue(different("",None))
        self.assertTrue(different({"a":1},{}))
    def test_sample(self):
        a,b=[read(p/"checks"/x) for x in ("example.json","altered.json")]
        self.assertEqual(len(list(diffs(a,b,""))),4)
    def test_tree_fixture(self):
        data=json.loads((p/"checks/tree.json").read_text(encoding="utf-8"))
        nodes=data["nodes"]
        def people(node):
            return {person for child in nodes if node["l"]<=child["l"] and node["r"]>=child["r"] for person in child["persons"]}
        requested=set(data["filter"])
        direct=[n["id"] for n in nodes if requested <= set(n["persons"])]
        covered=[n["id"] for n in nodes if requested <= people(n)]
        self.assertEqual(direct,data["directAnd"])
        self.assertEqual(covered,data["subtreeAnd"])
        self.assertEqual([n["id"] for n in nodes if requested & set(n["persons"])],data["directOr"])
        self.assertEqual([n["id"] for n in nodes if not n["persons"]],data["withoutDirectLinks"])
        self.assertEqual(sorted([i for n in nodes for i in [n["l"],n["r"]]]),list(range(1,11)))
    def test_target(self):
        data=json.loads((p/"checks/tree.json").read_text(encoding="utf-8"))
        nodes=data["nodes"]
        def select(wanted):
            matches={r["id"] for r in nodes if set(wanted)<=set(r["persons"])}
            context={a["id"] for a in nodes for m in nodes if m["id"] in matches
                     and a["l"]<m["l"] and a["r"]>m["r"]}-matches
            return sorted(matches),sorted(context)
        self.assertEqual(select([17,21]),([120],[100]))
        self.assertEqual(select([17,17,21]),([120],[100]))
        nodes[-1]["persons"]=[17,17]
        self.assertEqual(select([17,21]),([],[]))
    def test_contract_examples(self):
        from fractions import Fraction
        def scale(value,reserve):
            return reserve if value is None else value
        self.assertEqual(scale(0,3),0)
        self.assertEqual([scale(None,x) for x in [0,2,3]],[0,2,3])
        def convert(q,old,new):return q / Fraction(new,old)
        self.assertEqual(convert(12,1,4),3)
        self.assertEqual(convert(3,4,1),12)
        self.assertEqual(7*10000+10001,8*10000+1)
        self.assertNotEqual((7,10001),(8,1))
        def nearest(levels):
            for codes in levels:
                if len(set(codes))>1:raise ValueError
                if codes:return codes[0]
        self.assertEqual(nearest([[],[],["K3"]]),"K3")
        self.assertEqual(nearest([["K4"],[],["K3"]]),"K4")
        with self.assertRaises(ValueError):nearest([["K3","K4"]])
    def test_review_gate(self):
        import release,tempfile
        fixes={k:r[0] for r in rows("fixes") for k in r[2].split()}
        self.assertEqual(len(fixes),39)
        self.assertEqual(len(rows("fixes")),10)
        self.assertEqual(len(rows("sources")),303)
        for t in json.loads((p/"manifest.json").read_text(encoding="utf-8")):
            memo=(p/t["file"]).read_text(encoding="utf-8")
            for r in rows("cases"):
                if r[1]==t["id"]:
                    self.assertIn("**"+r[0]+"** "+r[2],memo)
                    if r[0] in fixes:self.assertIn("("+fixes[r[0]]+")",memo)
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"review.csv"
            ref=release.rows(p/"evidence/cases.csv")
            def check(data):
                with f.open("w",encoding="utf-8-sig",newline="") as out:
                    csv.writer(out,delimiter=";").writerows(data)
                return release.validate(f)
            self.assertTrue(check(ref))
            for r in ref[1:]:
                r[3:]=["PASS","before","after","test.md",""]
            (f.parent/"test.md").write_text("synthetic",encoding="utf-8")
            self.assertEqual(set(check(ref)),set(fixes))
            for r in ref[1:]:
                if r[0] in fixes:
                    r[3]="FIX_VERIFIED"
                    r[7]=fixes[r[0]]+" negative control"
            self.assertFalse(check(ref))
            ref[1][6]="missing.md"
            self.assertIn(ref[1][0],check(ref))
            with self.assertRaises(ValueError):check(ref[:-1])
            with self.assertRaises(ValueError):check(ref+[ref[-1]])


    def test_schedule(self):
        from next_tasks import schedule
        plan=json.loads((p/"manifest.json").read_text(encoding="utf-8"))
        blank={r[0] for r in rows("cases")}
        self.assertEqual([x['task'] for x in schedule(plan,blank,[])['ready']],['A01'])
        blank.difference_update(plan[0]['cases'])
        self.assertEqual([x['task'] for x in schedule(plan,blank,[])['ready']],['A02','A03'])
        result=schedule(plan,set(),['C12'])
        self.assertEqual([x['task'] for x in result['ready']],['C12'])
        self.assertTrue({'C11','C08','D03','D07','E02'}<=set(result['recheck']))
        self.assertNotIn('B04',result['recheck'])
        self.assertEqual(schedule(plan,[],[])['waiting'],[])
        with self.assertRaises(ValueError):schedule(plan,[],['X99'])
if __name__=="__main__":
    unittest.main(verbosity=2)
