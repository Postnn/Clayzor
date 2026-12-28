import { spawn, spawnSync } from 'node:child_process';
import { mkdtemp, readFile, writeFile, mkdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const chrome = process.env.CLAYZOR_BROWSER || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const address = process.argv[2];
const name = process.argv[3];
const scenarioPath = process.argv[4];
const token = process.env.CLAYZOR_ISOLATION_TOKEN;
if (!address || !name || !scenarioPath) throw new Error('Использование: browser04-r2.mjs <url> <name> <scenario.json>');
if (!token) throw new Error('CLAYZOR_ISOLATION_TOKEN не задан: сценарий остановлен до запуска Chrome.');
const output = process.env.CLAYZOR_BROWSER_OUTPUT || join(tmpdir(), 'clayzor-persons-browser04-r2');
await mkdir(output, { recursive: true });
const origin = new URL(address).origin;
function validateIsolation(manifest, completed = false) {
  if (manifest.isolated !== true || manifest.requiredTransports !== true ||
      manifest.transport !== 'Browser04GuardedConnection(ScriptedConnection)' ||
      manifest.recipientPolicy !== 'loopback-only' ||
      manifest.serverSettings !== 'in-memory' || !Array.isArray(manifest.backgroundOperations) ||
      manifest.backgroundOperations.length !== 10 || manifest.transportTypes?.length !== 1 ||
      manifest.transportTypes[0] !== 'Browser04GuardedConnection' ||
      !Number.isInteger(manifest.openConnectionsAtSeal) || manifest.openConnectionsAtSeal < 0 ||
      !Number.isInteger(manifest.forcedConnectionCloses) || manifest.forcedConnectionCloses < 0 ||
      manifest.loggingProviders?.length !== 1 || manifest.loggingProviders[0] !== 'ConsoleLoggerProvider' ||
      !Number.isInteger(manifest.connectionAttempts) || manifest.connectionAttempts < 0 ||
      !Number.isInteger(manifest.openConnections) || manifest.openConnections !== 0 ||
      !Number.isInteger(manifest.preferenceLoads) || !Number.isInteger(manifest.preferenceSaves) ||
      manifest.unknownCommands.length !== 0 || manifest.blockedTransports.length !== 0 ||
      Object.hasOwn(manifest, 'realSqlConnections') || Object.hasOwn(manifest, 'realRecipientCalls') ||
      (completed && (manifest.connectionAttempts < 1 || manifest.postflightCompleted !== true))) {
    throw new Error(`Изоляция не доказана: ${JSON.stringify(manifest)}`);
  }
}
const preflightResponse = await fetch(`${origin}/__browser04/isolation?token=${encodeURIComponent(token)}`);
if (!preflightResponse.ok) throw new Error(`Серверный preflight изоляции отклонён: HTTP ${preflightResponse.status}.`);
const preflight = await preflightResponse.json();
validateIsolation(preflight);
let finalIsolation;
let snapshot;

const profile = await mkdtemp(join(tmpdir(), 'clayzor-browser04-r2-profile-'));
const runState = { steps: [], responses: [], exceptions: [], networkFailures: [] };
let browser;
let socket;
let scenarioError;
const deadline = Date.now() + 30000;
try {
  browser = spawn(chrome, [
    '--headless=new', '--no-first-run', '--disable-background-networking', '--disable-gpu',
    '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0',
    `--user-data-dir=${profile}`, 'about:blank'
  ], { stdio: 'ignore' });
  let port = 0;
  while (!port) {
    if (Date.now() > deadline) throw new Error('Chrome DevTools timeout');
    try {
      const text = await readFile(join(profile, 'DevToolsActivePort'), 'utf8');
      port = Number(text.split(/\r?\n/)[0]);
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
    }
    if (!port) await new Promise(resolve => setTimeout(resolve, 50));
  }
  let pages;
  do {
    pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
    if (!pages.some(page => page.type === 'page')) await new Promise(resolve => setTimeout(resolve, 50));
  } while (!pages.some(page => page.type === 'page'));
  if (Date.now() > deadline) throw new Error('Chrome page target timeout');
  socket = new WebSocket(pages.find(item => item.type === 'page').webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true });
    socket.addEventListener('error', reject, { once: true });
  });
  let nextId = 0;
  const pending = new Map();
  const events = new Map();
  const responses = runState.responses;
  const exceptions = runState.exceptions;
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.method === 'Network.responseReceived') responses.push({
      url: message.params.response.url, status: message.params.response.status, mime: message.params.response.mimeType
    });
    if (message.method === 'Network.loadingFailed') runState.networkFailures.push(message.params);
    if (message.method === 'Runtime.exceptionThrown') exceptions.push(message.params.exceptionDetails);
    if (message.method === 'Log.entryAdded') exceptions.push(message.params.entry);
    if (message.id) {
      const waiter = pending.get(message.id);
      if (!waiter) return;
      pending.delete(message.id);
      if (message.error) waiter.reject(new Error(JSON.stringify(message.error)));
      else waiter.resolve(message.result);
      return;
    }
    const waiter = events.get(message.method);
    if (waiter) {
      events.delete(message.method);
      waiter.resolve(message.params);
    }
  });
  function send(method, params = {}) {
    const id = ++nextId;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        pending.delete(id);
        reject(new Error(`CDP timeout: ${method}`));
      }, 30000);
      pending.set(id, {
        resolve: value => { clearTimeout(timer); resolve(value); },
        reject: error => { clearTimeout(timer); reject(error); }
      });
      socket.send(JSON.stringify({ id, method, params }));
    });
  }
  function waitEvent(method) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Event timeout: ${method}`)), 30000);
      events.set(method, { resolve: value => { clearTimeout(timer); resolve(value); }, reject });
    });
  }
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Network.enable');
  await send('Log.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `
    window.__nativePrintCalls = 0;
    window.__nativePrintArguments = [];
    window.__afterprintListeners = new Set();
    window.__failNativePrint = false;
    const browser04AddEventListener = window.addEventListener.bind(window);
    const browser04RemoveEventListener = window.removeEventListener.bind(window);
    window.addEventListener = (name, callback, options) => {
      if (name === 'afterprint') window.__afterprintListeners.add(callback);
      return browser04AddEventListener(name, callback, options);
    };
    window.removeEventListener = (name, callback, options) => {
      if (name === 'afterprint') window.__afterprintListeners.delete(callback);
      return browser04RemoveEventListener(name, callback, options);
    };
    window.print = (...args) => {
      window.__nativePrintCalls++;
      window.__nativePrintArguments = args;
      if (window.__failNativePrint) {
        window.__failNativePrint = false;
        throw new Error('Синтетический сбой native print');
      }
      return true;
    };
    window.__clipRect = el => {
      const intersect = (a,b) => ({left:Math.max(a.left,b.left),right:Math.min(a.right,b.right),
        top:Math.max(a.top,b.top),bottom:Math.min(a.bottom,b.bottom)});
      let r = el.getClientRects()[0] || el.getBoundingClientRect();
      for (let p = el.parentElement; p; p = p.parentElement) {
        const s = getComputedStyle(p);
        if (s.overflowY !== 'visible' || s.overflowX !== 'visible') r = intersect(r, p.getBoundingClientRect());
      }
      return intersect(r, {left:0,top:0,right:innerWidth,bottom:innerHeight});
    };
    window.__visibleHit = el => {
      const r = window.__clipRect(el);
      if (r.right <= r.left || r.bottom <= r.top) return false;
      const hit = document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2);
      return !!(hit && (hit === el || el.contains(hit)));
    };
    window.__actualOverlap = (a,b) => {
      const x = window.__clipRect(a), y = window.__clipRect(b);
      const left = Math.max(x.left,y.left), right = Math.min(x.right,y.right);
      const top = Math.max(x.top,y.top), bottom = Math.min(x.bottom,y.bottom);
      return right > left && bottom > top;
    };
  ` });
  const browserVersion = await send('Browser.getVersion');
  if (!browserVersion.product.includes('Chrome')) throw new Error(`Ожидался Google Chrome: ${browserVersion.product}`);
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const loaded = waitEvent('Page.loadEventFired');
  await send('Page.navigate', { url: address });
  await loaded;
  async function evaluate(expression) {
    const result = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
    return result.result.value;
  }
  async function capture(file) {
    const screenshot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    const image = join(output, `${file}.png`);
    await writeFile(image, Buffer.from(screenshot.data, 'base64'));
    return image;
  }
  async function click(selector) {
    const point = await evaluate(`(() => {
      const element = document.querySelector(${JSON.stringify(selector)});
      if (!element) return null;
      const rect = element.getClientRects()[0] || element.getBoundingClientRect();
      const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
      return { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2,
        disabled: element.disabled || element.getAttribute('aria-disabled') === 'true',
        hit: hit ? (hit === element || element.contains(hit)) : false };
    })()`);
    if (!point) throw new Error(`Элемент не найден: ${selector}`);
    if (!point.hit) throw new Error(`Элемент перекрыт или находится вне видимой области: ${selector}`);
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: point.x, y: point.y });
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: point.x, y: point.y, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: point.x, y: point.y, button: 'left', clickCount: 1 });
    return point;
  }
  async function key(keyName, legacy = false) {
    const codes = { Tab: 9, Enter: 13, Escape: 27, Backspace: 8, Space: 32,
      ArrowDown: 40, ArrowUp: 38, ArrowLeft: 37, ArrowRight: 39, Home: 36, End: 35 };
    const code = codes[keyName] || keyName.toUpperCase().charCodeAt(0);
    const down = { type: legacy || keyName === 'Enter' || keyName === 'Space' ? 'keyDown' : 'rawKeyDown',
      key: keyName, code: keyName, windowsVirtualKeyCode: code, nativeVirtualKeyCode: code };
    if (!legacy && keyName === 'Enter') { down.text = '\r'; down.unmodifiedText = '\r'; }
    if (!legacy && keyName === 'Space') { down.key = ' '; down.text = ' '; down.unmodifiedText = ' '; }
    await send('Input.dispatchKeyEvent', down);
    await new Promise(resolve => setTimeout(resolve, 50));
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: down.key, code: keyName,
      windowsVirtualKeyCode: code, nativeVirtualKeyCode: code });
  }
  async function fill(selector, text) {
    await click(selector);
    await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'a', code: 'KeyA',
      windowsVirtualKeyCode: 65, nativeVirtualKeyCode: 65, modifiers: 2 });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'a', code: 'KeyA',
      windowsVirtualKeyCode: 65, nativeVirtualKeyCode: 65, modifiers: 2 });
    if (text) await send('Input.insertText', { text });
    else await key('Backspace');
  }
  async function waitNewPage(previousUrl, expected = '') {
    const start = Date.now();
    while (Date.now() - start < 15000) {
      const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const matches = targets.filter(item => item.type === 'page' && item.url !== previousUrl &&
        item.url !== 'about:blank' && item.url.length > 0 && item.url.includes(expected) &&
        new URL(item.url).origin === origin);
      if (matches.length > 1) throw new Error(`Открыто несколько подходящих вкладок: ${matches.length}`);
      if (matches.length === 1) return { url: matches[0].url, id: matches[0].id };
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    throw new Error('Новая вкладка не открыта');
  }
  const steps = runState.steps;
  const scenario = JSON.parse(await readFile(scenarioPath, 'utf8'));
  for (let index = 0; index < scenario.length; index++) {
    const step = scenario[index];
    try {
      if (step.wait) {
        const expression = `new Promise(resolve => {
          const start = Date.now();
          const timer = setInterval(() => {
            if (${step.wait}) { clearInterval(timer); resolve(true); }
            if (Date.now() - start > ${step.timeout || 15000}) { clearInterval(timer); resolve(false); }
          }, 50);
        })`;
        if (!await evaluate(expression)) throw new Error(`Ожидание не выполнено: ${step.wait}`);
      } else if (step.click) await click(step.click);
      else if (step.clickText || step.clickContains) {
        const marker = `data-browser04-r2-click-${index}`;
        const wanted = step.clickText || step.clickContains;
        const match = step.clickText ? `x.innerText.trim() === ${JSON.stringify(wanted)}` :
          `x.innerText.includes(${JSON.stringify(wanted)})`;
        const found = await evaluate(`(() => {
          const element = Array.from(document.querySelectorAll('button,a,[role="option"],.mud-list-item')).find(x => ${match});
          if (!element) return false;
          element.setAttribute(${JSON.stringify(marker)}, 'true');
          return true;
        })()`);
        if (!found) throw new Error(`Команда не найдена: ${wanted}`);
        await click(`[${marker}]`);
      } else if (step.fill) await fill(step.fill, step.text || '');
      else if (step.wheel) {
        const point = await evaluate(`(() => { const element=document.querySelector(${JSON.stringify(step.wheel.selector)});
          if(!element)return null; const rect=element.getBoundingClientRect();
          return {x:rect.left+rect.width/2,y:rect.top+rect.height/2}; })()`);
        if (!point) throw new Error(`Область прокрутки не найдена: ${step.wheel.selector}`);
        await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: point.x, y: point.y });
        await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: point.x, y: point.y,
          deltaX: 0, deltaY: step.wheel.deltaY });
      }
      else if (step.matrix) {
        for (const width of step.matrix) {
          await send('Emulation.setDeviceMetricsOverride', {
            width, height: width >= 1920 ? 1080 : 800, deviceScaleFactor: 1, mobile: width <= 650
          });
          await evaluate(`new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))`);
          await evaluate(`new Promise(resolve=>setTimeout(()=>resolve(true),500))`);
          const metrics = await evaluate(`(() => {
            const filters = document.querySelector('.persons-search-filters-scroll');
            if (filters) filters.scrollTop = filters.scrollHeight;
            const pane = document.querySelector('.clay-tree-panel-pane');
            const details = document.querySelector('.clay-tree-panel-details');
            const last = document.querySelector('.clay-filter-reset');
            const first = document.querySelector('#persons-search-grid tbody a');
            return { width: innerWidth, documentWidth: document.documentElement.scrollWidth,
              overlap: window.__actualOverlap(last, details), lastVisible: window.__visibleHit(last),
              firstVisible: first ? window.__visibleHit(first) : null,
              paneBottom: pane.getBoundingClientRect().bottom, detailsTop: details.getBoundingClientRect().top };
          })()`);
          if (metrics.documentWidth !== width || metrics.overlap || !metrics.lastVisible || metrics.firstVisible === false)
            throw new Error(`Матрица ${width}: ${JSON.stringify(metrics)}`);
          let firstClicked = false;
          if (await evaluate(`!!document.querySelector('#persons-search-grid tbody a')`)) {
            await click('#persons-search-grid tbody a');
            firstClicked = true;
          }
          await click('.clay-filter-reset');
          const stableRows = await evaluate(`new Promise(resolve=>{
            const start=Date.now();
            const timer=setInterval(()=>{
              if(document.querySelectorAll('#persons-search-grid tbody tr').length===30){clearInterval(timer);resolve(true);}
              if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
            },50);
          })`);
          if (!stableRows) throw new Error(`Выдача не стабилизировалась после фильтра на ${width}`);
          steps.push({ matrix: width, metrics, firstClicked, result: 'PASS' });
        }
      }
      else if (step.key) await key(step.key, step.legacy === true);
      else if (step.focus) {
        const focused = await evaluate(`(() => { const x = document.querySelector(${JSON.stringify(step.focus)});
          if (!x) return false; x.focus(); return document.activeElement === x; })()`);
        if (!focused) throw new Error(`Фокус не установлен: ${step.focus}`);
      } else if (step.assert) {
        const value = await evaluate(step.assert);
        if (!value) throw new Error(`Проверка не пройдена: ${step.assert}`);
      } else if (step.afterprint) await evaluate(`window.dispatchEvent(new Event('afterprint'))`);
      else if (step.media) await send('Emulation.setEmulatedMedia', { media: step.media });
      else if (step.viewport) await send('Emulation.setDeviceMetricsOverride', {
        width: step.viewport.width, height: step.viewport.height, deviceScaleFactor: 1, mobile: step.viewport.width <= 650
      });
      else if (step.navigate) {
        const loadedStep = waitEvent('Page.loadEventFired');
        await send('Page.navigate', { url: new URL(step.navigate, address).href });
        await loadedStep;
      } else if (step.preferences) {
        const query = new URLSearchParams({ token, ...step.preferences });
        const response = await fetch(`${origin}/__browser04/preferences?${query}`);
        if (!response.ok) throw new Error(`Не удалось задать фикстуру оформления: HTTP ${response.status}`);
      } else if (step.eval) steps.push({ eval: step.eval, value: await evaluate(step.eval) });
      else if (step.expectPage) steps.push({ expectPage: await waitNewPage(address, step.expectPage === true ? '' : step.expectPage) });
      else if (step.closePage) {
        const opened = steps.findLast(item => item.expectPage)?.expectPage;
        if (!opened) throw new Error('Нет вкладки для закрытия');
        const response = await fetch(`http://127.0.0.1:${port}/json/close/${opened.id}`);
        if (!response.ok) throw new Error(`Не удалось закрыть вкладку: HTTP ${response.status}`);
        for (let attempt = 0; attempt < 100; attempt++) {
          const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
          if (!targets.some(item => item.id === opened.id)) break;
          if (attempt === 99) throw new Error('Вкладка не закрылась');
          await new Promise(resolve => setTimeout(resolve, 50));
        }
      }
      else if (step.pdf) {
        const pdf = await send('Page.printToPDF', {
          printBackground: step.printBackground !== false, paperWidth: 8.27, paperHeight: 11.69,
          marginTop: 0.4, marginBottom: 0.4, marginLeft: 0.4, marginRight: 0.4
        });
        const file = join(output, `${name}-${index + 1}-${step.pdf}.pdf`);
        await writeFile(file, Buffer.from(pdf.data, 'base64'));
        const extracted = spawnSync('pdftotext', ['-layout', file, '-'], { encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
        if (extracted.status !== 0) throw new Error(`pdftotext: ${extracted.stderr}`);
        const pages = extracted.stdout.split('\f');
        while (pages.length && pages.at(-1).trim() === '') pages.pop();
        const texts = pages.map(text => text.trim());
        if (step.expect) {
          if (step.expect.pages !== undefined && pages.length !== step.expect.pages)
            throw new Error(`PDF: страниц ${pages.length}, ожидалось ${step.expect.pages}`);
          if (step.expect.minPages !== undefined && pages.length < step.expect.minPages)
            throw new Error(`PDF: страниц ${pages.length}, минимум ${step.expect.minPages}`);
          if (step.expect.a4) {
            const raw = await readFile(file);
            const source = raw.toString('latin1');
            const boxes = [...source.matchAll(/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]/g)];
            if (!boxes.length || boxes.some(match => {
              const width = Number(match[1]), height = Number(match[2]);
              const portrait = Math.abs(width - 595.92) > 2 || Math.abs(height - 841.92) > 2;
              const landscape = Math.abs(width - 841.92) > 2 || Math.abs(height - 595.92) > 2;
              return portrait && landscape;
            })) throw new Error('PDF: MediaBox не соответствует A4');

          }
          for (const [number, text] of texts.entries()) {
            if (!text) throw new Error(`PDF: пустой лист ${number + 1}`);
          }
          if (step.expect.allRows) {
            const { prefix, from, to } = step.expect.allRows;
            for (let index = from; index <= to; index++) {
              const marker = `${prefix}${String(index).padStart(3, '0')}`;
              if (!texts.some(text => text.includes(marker))) throw new Error(`PDF: отсутствует строка ${marker}`);
            }
          }
          const all = texts.join('\n');
          for (const wanted of step.expect.contains || [])
            if (!all.includes(wanted)) throw new Error(`PDF: отсутствует текст ${wanted}`);
          for (const forbidden of step.expect.forbidden || [])
            if (all.includes(forbidden)) throw new Error(`PDF: содержит скрытую команду ${forbidden}`);
          if (step.expect.first && !texts[0].includes(step.expect.first))
            throw new Error(`PDF: на первом листе нет ${step.expect.first}`);
          if (step.expect.last && !texts.at(-1).includes(step.expect.last))
            throw new Error(`PDF: на последнем листе нет ${step.expect.last}`);
        }
        steps.push({ pdf: file, pages: texts.map((text, page) => ({ page: page + 1, length: text.length })) });
      }
      if (step.shot) steps.push({ shot: await capture(`${name}-${index + 1}-${step.shot}`) });
      steps.push({ step: index + 1, action: Object.keys(step)[0], result: 'PASS' });
    } catch (error) {
      steps.push({ step: index + 1, action: Object.keys(step)[0], result: 'FAIL', error: String(error) });
      steps.push({ failureScreenshot: await capture(`${name}-${index + 1}-fail`) });
      steps.push({ diagnostic: await evaluate(`({text:document.body.innerText,scripts:Array.from(document.scripts).map(x=>x.src),blazorError:document.querySelector('#blazor-error-ui')?.innerText||null})`) });
      throw error;
    }
  }
  const pageErrors = await evaluate(`({blazor:!!document.querySelector('#blazor-error-ui') && getComputedStyle(document.querySelector('#blazor-error-ui')).display!=='none'})`);
  const navigationDisconnects = runState.exceptions.filter(item =>
    JSON.stringify(item).includes("Cannot send data if the connection is not in the 'Connected' State."));
  const unexpectedExceptions = runState.exceptions.filter(item =>
    !JSON.stringify(item).includes("Cannot send data if the connection is not in the 'Connected' State."));
  if (pageErrors.blazor || unexpectedExceptions.length || runState.networkFailures.length ||
      responses.some(item => item.status >= 400) || responses.some(item => new URL(item.url).origin !== origin))
    throw new Error(`Ошибки страницы/сети: ${JSON.stringify({ pageErrors, exceptions: unexpectedExceptions, failures: runState.networkFailures, responses })}`);
  runState.navigationDisconnects = navigationDisconnects;
  snapshot = await evaluate(`({ url: location.href, title: document.title,
    text: document.body.innerText.slice(0, 8000), viewport: { width: innerWidth, height: innerHeight, dpr: devicePixelRatio },
    active: document.activeElement ? { tag: document.activeElement.tagName, text: document.activeElement.value || document.activeElement.textContent } : null })`);
  snapshot.steps = steps;
  snapshot.responses = responses;
  snapshot.exceptions = exceptions;
  snapshot.networkFailures = runState.networkFailures;
  snapshot.navigationDisconnects = runState.navigationDisconnects || [];
} catch (error) {
  scenarioError = error;
} finally {
  try { if (socket) socket.close(); } catch { }
  if (browser && !browser.killed) {
    const stop = spawn('taskkill', ['/pid', String(browser.pid), '/t', '/f'], { stdio: 'ignore' });
    await new Promise(resolve => stop.once('exit', resolve));
  }
  for (let attempt = 0; attempt < 10; attempt++) {
    try { await rm(profile, { recursive: true, force: true }); break; }
    catch (error) {
      if (error.code !== 'EBUSY') throw error;
      if (attempt === 9) console.warn(`Временный профиль ожидает очистки: ${profile}`);
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  }
  try {
    const sealResponse = await fetch(`${origin}/__browser04/drain?token=${encodeURIComponent(token)}`);
    if (!sealResponse.ok) throw new Error(`Пломбирование изоляции: HTTP ${sealResponse.status}`);
    await sealResponse.json();
    for (let attempt = 0; attempt < 50; attempt++) {
      await new Promise(resolve => setTimeout(resolve, 100));
      const endpoint = attempt === 20 ? 'postflight' : 'isolation';
      const response = await fetch(`${origin}/__browser04/${endpoint}?token=${encodeURIComponent(token)}`);
      if (!response.ok) throw new Error(`Postflight изоляции: HTTP ${response.status}`);
      finalIsolation = await response.json();
    }
    validateIsolation(finalIsolation, true);
  } catch (error) {
    if (!scenarioError) scenarioError = error;
    else console.error(`Ошибка postflight после остановки Chrome: ${error}; первичная ошибка: ${scenarioError}`);
  }
  if (scenarioError) {
    const failure = join(output, `${name}-failure.json`);
    await writeFile(failure, JSON.stringify({ error: String(scenarioError), steps: runState.steps,
      responses: runState.responses, exceptions: runState.exceptions,
      networkFailures: runState.networkFailures,
      isolation: { preflight, postflight: finalIsolation || null } }, null, 2));
    console.error(`Свидетельство сбоя: ${failure}`);
    throw scenarioError;
  }
  snapshot.isolation = { preflight, postflight: finalIsolation };
  const json = join(output, `${name}.json`);
  await writeFile(json, JSON.stringify(snapshot, null, 2));
  console.log(JSON.stringify({ url: snapshot.url, title: snapshot.title, steps: runState.steps, json,
    responses: runState.responses.length, exceptions: runState.exceptions.length }, null, 2));
}
