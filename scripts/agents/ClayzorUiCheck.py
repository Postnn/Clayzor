"""Clayzor UI checks. Python >= 3.9. Explicit local inputs only. No browser."""
import argparse
import collections
import html.parser
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

EXT = {".razor", ".cs", ".css", ".js"}
SKIP = {".git", ".vs", "node_modules", "obj", "bin", "publish", "packages"}
TEST = Path("tests/Clayzor.Lib.Web.Controls.Tests")
HERE = Path(__file__).resolve().parent
VALIDATION = HERE.parents[1] / ".agents/skills/clayzor-ui-validation/references"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def inside(root, file):
    p = Path(os.path.abspath(root / file))
    check(p.is_relative_to(root) and p.resolve() == p, f"Outside root or link: {file}")
    return p


def link(p):
    return p.is_symlink() or bool(getattr(p.lstat(), "st_file_attributes", 0) & 0x400)


def read(p):
    check(not link(p) and p.is_file() and p.stat().st_size <= 8000000, f"Invalid file: {p}")
    return p.read_text(encoding="utf-8-sig")


def git(base, *args):
    return subprocess.check_output(["git", "-C", str(base), *args]).decode("utf-8")


def changed(base):
    check(Path(git(base, "rev-parse", "--show-toplevel").strip()).samefile(base),
          f"Use the root of ONE Git repository: {base}")
    names = set()
    for args in [("diff", "--name-only", "--no-renames", "--diff-filter=ACMT", "-z", "HEAD", "--"),
                 ("ls-files", "--others", "--exclude-standard", "-z")]:
        names.update(git(base, *args).split("\0"))
    for name in sorted(names):
        if name and Path(name).suffix.lower() in EXT:
            p = inside(base, name)
            if p.is_file():
                yield p


def walk(p):
    check(not link(p), f"Link: {p}")
    if p.is_file():
        if p.suffix.lower() in EXT:
            yield p
        return
    check(p.is_dir(), f"Not found: {p}")
    for child in sorted(p.iterdir()):
        if child.name.lower() not in SKIP and not link(child):
            yield from walk(child)


def clean(s, ext):
    comments = [r"@\*[\s\S]*?\*@", r"<!--[\s\S]*?-->"] if ext == ".razor" else []
    if ext != ".css":
        comments.append(r"(?m:^[ \t]*//[^\n]*)")
    comments.append(r"/\*[\s\S]*?\*/")
    return re.sub("|".join(comments), lambda m: re.sub(r"[^\n]", " ", m.group()), s)


