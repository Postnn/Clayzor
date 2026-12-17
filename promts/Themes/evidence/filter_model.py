"""Модель только отбора filter.aspx.cs L295–365 после JOIN. Не вычисляет полномочия.
None в фильтре означает отсутствие фильтра. None в строке означает SQL NULL.
"""
import json,itertools
from pathlib import Path
base=Path(__file__).parent
# Синтетические ключи. Для наглядности тема 11 входит не во все каталоги потомка.
parents={11:None,12:11,13:11,21:None}
pairs={(7,11),(7,12),(7,13),(9,12),(9,21)}
rows={1:(5,7,11),2:(5,7,12),3:(5,None,12),4:(5,7,None),5:(5,9,None),
      6:(5,None,11),7:(5,9,21),8:(6,9,12),9:(5,None,None),10:(5,7,13)}
def matches(row,emp,cat,th):
    u,c,t=row
    if emp is cat is th is None: return False
    if emp is not None and u!=emp:return False
    if cat is not None and not (c==cat or (c is None and (cat==0 or (cat,t) in pairs))):return False
    if th is None:return True
    if th==0:return t is None
    if t is None:return True
    ancestors=set()
    i=th
    while i is not None:
        assert i not in ancestors
        ancestors.add(i)
        i=parents[i]
    return t in ancestors and (c is None or (c,th) in pairs)
def predict(*args):
    return [k for k,v in rows.items() if matches(v,*args)]
assert predict(None,None,None)==[]
assert predict(5,None,12)==[1,2,3,4,5,6,9]
assert predict(5,9,12)==[3,5]
assert predict(None,0,0)==[9]
assert predict(5,7,0)==[4]
assert predict(5,7,12)==[1,2,3,4,6]
assert predict(None,9,11)==[5]
assert predict(5,0,12)==[3,6,9]
cases=[dict(employee=e,catalog=c,theme=t,matchingRowIds=predict(e,c,t))
       for e,c,t in itertools.product([None,5,6],[None,0,7,9],[None,0,11,12,13,21])]
doc={'parents':parents,'pairs':sorted(pairs),'rows_EmployeeCatalogTheme':rows,'cases':cases}
s=json.dumps(doc,ensure_ascii=False,indent=2)+'\n'
if __name__=='__main__':
    import sys
    if '--generate' in sys.argv:(base/'filter_cases.json').write_text(s,encoding='utf-8')
    else:assert (base/'filter_cases.json').read_text(encoding='utf-8')==s
    print(len(cases),'synthetic filter cases, 8 anchored examples, model only')
