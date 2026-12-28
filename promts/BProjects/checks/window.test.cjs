const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
for (const mode of [1,2]) for(const busy of [true,false]) {
 test('V4 cancel '+mode+' busy='+busy,()=>{
  const script=fs.readFileSync('src/Kesco.App.Web.BProjects/wwwroot/bProjectWindow.js','utf8');
  let writes=0,closed=0;
  let window={opener:{},close(){closed++}};
  const document={set cookie(v){writes++}};
  vm.runInNewContext(script,{window,document,URLSearchParams,location:{href:'http://localhost/',search:'?return='+mode},navigator:busy?{locks:{request:(k,o,cb)=>cb(null)}}:{}});
  assert.equal(window.bProjectWindow.finish(''),false);
  assert.equal(window.bProjectWindow.finish(null),true);
  assert.equal(writes,0);assert.equal(closed,1);
 });
}