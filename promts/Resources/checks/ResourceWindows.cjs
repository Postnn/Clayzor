// Run with Node + Playwright against existing local instances. No submit of valid data.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');

const origin = 'http://localhost:5023/';
async function load(p, route) {
    await p.goto(origin + route, {waitUntil:'domcontentloaded'});
    await p.waitForTimeout(1100);
    assert.equal(await p.locator('.clay-error-bar').count(),0,route);
}
async function checkForm(browser, locale, timezoneId) {
    const context = await browser.newContext({locale, timezoneId, viewport:{width:1366,height:768}});
    try {
        const a = await context.newPage(), b = await context.newPage();
        a.setDefaultTimeout(5000);
        b.setDefaultTimeout(5000);
        await a.addInitScript(() => {
            window.indicators = [];
            new MutationObserver(() => {
                const el = document.querySelector('.resource-details [aria-label^="Загрузка"]');
                if (el) window.indicators.push(el.getAttribute("aria-label"));
            }).observe(document, {childList:true, subtree:true});
        });
        await load(a,'Resource.aspx?id=220&resourceRoot=1,2&clid=32');
        const name = a.locator('.resource-data textarea').first();
        const value = await name.inputValue();
        assert.ok(value.trim());
        assert.ok(await name.evaluate(el=>document.activeElement===el));
        const stamp = await a.locator('.clay-changed time').evaluate(el=>{
            const date=new Date(el.dateTime);
            return [el.innerText, [date.getHours(),date.getMinutes(),date.getSeconds()].map(x=>String(x).padStart(2,'0')).join(':')];
        });
        assert.ok(stamp[0].includes(stamp[1]));
        await load(b,'Resource.aspx?id=220&ResourceRoot=2,1&clid=44');
        await a.bringToFront();
        await name.fill("Локальная правка");
        await name.press("Enter");
        assert.equal(await name.inputValue(),"Локальная правка\n");
        assert.equal(await b.locator('.resource-data textarea').first().inputValue(),value);
        for (const reset of [false,true]) {
            await a.getByText('Отмена',{exact:true}).click();
            await a.locator('.clay-editor-cancel-dialog').getByText(reset ?
                'Отменить мои изменения и загрузить из БД' : 'Продолжить редактирование',{exact:true}).click();
            await a.waitForTimeout(700);
            assert.equal(await name.inputValue(),reset?value:'Локальная правка\n');
            assert.ok(await name.evaluate(el=>document.activeElement===el));
        }
        await a.locator('[aria-label="Показать в справочнике ресурсов"]').click();
        await a.waitForTimeout(900);
        const params = new URL(a.url()).searchParams;
        assert.equal(params.get("resourceRoot"), "1,2");
        assert.equal(params.get("clid"), "32");
        assert.equal(params.get("resID"), "220");
        const selected = a.locator('.clay-tree-node--selected > .clay-tree-node-row [data-clay-tree-caption]');
        assert.match(await selected.innerText(),/\(220\)/);
        await a.locator('[aria-label="Обновить дерево"]').click();
        await a.waitForTimeout(800);
        assert.equal(await name.inputValue(),value);
        assert.ok(await a.evaluate(()=>window.indicators.length>0));
        await load(b,'Resource.aspx?new=1&parentId=220&text=%D0%81%2B%26');
        assert.equal(await b.locator('.resource-data textarea').first().inputValue(),'Ё+&');
        assert.equal(await b.locator('[role=tab]').count(),1);
        assert.equal(await b.locator('.clay-select-input').first().inputValue(),value);
        await load(a,'Resource.aspx?id=11813');
        const original = await name.inputValue();
        const unit = page => page.locator('.resource-data .clay-select-input').last();
        const scale = page => page.locator('.resource-unit-line input');
        const originalUnit = await unit(a).inputValue();
        const originalScale = await scale(a).inputValue();
        assert.ok(originalUnit && Number(originalScale) > 0);
        await load(b,'Resource.aspx?copyID=11813&orgList=17');
        const copyName = b.locator('.resource-data textarea').first();
        assert.equal(await copyName.inputValue(),original);
        assert.equal(await unit(b).inputValue(),originalUnit);
        assert.equal(await scale(b).inputValue(),originalScale);
        assert.match(await b.locator('.resource-unit-line').innerText(),/Общая точность/);
        assert.equal(await b.locator('.resource-person-scale').count(),0);
        await copyName.fill('Только в копии');
        assert.equal(await name.inputValue(),original);
        await load(b,'Resource.aspx?parentId=11813');
        assert.deepEqual(await b.locator('.resource-data textarea').evaluateAll(nodes=>nodes.map(el=>el.value)),['','']);
        assert.equal(await b.locator('.resource-data .clay-select-input').first().inputValue(),original);
        assert.equal(await unit(b).inputValue(),originalUnit);
        assert.equal(await scale(b).inputValue(),originalScale);
        assert.equal(await b.locator('[role=tab]').count(),1);
        for (const query of ['id=220&resourceRoot=1','id=bad','id=2147483648','id=220&new=1','copyID=220&resourceRoot=220']) {
            await load(b,'Resource.aspx?'+query);
            assert.equal(await b.locator('.resource-data').count(),0,query);
            assert.ok(await b.locator('.mud-alert').count(),query);
        }
        console.log('OK',locale,timezoneId,'independent windows, local time, cancel, focus, roots, refresh, validation');
    } finally { await context.close(); }
}

