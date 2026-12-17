"""Read a local classic Web Forms project. Emit only static markers, never source text."""
from pathlib import Path
import sys,re,json
import xml.etree.ElementTree as ET
def read(p):
    data=p.read_bytes()
    if data.startswith((b"\xff\xfe",b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1251",errors="replace")
def scan(path):
    path=path.resolve(strict=True)
    root=path.parent
    project=ET.fromstring(read(path))
    entries={}
    for el in project.iter():
        kind=el.tag.split("}")[-1]
        if kind in {"ProjectReference","Content","Compile"} and "Include" in el.attrib:
            entries.setdefault(kind,[]).append(el.attrib["Include"].replace("\\","/"))
    report={"project":path.name,"references":entries.get("ProjectReference",[]),"pages":{},"markers":[]}
    rules={"query":r'Request(?:\.QueryString)?\s*\[\s*"(\w+)"',
           "case":r'^\s*case\s+"([\w.]+)"\s*:',
           "js-command":r"doSrvCmd(?:Async)?\(\s*'([\w.]+)'",
           "webmethod":r'\[WebMethod\b',
           "client":r'\b(ActiveXObject|showModalDialog|returnValue|document\.all|dialogArguments|onhelp)\b',
           "events":r'\b(V3EV_\w+|Page_Load|V3_Init|V3_ProcessClientCommand|V3_SaveState|V3_LoadState)\b',
           "state":r'\b(ChannelRead|ChannelWrite|ChannelClose|ViewState|Session|LongLiver)\b',
           "sql-marker":r'(?i)\b(SELECT|UPDATE|INSERT|DELETE|EXECUTE|EXEC)\s+'}
    for p in sorted(root.rglob("*")):
        rel=p.relative_to(root)
        if any(part.lower() in {".git","bin","obj","packages","node_modules"} for part in rel.parts):continue
        if not p.is_file() or p.is_symlink() or root not in p.resolve().parents:continue
        ext=p.suffix.lower()
        if ext not in {".aspx",".ascx",".asmx",".asax",".ashx",".master",".cs",".js"}:continue
        key=rel.as_posix()
        if ext not in {".cs",".js"}:
            report["pages"][key]={"content":key in entries.get("Content",[]),
                                   "compiled_cs":key+".cs" in entries.get("Compile",[])}
        for no,line in enumerate(read(p).splitlines(),1):
            if line.lstrip().startswith("//"):continue
            for kind,pattern in rules.items():
                for match in re.finditer(pattern,line):
                    report["markers"].append([key,no,kind,match.group(1) if match.lastindex else kind])
    return report
if __name__=="__main__":
    if len(sys.argv)!=2:sys.exit("python inventory.py path/to/web.csproj")
    sys.stdout.buffer.write((json.dumps(scan(Path(sys.argv[1])),indent=1,ensure_ascii=False)+"\n").encode("utf-8"))