def issues(name, text):
    ext = Path(name).suffix.lower()
    s = clean(text, ext)
    shared = "Clayzor.Lib.Web.Controls" in Path(name).parts
    def emit(pattern, code, message, level="REVIEW", flags=re.I):
        for match in re.finditer(pattern, s, flags):
            yield (name, s.count("\n", 0, match.start()) + 1, level, code, message)
    if ext in (".razor", ".cs", ".js"):
        if not (shared and Path(name).name == "clayFormWindow.js"):
            yield from emit(r'''\bwindow\s*\.\s*open\s*\(|\bInvokeVoidAsync\s*\(\s*"open"''',
                            "UI01", "Use ClayFormWindowService / clayOpen", "ERROR")
        yield from emit(r"\b(?:Dialogs?|DialogService|_dialogs?|_dialogService)\s*\.\s*ShowAsync\s*[<(]",
                        "UI02", "Use ShowExAsync and DragMode.Simple", "ERROR")
        yield from emit(r"\bShowExAsync(?:<[^;()]+>)?\s*\([^;]{0,800}?new\s+DialogOptionsEx\s*\{(?![^}]*DragMode)[^}]*\}",
                        "UI03", "Trace effective DragMode including wrappers")
        if not shared:
            yield from emit(r"\b(?:AutoFocus\s*=\s*[\"'](?:@)?true|FocusAsync\s*\(|autofocus(?=\s|/?>))",
                            "UI04", "Check FORM-04, validation priority, late responses")
            yield from emit(r"\bsetTimeout\s*\([^;]{0,180}?\.focus\s*\(", "UI05", "Local focus timer")
    if ext == ".razor" and not shared:
        yield from emit(r"<(?:table|MudTable|MudDataGrid|MudSimpleTable)(?=\s|>)",
                        "UI06", "Check ClayGrid mode for tabular data", "ERROR")
        yield from emit(r"<(?:MudTextField|MudSelect|MudDatePicker|MudTimePicker|input|textarea|select)(?=\s|/?>)",
                        "UI07", "Check Clay analogue and special-purpose exceptions")
        yield from emit(r"""<Clay(?:Text(?:Box)?|Time|DatePicker|Select|Number|ComboBox)\b[^>]*?\bStyle\s*=\s*["'][^"']*?\b(?:min-|max-)?(?:height|block-size)\s*:\s*\d+(?:\.\d+)?(?:px|rem|em)""",
                        "UI08", "Local single-line control height", "ERROR")
        yield from emit(r"""\bstyle\s*=\s*["'][^"']*?(?<![-\w])(?:width|inline-size)\s*:\s*[4-9]\d\dpx|\bstyle\s*=\s*["'][^"']*?(?<![-\w])width\s*:\s*\d{4,}px""",
                        "UI09", "Check width budget at narrow sizes")
        yield from emit(r'<ClaySelect\b[^>]*?\bTValue\s*=\s*"(?:int|long|short|Guid|bool|decimal|byte|DateTime)"',
                        "UI20", "ClaySelect requires a nullable value type", "ERROR")
        yield from emit(r'<ClaySelect\b[^>]*?\bOptions\s*=\s*"@?\(?new\b',
                        "UI21", "Do not recreate ClaySelectOptions at every render")
        yield from emit(r'<Clay(?:Time|DatePicker)\b[^>]*?\bStyle\s*=\s*"[^"]*?\b(?:width|inline-size)\s*:',
                        "UI22", "Date/time width belongs to Controls")
        header=re.search(r'<ClayPageHeader\b[^>]*>',s)
        entity=re.search(r'<ClayEntityForm\b[^>]*>',s)
        if header and entity and not re.search(r'HasMenu\s*=\s*"@?true"',header.group()) and not re.search(r'ToolbarVisible\s*=\s*"@?false"',entity.group()):
            yield from emit(r"<ClayPageHeader\b","UI23","Check duplicate EntityFormActions in header and editor after loading")
        if re.search(r"<ClaySearchPage\b", s):
            yield from emit(r"<(?:PageTitle|ClayPageHeader)\b", "UI10", "Possible duplicate header or title")
            if "<ClayInventoryMainMenu" in s and not re.search(r'<ClaySearchPage\b[^>]*\bHasMenu\s*=\s*"(?:true"|@[^"]+)', s):
                yield from emit(r"<ClaySearchPage\b", "UI11", "Verify HasMenu with existing menu")
        yield from emit(r"<style\b", "UI12", "Move styling to its owner")
        yield from emit(r"""\bstyle\s*=\s*["'][^"']*?(?<![-\w])(?:background(?:-color)?|color|font-size|font-family|border-color)\s*:""",
                        "UI13", "Inline appearance, verify StyleGuard and theme")
        # Identify a server-paging consumer, not a proven defect in the grid.
        yield from emit(r"<ClayGrid\b(?=[^<>]*\bTotalCount\s*=)(?=[^<>]*\bOnQueryChanged\s*=)",
                        "UI24", "Verify 5/8 reachability, shrinking results and delayed size changes")
        # One reminder per form. Mark the competing action, even outside the grid.
        if re.search(r"<ClayGrid\b[^<>]*\sOnQueryChanged\s*=", s, re.I):
            action = (re.search(r"\s(?:OnNodeClick|OnRowActivate|OnAdd|ValueChanged)\s*=", s, re.I)
                      or re.search(r"\s@?onclick\s*=", s, re.I))
            if action:
                yield (name, s.count("\n", 0, action.start() + 1) + 1, "REVIEW", "UI26",
                       "Trigger a second action while the first is pending. Check owner, effects and next action")
    if ext in (".razor", ".cs") and not shared:
        yield from emit(r"\bFirstOrDefault\s*\(\s*\)\s*\?\.\s*(?:Total|TotalCount)\s*\?\?\s*0\b",
                        "UI25", "Check lost total on an empty page beyond page 1")
    if ext == ".css" and not shared:
        yield from emit(r"(?<![-\w])--clay-tree-pane-width\s*:", "UI19", "Check split-panel width boundary and owner agreement")
        yield from emit(r"(?:--clay-(?:control-height|date-width|time-width|grid-row-height|font-size))\s*:",
                        "UI14", "Local override of shared sizes")
        yield from emit(r"[^{}\n]*\.(?:mud-|clay-)[\w-]+[^{}]*\{[^{}]*(?:\b(?:height|width|padding(?:-top)?|font-size|background|color|overflow|grid-template-columns)\s*:|!important)",
                        "UI15", "Check ownership, density and shared consumer impact")
        yield from emit(r"(?:min-width|width|inline-size)\s*:\s*(?:[5-9]\d\d|\d{4,})px\s*[;}]",
                        "UI16", "Check resize and clipping")
        yield from emit(r"overflow(?:-[xy])?\s*:\s*hidden\b", "UI17", "Verify full text, tooltip and keyboard access")
    if ext == ".cs" and not shared:
        yield from emit(r"\b(?:ControlHeight|InputHeight)\s*=\s*\d+", "UI18", "Check shared control sizing")


