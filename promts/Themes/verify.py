"""Проверка комплекта. Python 3.9+. Без --release проверяется только структура и модель."""
import csv,sys,re,subprocess,itertools,json
from pathlib import Path
base=Path(__file__).resolve().parent
def read(name):
 with (base/name).open(encoding='utf-8-sig',newline='') as f:
  rows=list(csv.DictReader(f,delimiter=';'))
  assert rows and all(None not in row and None not in row.values() for row in rows),name
  return rows
assert __debug__, 'Запускайте без -O'
progress=read('Progress.csv')
checks=read('Checks.csv')
decisions=read('Decisions.csv')
interfaces=read('Interfaces.csv')
ids=[r['Task'] for r in progress]
assert len(ids)==len(set(ids))==22
assert {p.stem for p in (base/'tasks').glob('*.md')}==set(ids)
assert len(checks)==len({r['ID'] for r in checks})==144
assert len(decisions)==len({r['ID'] for r in decisions})==15
assert len(interfaces)==len({r['Вход'] for r in interfaces})==26
assert {r['Task'] for r in checks}==set(ids)
assert {r['Task'] for r in interfaces}<=set(ids)
assert sum(r['Вход'].lower().endswith('.aspx') for r in interfaces)==10
orch=next(base.glob('00_*.md')).read_text(encoding='utf-8')
for i,r in enumerate(progress):
 code=r['Task']
 assert int(r['Order'])==i+1 and f'(tasks/{code}.md)' in orch
 if r['Depends']: assert set(r['Depends'].split(','))<=set(ids[:i])
 s=(base/'tasks'/f'{code}.md').read_text(encoding='utf-8')
 for c in checks:
  if c['Task']==code: assert c['ID'] in s and c['Критерий'] in s,c['ID']
for f in base.rglob('*.md'):
 for u in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8')):
  if not u.startswith(('https://','http://','#')):
   assert (f.parent/u.split('#')[0]).is_file(),(f,u)
routes=read('evidence/routing.csv')
assert len(routes)==len(set(tuple(r.values())[:3] for r in routes))==18
assert len(json.loads((base/'evidence/filter_cases.json').read_text())['cases'])==72
subprocess.run([sys.executable,str(base/'evidence/filter_model.py')],check=True)
assert 'PASS 24 observations' in (base/'evidence/replay.txt').read_text(encoding='utf-8')
subprocess.run([sys.executable,str(base/'evidence/target_cases.py')],check=True)
for path in ('replay','replay_v2'):
 lines=(base/f'evidence/{path}.txt').read_text(encoding='utf-8').splitlines()
 assert len(lines)==25 and lines[-1].startswith('PASS 24 observations')
 assert all(s.startswith(f'{i} ') for i,s in enumerate(lines[:-1],1))
delta=read('evidence/Review2.csv')
assert len(delta)==len({(r['Registry'],r['Key']) for r in delta})==52
for kind,rs,key,n in [('Checks',checks,'ID',42),('Decisions',decisions,'ID',4),('Interfaces',interfaces,'Вход',6)]:
 added={r['Key'] for r in delta if r['Registry']==kind}
 assert len(added)==n and added<={r[key] for r in rs}
assert {r['Task'] for r in delta if r['Registry']=='Checks'}==set(ids)
for rs,allowed in [(progress,{'TODO','ACTIVE','IMPLEMENTED','BLOCKED','PASS'}),(checks,{'TODO','FAIL','BLOCKED','PASS'}),(decisions,{'OPEN','RESOLVED','BLOCKED'}),(interfaces,{'OPEN','BLOCKED','VERIFIED','RETIRED'})]:
 for r in rs:
  # Единственная выведенная форма и её проверка ключа процедуры. Реестр аудита сохраняется.
  if r['Status']=='EXCLUDED':
   assert (rs is progress and r['Task']=='F10' or rs is checks and
           (r['Task']=='F10' or r['ID']=='T03-05')) and r['Evidence'].strip(),r
   continue
  assert r['Status'] in allowed, r
  if r['Status'] in {'PASS','VERIFIED','RETIRED','RESOLVED'}: assert r['Evidence'].strip(),r
for r in progress:
 if r['Status']=='PASS':
  assert all(t['Status']=='PASS' for t in checks if t['Task']==r['Task']),r['Task']
print('OK package:' ,len(ids),'tasks,',len(checks),'criteria,',len(interfaces),'interfaces,',len(decisions),'decisions, 18 routes. No application tested.')
if '--release' in sys.argv:
 pending=[]
 for rows,label,allowed in [(progress,'Task',{'PASS'}),(checks,'ID',{'PASS'}),(decisions,'ID',{'RESOLVED'}),(interfaces,'Вход',{'VERIFIED','RETIRED'})]:
  for r in rows:
   if r['Status']=='EXCLUDED':continue
   if (r['Status'] not in allowed or not r['Evidence'].strip() or
       ('Решение' in r and not r['Решение'].strip()) or ('Откат' in r and not r['Откат'].strip())):
    pending.append(r[label])
 if pending:sys.exit('NOT READY: '+str(len(pending))+' open rows. First: '+', '.join(pending[:12]))
 print('Records complete. Verify evidence manually before switching.')
