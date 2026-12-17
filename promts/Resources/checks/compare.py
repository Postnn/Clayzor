"""Compare anonymized JSON observations by ID, preserving list order and types."""
import json, sys
from pathlib import Path
import xml.etree.ElementTree as ET

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key " + key)
        result[key] = value
    return result

def xmlnode(node):
    return [node.tag, dict(node.attrib), node.text or "",
            [[xmlnode(n), n.tail or ""] for n in node]]

def clean(value):
    if isinstance(value, dict):
        if set(value) == {"$xml"}:
            raw = value["$xml"]
            if not isinstance(raw, str) or len(raw)>2000000 or "<!" in raw:
                raise ValueError("Only small local XML samples without declarations or DTD")
            return {"$xml": xmlnode(ET.fromstring(raw))}
        return {k: clean(v) for k,v in value.items()}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return value

def read(path):
    data=json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                    parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
    if not isinstance(data,dict) or not data or any(not k.strip() or not isinstance(v,dict) or not v for k,v in data.items()):
        raise ValueError("Expected {case_id: nonempty observation object}")
    return clean(data)

def diffs(a,b,path):
    if type(a) is not type(b):
        yield path+" TYPE"
    elif isinstance(a,dict):
        for k in sorted(a.keys()|b.keys()):
            p=path+"/"+k
            if k not in a:
                yield p+" EXTRA"
            elif k not in b:
                yield p+" MISSING"
            else:
                yield from diffs(a[k],b[k],p)
    elif isinstance(a,list):
        if len(a)!=len(b):
            yield path+" LENGTH"
        for i,(x,y) in enumerate(zip(a,b)):
            yield from diffs(x,y,path+"/"+str(i))
    elif a!=b:
        yield path+" VALUE"

if __name__=="__main__":
    if len(sys.argv)!=3:
        sys.exit("python compare.py legacy.json clayzor.json")
    try:
        a,b=map(read,sys.argv[1:])
        mismatches=list(diffs(a,b,""))
        print("cases",len(a),len(b),"differences",len(mismatches))
        for p in mismatches:
            print(p)
        sys.exit(int(bool(mismatches)))
    except (ValueError,TypeError,ET.ParseError,OSError) as exc:
        print("Input error",type(exc).__name__)
        sys.exit(2)