def scan(root, paths, diff, strict):
    files = set()
    for name in paths:
        path = inside(root, name)
        files.update(changed(path) if diff else walk(path))
    check(files, "No supported files. Specify the module, not only the superproject gitlink.")
    found = sorted(item for p in files for item in issues(p.relative_to(root).as_posix(), read(p)))
    for path, line, level, rule, reason in found:
        print(f"{level} {rule} {path}:{line} {reason}")
    errors = sum(x[2] == "ERROR" for x in found)
    print(f"SCAN files={len(files)} errors={errors} review={len(found)-errors} static-only")
    return int(bool(errors or (strict and found)))


def normalized(text):
    return " ".join(text.split())


def strings(items):
    return isinstance(items, list) and all(isinstance(s, str) and normalized(s) for s in items)


def contract(root, data):
    check(isinstance(data, dict) and set(data) == {"name", "source", "files"} and
          strings([data["name"], data["source"]]) and isinstance(data["files"], list) and data["files"],
          "Require name, independent source and non-empty files")
    count = errors = 0
    for part in data["files"]:
        check(isinstance(part, dict) and set(part) <= {"path", "ordered", "once", "forbid", "contains"}
              and strings([part.get("path")]), "Invalid file rule")
        p = inside(root, part["path"])
        check(p.suffix in EXT, "Unsupported extension")
        text = normalized(clean(read(p), p.suffix))
        check(any(part.get(k) for k in ["ordered","once","contains"]), "No positive assertions")
        for mode in ("ordered","once","forbid","contains"):
            items = part.get(mode, [])
            check(strings(items), "Invalid assertions")
            index = 0
            for value in items:
                count += 1
                token = normalized(value)
                pos = text.find(token, index if mode == "ordered" else 0)
                ok = pos < 0 if mode == "forbid" else text.count(token) == 1 if mode == "once" else pos >= 0
                if not ok:
                    errors += 1
                    print("DIFF", part["path"], mode, value)
                if mode == "ordered" and pos >= 0:
                    index = pos + len(token)
    print(f"CONTRACT {data['name']} checks={count} differences={errors} source-only",flush=True)
    return int(bool(errors))


class Render(html.parser.HTMLParser):
    """Extract the requested subset of markup emitted by bUnit. No DOM execution."""
    def __init__(self):
        super().__init__()
        self.nodes = []

    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))


def render(markup, spec):
    check(isinstance(spec, dict) and set(spec) == {"state","source","ordered"} and
          strings([spec["state"], spec["source"]]) and isinstance(spec["ordered"], list) and spec["ordered"],
          "Missing state, independent source or ordered nodes")
    parser = Render()
    parser.feed(markup)
    parser.close()
    check(parser.nodes, "Empty markup")
    last = -1
    errors = 0
    positive = 0
    for rule in spec["ordered"]:
        check(isinstance(rule,dict) and set(rule) <= {"tag","match","attrs","absent"} and
              strings([rule.get("tag")]) and isinstance(rule.get("match"), dict) and rule["match"]
              and isinstance(rule.get("attrs",{}),dict) and type(rule.get("absent",False)) is bool,
              "Invalid markup rule")
        check(all(isinstance(k,str) and isinstance(v,str) for k,v in rule["match"].items()) and
              all(isinstance(k,str) and (isinstance(v,str) or isinstance(v,bool)) for k,v in rule.get("attrs",{}).items()),
              "Use string matchers and string or boolean attribute expectations")
        def matches(attrs, conditions):
            return all(((k in attrs) == v if type(v) is bool else attrs.get(k) == v)
                       for k,v in conditions.items())
        hits = [(i,a) for i,(tag,a) in enumerate(parser.nodes) if tag == rule["tag"] and matches(a,rule["match"])]
        if rule.get("absent"):
            ok = not hits
        else:
            positive += 1
            ok = len(hits)==1 and hits[0][0]>last and matches(hits[0][1],rule.get("attrs",{}))
            if len(hits)==1:
                last=hits[0][0]
        if not ok:
            errors+=1
            print("RENDER-DIFF",spec["state"],rule["tag"],list(rule["match"].keys()))
    check(positive, "No positive render assertions")
    print("RENDER",spec["state"],"checks",len(spec["ordered"]),"differences",errors,"markup-only")
    return int(bool(errors))


