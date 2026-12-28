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
const preflightResponse = await fetch(`${origin}/__browser04/isolation?token=${encodeURIComponent(token)}`);
if (!preflightResponse.ok) throw new Error(`Серверный preflight изоляции отклонён: HTTP ${preflightResponse.status}.`);
const preflight = await preflightResponse.json();
if (preflight.isolated !== true || preflight.transport !== 'ScriptedConnection' ||
    preflight.realRecipientCalls !== 0 || preflight.realSqlConnections !== 0 ||
    preflight.serverSettings !== 'in-memory' || preflight.backgroundOperations !== 'ScriptedConnection' ||
    preflight.logging !== 'console-only') {
  throw new Error(`Изоляция не доказана: ${JSON.stringify(preflight)}`);
}

const profile = await mkdtemp(join(tmpdir(), 'clayzor-browser04-r2-profile-'));
const runState = { steps: [], responses: [], exceptions: [] };
let browser;
let socket;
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
      pending.set(id, { resolve, reject });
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
      const other = targets.find(item => item.type === 'page' && item.url !== previousUrl &&
        item.url !== 'about:blank' && item.url.length > 0 && item.url.includes(expected));
      if (other) return { url: other.url, id: other.id };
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
      else if (step.key) await key(step.key, step.legacy === true);
      else if (step.focus) {
        const focused = await evaluate(`(() => { const x = document.querySelector(${JSON.stringify(step.focus)});
          if (!x) return false; x.focus(); return document.activeElement === x; })()`);
        if (!focused) throw new Error(`Фокус не установлен: ${step.focus}`);
      } else if (step.assert) {
        const value = await evaluate(step.assert);
        if (!value) throw new Error(`Проверка не пройдена: ${step.assert}`);
      } else if (step.media) await send('Emulation.setEmulatedMedia', { media: step.media });
      else if (step.viewport) await send('Emulation.setDeviceMetricsOverride', {
        width: step.viewport.width, height: step.viewport.height, deviceScaleFactor: 1, mobile: false
      });
      else if (step.navigate) {
        const loadedStep = waitEvent('Page.loadEventFired');
        await send('Page.navigate', { url: new URL(step.navigate, address).href });
        await loadedStep;
      } else if (step.eval) steps.push({ eval: step.eval, value: await evaluate(step.eval) });
      else if (step.expectPage) steps.push({ expectPage: await waitNewPage(address, step.expectPage === true ? '' : step.expectPage) });
      else if (step.pdf) {
        const pdf = await send('Page.printToPDF', {
          printBackground: true, paperWidth: 8.27, paperHeight: 11.69,
          marginTop: 0.4, marginBottom: 0.4, marginLeft: 0.4, marginRight: 0.4
        });
        const file = join(output, `${name}-${index + 1}-${step.pdf}.pdf`);
        await writeFile(file, Buffer.from(pdf.data, 'base64'));
        const extracted = spawnSync('pdftotext', ['-layout', file, '-'], { encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
        if (extracted.status !== 0) throw new Error(`pdftotext: ${extracted.stderr}`);
        const pages = extracted.stdout.split('\f');
        if (pages.at(-1) === '') pages.pop();
        const texts = pages.map(text => text.trim());
        if (step.expect) {
          if (step.expect.pages !== undefined && pages.length !== step.expect.pages)
            throw new Error(`PDF: страниц ${pages.length}, ожидалось ${step.expect.pages}`);
          if (step.expect.minPages !== undefined && pages.length < step.expect.minPages)
            throw new Error(`PDF: страниц ${pages.length}, минимум ${step.expect.minPages}`);
          for (const [number, text] of texts.entries()) {
            if (!text) throw new Error(`PDF: пустой лист ${number + 1}`);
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
  const postflightResponse = await fetch(`${origin}/__browser04/isolation?token=${encodeURIComponent(token)}`);
  const postflight = await postflightResponse.json();
  if (postflight.realRecipientCalls !== 0 || postflight.realSqlConnections !== 0)
    throw new Error(`Обнаружен реальный получатель: ${JSON.stringify(postflight)}`);
  const snapshot = await evaluate(`({ url: location.href, title: document.title,
    text: document.body.innerText.slice(0, 8000), viewport: { width: innerWidth, height: innerHeight, dpr: devicePixelRatio },
    active: document.activeElement ? { tag: document.activeElement.tagName, text: document.activeElement.value || document.activeElement.textContent } : null })`);
  snapshot.steps = steps;
  snapshot.responses = responses;
  snapshot.exceptions = exceptions;
  snapshot.isolation = { preflight, postflight };
  const json = join(output, `${name}.json`);
  await writeFile(json, JSON.stringify(snapshot, null, 2));
  console.log(JSON.stringify({ url: snapshot.url, title: snapshot.title, steps, json,
    responses: responses.length, exceptions: exceptions.length }, null, 2));
} catch (error) {
  const failure = join(output, `${name}-failure.json`);
  await writeFile(failure, JSON.stringify({ error: String(error), steps: runState.steps,
    responses: runState.responses, exceptions: runState.exceptions, isolation: { preflight } }, null, 2));
  console.error(`Свидетельство сбоя: ${failure}`);
  throw error;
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
}
