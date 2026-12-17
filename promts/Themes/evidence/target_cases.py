"""Предложение для D07. Прогоняет синтетические данные, не решает вопрос доступа."""
import csv, json, sys, io
from pathlib import Path
base=Path(__file__).parent
doc=json.loads((base/'filter_cases.json').read_text(encoding='utf-8'))
rows={int(k):v for k,v in doc['rows_EmployeeCatalogTheme'].items()}
pairs=set(map(tuple,doc['pairs']))
def retain(i,t):
    _,catalog,theme=rows[i]
    return not (t and catalog and theme is None and (catalog,t) not in pairs)
def val(x):return '–' if x is None else str(x)
def ids(x):return ','.join(map(str,x)) or '–'
def output(name,table):
    buf=io.StringIO(newline='')
    csv.writer(buf,delimiter=';',lineterminator='\n').writerows(table)
    p=base/name
    if '--generate' in sys.argv:p.write_text(buf.getvalue(),encoding='utf-8-sig')
    else:assert p.read_text(encoding='utf-8-sig')==buf.getvalue(),name
table=[['U','C','T','Legacy','D07_candidate','Exclude','Review_global_NULL_NULL']]
delta=0
for r in doc['cases']:
    u,c,t,old=[r[k] for k in ('employee','catalog','theme','matchingRowIds')]
    new=[i for i in old if retain(i,t)]
    if (u,c,t)==(5,None,11):assert old==[1,4,5,6,9] and new==[1,4,6,9]
    if (u,c,t)==(None,9,11):assert old==[5] and new==[]
    if (u,c,t)==(5,9,12):assert new==old==[3,5]
    delta+=new!=old
    table.append([val(u),val(c),val(t),ids(old),ids(new),ids(sorted(set(old)-set(new))),ids([i for i in new if rows[i][1:]==[None,None]])])
output('filter_compare.csv',table)
assert len(table)==73
with (base/'routing.csv').open(encoding='utf-8-sig',newline='') as f: routes=list(csv.reader(f,delimiter=';'))
guard=[['U','C','T','Route','Guard']]
for u,c,t,action in routes[1:]:
    expected=('F08' if t=='ID' else 'Скрыто') if c!='ID' else ('T07 одна строка' if u=='ID' and t!='–' else 'F09')
    assert expected==action
    msg={'Скрыто':'Нет команды','F08':'Только открыть по теме','F09':'Только открыть по каталогу','T07 одна строка':'Проверить и подтвердить пару'}[action]
    if action.startswith('T07') and t=='0':msg='Явно подтвердить все темы каталога, включая будущие по D04'
    guard.append([u,c,t,action,msg])
assert len(guard)==19
output('routing_guards.csv',guard)
print('72 filter comparisons,',delta,'differences proposed for D07, 18 routing checks. No access decisions.')