def budget(matrix):
    """Space for a row or column on one axis; all measurements in CSS pixels."""
    check(isinstance(matrix,list) and matrix,"Empty layout matrix")
    issues=0
    for row in matrix:
        check(isinstance(row,dict) and set(row)-{"axis"}=={"state","available","fixed","gap","minima"} and
              row.get("axis","width") in ("width","height") and
              strings([row["state"]]) and isinstance(row["minima"],list) and row["minima"],
              "Invalid layout row")
        check(all(type(x) in (float,int) and 0 <= x < 100000 for x in
                  [row["available"],row["fixed"],row["gap"],*row["minima"]]) and row["available"]>0,
              "Invalid dimension")
        need=row["fixed"] + sum(row["minima"]) + row["gap"]*(len(row["minima"])-1)
        remaining=round(row["available"]-need,3)
        issues += remaining<0
        print("OVERFLOW-RISK" if remaining<0 else "ESTIMATE",row["state"],row.get("axis","width"),"free px",remaining)
    return int(bool(issues))


PROFILES = ("persons", "stores", "inventory", "locations", "resources", "users", "themes", "medicaltests")

METHODS = {
    "shared": [
        "ClayPageHeaderTests.HeaderUsesLocationsTypography",
        "ClayPageHeaderTests.SearchPageOwnsLayout",
        "ClayPageHeaderTests.WindowTitleMatchesForm",
        "ClayRequiredFieldStyleTests.SelectHighlightsMissingSelectionUntilChoiceAndAgainAfterClear",
        "ClayRequiredFieldStyleTests.DatePickerSupportsEmptyHighlightWithTechnicalReadOnlyInput"
    ],
    "stores": [
        "StoreEntryTests.EmptySearchKey",
        "StoreEntryTests.RepeatedStoreTypes",
        "StoreEntryTests.MixedSearchCommand",
        "StoreEntryTests.ParameterPriority",
        "StoreEntryTests.SearchScope",
        "StoreEntryTests.SeparateRoutes",
        "StoreEntryTests.DirectoryPage"
    ],
    "persons": [
        "PersonSearchFormTests.PickerItemsReturnsSingleObjectAfterFreshFilterCheck",
        "PersonSearchFormTests.ExternalFiltersAreDisabledInUI",
        "PersonSearchFormTests.StalePickerIdIsRejectedWithoutDelivery",
        "PersonSearchFormTests.SqlFailureAndEmptyResultAreDistinct",
        "PersonSearchFormTests.LatestGenerationWinsAndEnterIsSingleCommand",
        "PersonSearchFormTests.ResetPreservesRowsAndForcedConstraints"
    ],
    "users":["UsersSearchTests.MultiSelectReturnsRemainingEmployeesInOrderOnlyOnce"],
    "inventory":["EquipmentFormLayoutTests.MainFields_UseSharedLeftLabelsAndRequiredMarkers",
                 "TelLayoutTests.Fields_UseLegacyLabelPlacementAndRequiredMarkers"],
    "locations":["LocationSearchTests.ViewState_RoundTripsAnchorAndSelection"],
    "themes":["ThemeListTests.InitialCatalog"]
}
JS = """ClayDraftRam ClayEditorFocusScope ClayEditorScope ClayFieldChange ClayGridPrint
ClaySelectAdvancedSearch ClaySelectDraftText ClayTooltipViewport ClayTransientSensitiveInputs
ClayTreeKeyboard ClayTreePanel InventoryParentRefresh PhoneTemplateDraftStreams UsersPhotoCrop""".split()
PERSONS_JS = ["personsDossierPrint", "browser04Process", "browser04Runner"]


