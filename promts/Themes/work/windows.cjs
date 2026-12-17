// Проверка локальных окон Themes в Edge. Фиксированный шаблон исключает запись настроек.
const {chromium}=require("playwright");
(async()=>{
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--auth-server-allowlist=localhost']});
try {
const p=await browser.newPage();
p.setDefaultTimeout(5000);
{
const assert=require("node:assert/strict");for(const mode of [2,3,4]){
await p.goto('http://localhost:5025/Search?ThemeTreeTemplate=&return='+mode);let first=p.locator('[role=treeitem][aria-expanded=false]').first();await first.waitFor();let id=await first.getAttribute('data-clay-tree-node');let branch=p.locator('[data-clay-tree-node="'+id+'"]');await branch.locator('> .clay-tree-node-row .clay-tree-node-toggle').click();await p.waitForTimeout(300);const c=branch.getByRole('checkbox');await c.first().click();await c.nth(1).click();await p.waitForTimeout(300);console.log(mode,id,await c.first().getAttribute('aria-checked'),await c.nth(1).getAttribute('aria-checked'),await p.getByText('ОК',{exact:true}).count());assert.equal(await c.first().getAttribute('aria-checked'),mode==3?'true':'false');assert.equal(await c.nth(1).getAttribute('aria-checked'),'true');assert.equal(await p.getByText('ОК',{exact:true}).count(),mode==2?1:0)}
}
{
const assert=require("node:assert/strict");await p.goto('http://localhost:5025/Search');await p.evaluate(()=>{window.received=[];window.addEventListener('message',e=>{if(e.data.type!=='clay-select-return')return;window.received.push(e.data.value);if(e.data.receipt)e.source.postMessage({...e.data,type:'clay-select-ack',decision:'Accepted'},e.origin)})});
for(const mode of [1,2,3,4]){let [tab]=await Promise.all([p.waitForEvent('popup'),p.evaluate(mode=>window.open('/Search?return='+(mode===1?1:2)+'&ThemeTreeTemplate=&returnAck=1&requestId=12345678123456781234567812345678&returnOrigin=http://localhost:5025')&&true,mode)]);tab.setDefaultTimeout(4000);await tab.locator('[data-clay-tree-caption]').first().waitFor();let id=Number(await tab.locator('[role=treeitem]').first().getAttribute('data-clay-tree-node'));if(mode===1)await tab.locator('[aria-label="Выбрать тему"]').first().click();else if(mode===4)await tab.getByText('Отмена',{exact:true}).click();else{if(mode===2){await tab.getByRole('checkbox').first().click();await tab.waitForTimeout(300)}await tab.getByText('ОК',{exact:true}).click()}await tab.waitForTimeout(450).catch(()=>{});await p.waitForTimeout(300);const results=await p.evaluate(()=>window.received);console.log(mode,id,results,tab.isClosed());assert.equal(results.length,Math.min(mode,3));if(mode<4)assert.deepEqual(results.at(-1),mode==1?id:mode==2?[id]:[]);if(!tab.isClosed())await tab.close()}
}
{
const assert=require("node:assert/strict");await p.goto('http://localhost:5025/Search');await p.evaluate(()=>{window.msg=[];window.addEventListener('message',e=>{if(e.data.type==='clay-select-return')msg.push(e)});window.answer=(n,decision)=>msg[n].source.postMessage({...msg[n].data,type:'clay-select-ack',decision},msg[n].origin)});
const [tab]=await Promise.all([p.waitForEvent('popup'),p.evaluate(()=>!!window.open('/Search?return=2&ThemeTreeTemplate=&returnAck=1&requestId=12345678123456781234567812345678&returnOrigin=http://localhost:5025'))]);const cb=tab.getByRole('checkbox');const ok=tab.getByText('ОК',{exact:true});await cb.first().click();await ok.click();await p.waitForFunction(()=>msg.length==1);await tab.waitForTimeout(15700);await ok.click();await p.waitForFunction(()=>msg.length==2);await p.evaluate(()=>answer(0,'Accepted'));await p.waitForTimeout(200);assert.ok(!tab.isClosed());await p.evaluate(()=>answer(1,'Rejected'));await cb.nth(1).click();await ok.click();await p.waitForFunction(()=>msg.length==3);console.log(await p.evaluate(()=>msg.map(x=>[x.data.revision,x.data.value])),await p.evaluate(()=>msg[0].data.receipt!==msg[1].data.receipt));await p.evaluate(()=>answer(2,'Accepted'));await p.waitForTimeout(400);assert.ok(tab.isClosed())
}
}finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