async function checkExternal(browser) {
    const p = await browser.newPage();
    p.setDefaultTimeout(6000);
    await p.goto('http://localhost:5020/',{waitUntil:'domcontentloaded'});
    await p.waitForFunction(()=>!!window.claySelectAdvancedSearch);
    const cases=[
        ['Resource.aspx?id=220&resourceRoot=1,2','CompleteAsync',220],
        ['Resource.aspx?search=Ввод%2B1&resourceRoot=1,2','CancelAsync'],
        ['Search.aspx?resourceRoot=1,2&search=профили','CompleteAsync',220],
        ['Resource.aspx?id=220&resourceRoot=1','CancelAsync']
    ];
    for (const [n,[path,method,value]] of cases.entries()) {
        const pending = p.waitForEvent('popup');
        const id = String(n+1).padStart(32,'0');
        await p.evaluate(({url,id})=>{
            window.results=[];
            window.claySelectAdvancedSearch.open(url,id,{invokeMethodAsync:async(...a)=>window.results.push(a)});
        },{url:origin+path,id});
        const popup = await pending;
        popup.setDefaultTimeout(5000);
        await popup.waitForLoadState('domcontentloaded');
        await popup.waitForTimeout(900);
        if(n===0) await popup.locator('[aria-label="Показать в справочнике ресурсов"]').click();
        if(n===1){
            assert.equal(await popup.locator('textarea').first().inputValue(),'Ввод+1');
            await popup.getByText('Отмена',{exact:true}).click();
        }
        if(n===2) await popup.locator('.clay-tree-node-row').filter({hasText:'(220)'}).first().locator('[aria-label="Выбрать ресурс"]').click();
        if(n===3){
            assert.equal(await popup.locator('.resource-data').count(),0);
            await popup.close();
        }
        await p.waitForFunction(()=>window.results.length>0);
        assert.deepEqual(await p.evaluate(()=>window.results),[value?[method,id,value]:[method,id]]);
        await popup.waitForEvent('close',{timeout:2000}).catch(()=>assert.ok(popup.isClosed()));
    }
    console.log("OK Inventory JS, test receiver, create/cancel, card, tree, outside-root");
}
(async()=>{
    const browser=await chromium.launch({channel:'msedge', headless:true, args:['--auth-server-allowlist=localhost','--disable-gpu']});
    try {
        await checkForm(browser,'ru-RU','Europe/Moscow');
        await checkForm(browser,'en-US','Europe/London');
        if(process.argv.includes('--inventory')) await checkExternal(browser);
    } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