def read_trx(trx, expected):
    report=ET.parse(trx).getroot()
    tests={}
    for u in report.findall(".//{*}UnitTest"):
        m=u.find("{*}TestMethod")
        if m is not None:
            tests[u.get("id")]=m.get("className","").split(",")[0]+"."+m.get("name","")
    found=collections.Counter()
    results=report.findall(".//{*}UnitTestResult")
    for result in results:
        name=tests.get(result.get("testId"))
        check(name in expected and result.get("outcome")=="Passed", "Unexpected/nonpassing TRX case: "+str(name))
        found[name]+=1
    check(set(found)==set(expected) and found, "TRX missing: "+str(sorted(set(expected)-set(found))))
    for name in found:
        if name.endswith(("HeaderUsesLocationsTypography","SearchPageOwnsLayout","WindowTitleMatchesForm")):
            check(found[name]==2, "Expected two menu/title states: "+name)
        else:
            check(found[name]==1, "Duplicate case: "+name)
    print("DOTNET matched results",len(results),"methods",len(found))


def run(root, profile, dotnet, node_path=None):
    folder=inside(root,TEST)
    tests=[inside(folder,n+".test.mjs") for n in JS]
    if profile in ("persons", "all"):
        tests += [inside(folder,n+".test.mjs") for n in PERSONS_JS]
    check(all(t.is_file() for t in tests), "Incomplete JS suite in Controls.Tests")
    failures = 0
    for case in PROFILES:
        if profile in ("all", case):
            name="persons-search" if case=="persons" else case
            failures+=contract(root,json.loads(read(VALIDATION/(name+".json"))))
    if failures:
        return 1
    if node_path is None:
        node=shutil.which("node")
        check(node, "Node.js not found. Use run --node with a trusted absolute path.")
    else:
        check(node_path.is_absolute() and node_path.is_file() and os.access(node_path,os.X_OK),
              "Expected an absolute path to the Node.js executable")
        if os.name == "nt":
            check(node_path.suffix.lower()==".exe", "Use node.exe directly")
        node=str(node_path)
    print("NODE",node,"files",len(tests),flush=True)
    subprocess.run([node,"--test",*map(str,tests)],cwd=root,check=True)
    if not dotnet:
        print("Node finished. .NET not requested. No browser evidence.")
        return
    exe=shutil.which("dotnet")
    check(exe,".NET SDK not found")
    names=["Clayzor.Lib.Web.Controls.Tests."+key for module,keys in METHODS.items()
           if module in ("shared",profile) or profile=="all" for key in keys]
    project=folder/"Clayzor.Lib.Web.Controls.Tests.csproj"
    check(project.is_file(),"No test project")
    with tempfile.TemporaryDirectory(prefix="clay-ui-") as work:
        cmd=[exe,"test",str(project),"--no-restore","--filter","|".join("FullyQualifiedName="+key for key in names),
             "--logger","trx;LogFileName=ui.trx","--results-directory",work]
        subprocess.run(cmd,cwd=root,check=True)
        read_trx(Path(work)/"ui.trx",names)


def main(argv=None):
    if os.name=="nt":
        os.environ["NoDefaultCurrentDirectoryInExePath"]="1"
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path.cwd())
    commands=p.add_subparsers(dest="action",required=True)
    a=commands.add_parser("scan")
    a.add_argument("paths",nargs="+")
    a.add_argument("--changed",action="store_true",help="Pass Git repository roots separately")
    a.add_argument("--strict",action="store_true")
    for mode in ("contract","render","budget"):
        a=commands.add_parser(mode)
        a.add_argument("spec",type=Path)
        if mode=="render":
            a.add_argument("html",type=Path)
    a=commands.add_parser("run")
    a.add_argument("--node",type=Path,help="Trusted absolute Node.js executable path (no installation)")
    a.add_argument("--dotnet",action="store_true")
    a.add_argument("--profile",choices=["all","shared",*PROFILES],default="shared")
    opts=p.parse_args(argv)
    root=opts.root.resolve(strict=True)
    if opts.action=="scan":
        return scan(root,opts.paths,opts.changed,opts.strict)
    if opts.action=="run":
        return run(root,opts.profile,opts.dotnet,opts.node) or 0
    data=json.loads(read(opts.spec))
    if opts.action=="budget":
        return budget(data)
    if opts.action=="render":
        return render(read(opts.html),data)
    return contract(root,data)


if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,TypeError,KeyError,ET.ParseError,subprocess.CalledProcessError) as error:
        print("STOP",error,file=sys.stderr)
        sys.exit(2)
