import { spawn } from 'node:child_process';
import { mkdtemp, readFile, writeFile, mkdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const chrome = process.env.CLAYZOR_BROWSER || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const address = process.argv[2] || 'http://127.0.0.1:15240/Search';
const name = process.argv[3] || 'search';
const output = process.env.CLAYZOR_BROWSER_OUTPUT || join(tmpdir(), 'clayzor-persons-browser04');
await mkdir(output, { recursive: true });
const profile = await mkdtemp(join(tmpdir(), 'clayzor-browser04-profile-'));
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
  const page = pages.find(item => item.type === 'page');
  socket = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true });
    socket.addEventListener('error', reject, { once: true });
  });

  let nextId = 0;
  const pending = new Map();
  const events = new Map();
  const responses = [];
  const exceptions = [];
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.method === 'Network.responseReceived') responses.push({
      url: message.params.response.url,
      status: message.params.response.status,
      mime: message.params.response.mimeType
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
      events.set(method, {
        resolve: value => { clearTimeout(timer); resolve(value); },
        reject
      });
    });
  }

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Network.enable');
  await send('Log.enable');
  await send('Emulation.setDeviceMetricsOverride', {
    width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false
  });
  const loaded = waitEvent('Page.loadEventFired');
  const navigation = await send('Page.navigate', { url: address });
  console.error('Navigation:', JSON.stringify(navigation));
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
      const rect = element.getBoundingClientRect();
      return { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2,
        disabled: element.disabled || element.getAttribute('aria-disabled') === 'true' };
    })()`);
    if (!point) throw new Error(`Элемент не найден: ${selector}`);
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: point.x, y: point.y });
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: point.x, y: point.y, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: point.x, y: point.y, button: 'left', clickCount: 1 });
    return point;
  }

  async function key(keyName) {
    const codes = { Tab: 9, Enter: 13, Escape: 27, Backspace: 8, ArrowDown: 40, ArrowUp: 38, ArrowLeft: 37, ArrowRight: 39, Home: 36, End: 35 };
    const code = codes[keyName] || keyName.toUpperCase().charCodeAt(0);
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: keyName, code: keyName,
      windowsVirtualKeyCode: code, nativeVirtualKeyCode: code });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: keyName, code: keyName,
      windowsVirtualKeyCode: code, nativeVirtualKeyCode: code });
  }

  async function fill(selector, text) {
    await click(selector);
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'a', code: 'KeyA',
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

  const steps = [];
  const scenario = process.argv[4] ? JSON.parse(await readFile(process.argv[4], 'utf8')) : [];
  for (let index = 0; index < scenario.length; index++) {
    const step = scenario[index];
    if (step.wait) {
      const expression = `new Promise(resolve => {
        const start = Date.now();
        const timer = setInterval(() => {
          if (${step.wait}) { clearInterval(timer); resolve(true); }
          if (Date.now() - start > ${step.timeout || 15000}) { clearInterval(timer); resolve(false); }
        }, 50);
      })`;
      if (!await evaluate(expression)) {
        const evidence = await capture(`${name}-${index + 1}-wait-fail`);
        throw new Error(`Ожидание не выполнено: ${step.wait}. Снимок: ${evidence}`);
      }
    } else if (step.click) await click(step.click);
    else if (step.domClick) {
      const found = await evaluate(`(() => { const x = document.querySelector(${JSON.stringify(step.domClick)}); if (!x) return false; x.click(); return true; })()`);
      if (!found) throw new Error(`DOM-элемент не найден: ${step.domClick}`);
    }
    else if (step.clickText || step.clickContains) {
      const marker = `data-browser04-click-${index}`;
      const wanted = step.clickText || step.clickContains;
      const match = step.clickText ? `x.innerText.trim() === ${JSON.stringify(wanted)}` :
        `x.innerText.includes(${JSON.stringify(wanted)})`;
      const found = await evaluate(`(() => {
        const element = Array.from(document.querySelectorAll('button,a,[role="option"],.mud-list-item')).find(x => ${match});
        if (!element) return false;
        element.setAttribute(${JSON.stringify(marker)}, 'true');
        return true;
      })()`);
      if (!found) throw new Error(`Команда не найдена: ${step.clickText}`);
      await click(`[${marker}]`);
    }
    else if (step.fill) await fill(step.fill, step.text || '');
    else if (step.key) await key(step.key);
    else if (step.assert) {
      const value = await evaluate(step.assert);
      if (!value) {
        const evidence = await capture(`${name}-${index + 1}-fail`);
        throw new Error(`Проверка не пройдена: ${step.assert}. Снимок: ${evidence}`);
      }
    } else if (step.media) {
      await send('Emulation.setEmulatedMedia', { media: step.media });
    } else if (step.viewport) {
      await send('Emulation.setDeviceMetricsOverride', {
        width: step.viewport.width, height: step.viewport.height, deviceScaleFactor: 1, mobile: false
      });
    } else if (step.navigate) {
      const loadedStep = waitEvent('Page.loadEventFired');
      await send('Page.navigate', { url: new URL(step.navigate, address).href });
      await loadedStep;
    } else if (step.expectPage) steps.push({ expectPage: await waitNewPage(address, step.expectPage === true ? '' : step.expectPage) });
    else if (step.eval) steps.push({ eval: step.eval, value: await evaluate(step.eval) });
    else if (step.pdf) {
      const pdf = await send('Page.printToPDF', {
        printBackground: true, paperWidth: 8.27, paperHeight: 11.69,
        marginTop: 0.4, marginBottom: 0.4, marginLeft: 0.4, marginRight: 0.4
      });
      const file = join(output, `${name}-${index + 1}-${step.pdf}.pdf`);
      await writeFile(file, Buffer.from(pdf.data, 'base64'));
      steps.push({ pdf: file });
    }
    if (step.shot) steps.push({ shot: await capture(`${name}-${index + 1}-${step.shot}`) });
    steps.push({ step: index + 1, action: Object.keys(step)[0], result: 'PASS' });
  }

  await evaluate(`new Promise((resolve, reject) => {
    const start = Date.now();
    const timer = setInterval(() => {
      if (document.querySelector('#blazor-error-ui')) {
        const style = getComputedStyle(document.querySelector('#blazor-error-ui'));
        if (style.display !== 'none') { clearInterval(timer); resolve(true); return; }
      }
      if (document.querySelector('input,table,.mud-alert')) { clearInterval(timer); resolve(true); return; }
      if (Date.now() - start > ${Number(process.env.CLAYZOR_READY_TIMEOUT || 15000)}) { clearInterval(timer); resolve(false); }
    }, 100);
  })`);

  const snapshot = await evaluate(`({
    url: location.href,
    title: document.title,
    text: (() => {
      const body = document.body.cloneNode(true);
      body.querySelectorAll('style,script').forEach(item => item.remove());
      return body.innerText.slice(0, 4000);
    })(),
    styles: Array.from(document.styleSheets).map(item => item.href),
    viewport: { width: innerWidth, height: innerHeight, dpr: devicePixelRatio },
    active: document.activeElement ? {
      tag: document.activeElement.tagName,
      type: document.activeElement.type,
      label: document.activeElement.getAttribute('aria-label'),
      text: document.activeElement.value || document.activeElement.textContent
    } : null
  })`);
  const screenshot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  const image = join(output, `${name}.png`);
  await writeFile(image, Buffer.from(screenshot.data, 'base64'));
  snapshot.screenshot = image;
  snapshot.steps = steps;
  snapshot.responses = responses;
  snapshot.exceptions = exceptions;
  const json = join(output, `${name}.json`);
  await writeFile(json, JSON.stringify(snapshot, null, 2));
  console.log(JSON.stringify({
    url: snapshot.url, title: snapshot.title, viewport: snapshot.viewport,
    active: snapshot.active, steps: snapshot.steps, screenshot: image, json,
    responses: responses.length, exceptions: exceptions.length
  }, null, 2));
} finally {
  try { if (socket) await sendClose(); } catch { }
  if (browser && !browser.killed) {
    const stop = spawn('taskkill', ['/pid', String(browser.pid), '/t', '/f'], { stdio: 'ignore' });
    await new Promise(resolve => stop.once('exit', resolve));
  }
  for (let attempt = 0; attempt < 10; attempt++) {
    try { await rm(profile, { recursive: true, force: true }); break; }
    catch (error) {
      if (error.code !== 'EBUSY') throw error;
      if (attempt === 9) { console.warn(`Временный профиль ожидает очистки: ${profile}`); break; }
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  }
}

async function sendClose() {
  socket.close();
}
