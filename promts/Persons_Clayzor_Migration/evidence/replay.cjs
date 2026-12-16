// Node.js 18+. Работает с исходниками из зафиксированной ревизии без IIS, сети и БД.
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path');
const crypto = require('node:crypto'), assert = require('node:assert/strict');
const root = process.argv[2];
if (!root) throw Error('node evidence/replay.cjs <корень репозитория Persons>');
const files = [
  [
    "Kesco.Persons.Web/STYLES/Scripts/Kesco.SetActualContactWindow.js",
    "51a3f6b17a2f8a70311c766937d2e27f22506198"
  ],
  [
    "Kesco.Persons.Web/Views/Dossier/Index.cshtml",
    "2f1b07d948e683d02899b5d80bf1bcc28277c221"
  ],
  [
    "Kesco.Persons.Web/Views/Natural/Index.cshtml",
    "4402469369900c100ce7a768068ceb7b679ccb71"
  ],
  [
    "Kesco.Persons.Web/Views/Search/Index.cshtml",
    "a503efb166ce675840d168a935379b9c8bf5eb20"
  ]
];
const src = files.map(([f,sha]) => {
  const b = fs.readFileSync(path.join(root,f));
  const candidates = [b, Buffer.from(b.toString().replace(/\r\n/g,'\n')),Buffer.from(b.toString().replace(/\r?\n/g,'\r\n'))];
  if (!candidates.some(v => crypto.createHash('sha1').update('blob '+v.length+'\0').update(v).digest('hex')===sha))
    throw Error('Несовпадение Git blob. Сверьте код до повторной проверки '+f);
  return (a,b) => candidates[1].toString().split('\n').slice(a-1,b).join('\n');
});
const [actual,dossier,natural,search]=src;
let n=0;
function test(id,code,expected) {
  const result=vm.runInNewContext(code,{}, {timeout:1000,contextCodeGeneration:{strings:false,wasm:false}});
  const observed=JSON.stringify(result);
  assert.equal(observed,JSON.stringify(expected),id);
  n++; console.log(id,observed);
}
const mask=search(84,91);
test('JS01 normal',mask+'\njoinIntArray(["1","2","4"])',7);
test('JS02 duplicate',mask+'\njoinIntArray(["1","1"])',2);
const names=natural(1048,1068);
test('JS03 RU',names+'\ngetSecondNames("Анна","Ивановна",false)',["Анна Ивановна","А. И."]);
test('JS04 LAT',names+'\ngetSecondNames("Anna","Ivanovna",true)',["Anna Ivanovna","A. I.","Anna I."]);
test('JS05 middle',names+'\ngetSecondNames("","Ивановна",false)',[]);
test('JS06 cache','var sectionID=7,usePreloaded=true,ViewModel={SectionContent:{S7:"old"}};\n'+dossier(381,384)+'\n}\n[deferred,Object.keys(ViewModel.SectionContent)]',["old",["S7"]]);
test('JS07 events','var events=[],refreshedSectionId=7,ViewModel={dispatchModelCommand(k){events.push(k);return new Promise(()=>{});}},ContactActualWIndow={cancel(){events.push("close")}},refreshSection=i=>events.push("refresh "+i);\n'+actual(85,89)+'\nthis.ok(); events',["SaveActualContact","refresh 7","close"]);
process.env.TZ='UTC';
function dateProbe(id,now,input,expected) {
  const pre='const Native=Date;this.Date=class extends Native {constructor(){super("2026-01-'+now+'T12:00:00Z")} toLocaleDateString(){return this.toISOString().slice(0,10)}}; const model={filterSettings:{PersonValidAt:{Value:()=>"'+input+'"}}};';
  test(id,pre+'\n(function(){\n'+search(358,392)+'\n}).call(model)',expected);
}
dateProbe('JS08 regular','15','2026-01-15','2026-01-15');
dateProbe('JS09 overflow','31','2026-01-15','2026-02-15');
dateProbe('JS10 invalid','15','31.02.2026','2026-03-03');
console.log('Совпало с поведением извлечённых фрагментов:',n,'Известные дефекты воспроизведены. Это не критерий успеха Clayzor.');
