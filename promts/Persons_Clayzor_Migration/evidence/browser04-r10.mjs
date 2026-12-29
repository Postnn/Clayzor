import { spawn, spawnSync } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { mkdtemp, readFile, writeFile, mkdir } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';
import { stopOwnedChrome } from './browser04-process.mjs';
import { validateCompletionEvidence, validateIsolationSnapshot } from './browser04-isolation.mjs';
import { assertPrintOutcome, resolvePrintOutcome } from './browser04-print.mjs';
import { createExternalAbortHandler, createFailureRecorder, fetchBounded, fetchJsonBounded, handleStepFailure,
  removeProfileBounded, runCleanupSteps, sanitizeDiagnostic, shouldRemoveProfile, waitForPageTarget, withTimeout } from './browser04-lifecycle.mjs';

const chrome = process.env.CLAYZOR_BROWSER || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const address = process.argv[2];
const name = process.argv[3];
const scenarioPath = process.argv[4];
const token = process.env.CLAYZOR_ISOLATION_TOKEN;
if (!address || !name || !scenarioPath) throw new Error('Использование: browser04-r10.mjs <url> <name> <scenario.json>');
if (!token) throw new Error('CLAYZOR_ISOLATION_TOKEN не задан: сценарий остановлен до запуска Chrome.');
const output = process.env.CLAYZOR_BROWSER_OUTPUT || join(tmpdir(), 'clayzor-persons-browser04-r10');
const runId = process.env.CLAYZOR_BROWSER_RUN_ID || randomUUID();
if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(runId))
  throw new Error('CLAYZOR_BROWSER_RUN_ID должен быть UUID.');
const scenarioBytes = await readFile(scenarioPath);
const scenarioSha256 = createHash('sha256').update(scenarioBytes).digest('hex');
const execution = { runId, scenario: name, scenarioFile: basename(scenarioPath), scenarioSha256, startedAt: new Date().toISOString() };
await mkdir(output, { recursive: true });
const failureRecorder = createFailureRecorder({ output, name, runId, sensitiveValues: [token] });
let stage = 'startup';
let scenarioError;
let abortPending = null;
const externalAbort = createExternalAbortHandler({ recorder: failureRecorder, onExit: () => {
  scenarioError ??= new Error('External abort requested');
  abortPending?.();
} });
process.on('SIGINT', externalAbort);
process.on('SIGTERM', externalAbort);
const origin = new URL(address).origin;
let preflight;
try {
  preflight = await fetchJsonBounded(`${origin}/__browser04/isolation?token=${encodeURIComponent(token)}`);
  validateIsolationSnapshot(preflight, 'preflight');
  if (scenarioError) throw scenarioError;
} catch (error) {
  await failureRecorder.record(error, 'preflight');
  await failureRecorder.finalize({ execution: { ...execution, finishedAt: new Date().toISOString() },
    steps: [], isolation: { preflight, cleanupErrors: [], cleanupSkipped: [] } });
  throw failureRecorder.sanitizeError(error);
}
let finalIsolation;
let sealSnapshot;
let postflightSnapshot;
let stopEvidence;
const postflightObservations = [];
let snapshot;

let profile;
let passwordCache = null;
try {
  profile = await mkdtemp(join(tmpdir(), 'clayzor-browser04-r10-profile-'));
  if (process.platform === 'win32') {
    const checkedAt = (BigInt(Date.now()) * 1000n + 11644473600000000n).toString();
    await writeFile(join(profile, 'Local State'), JSON.stringify({
      password_manager: { os_password_blank: false, os_password_last_changed: checkedAt }
    }), { flag: 'wx' });
  }
} catch (error) {
  await failureRecorder.record(error, 'profile-start');
  if (profile) await removeProfileBounded(profile).catch(cleanupError => console.error(`Ошибка очистки профиля: ${failureRecorder.sanitizeError(cleanupError)}`));
  await failureRecorder.finalize({ execution: { ...execution, finishedAt: new Date().toISOString() },
    steps: [], isolation: { preflight, cleanupErrors: [], cleanupSkipped: [] } });
  throw failureRecorder.sanitizeError(error);
}
const runState = { steps: [], responses: [], exceptions: [], networkFailures: [], pageLoads: 0 };
let browser;
let browserExitPromise;
let socket;
let closeBrowser;
const deadline = Date.now() + 30000;
try {
  if (scenarioError) throw scenarioError;
  browser = spawn(chrome, [
    '--headless=new', '--no-first-run', '--disable-background-networking', '--disable-gpu',
    '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0',
    `--user-data-dir=${profile}`, 'about:blank'
  ], { stdio: 'ignore' });
  browserExitPromise = new Promise(resolve => {
    browser.once('error', error => resolve({ chromeExited: false, chromeExitCode: null, chromeSignal: null, chromeError: String(error) }));
    browser.once('exit', (code, signal) => resolve({ chromeExited: true, chromeExitCode: code, chromeSignal: signal }));
  });
  let port = 0;
  while (!port) {
    if (scenarioError) throw scenarioError;
    if (Date.now() > deadline) throw new Error('Chrome DevTools timeout');
    try {
      const text = await readFile(join(profile, 'DevToolsActivePort'), 'utf8');
      port = Number(text.split(/\r?\n/)[0]);
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
    }
    if (!port) await new Promise(resolve => setTimeout(resolve, 50));
  }
  const { target } = await waitForPageTarget({
    listTargets: timeoutMs => fetchJsonBounded(`http://127.0.0.1:${port}/json/list`, { timeoutMs }),
    timeoutMs: Math.max(1, deadline - Date.now())
  });
  socket = new WebSocket(target.webSocketDebuggerUrl);
  await withTimeout(new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true });
    socket.addEventListener('error', reject, { once: true });
  }), 10000, 'Chrome DevTools WebSocket timeout');
  let nextId = 0;
  const pending = new Map();
  const events = new Map();
  abortPending = () => {
    const error = new Error('External abort interrupted CDP wait');
    for (const waiter of pending.values()) waiter.reject(error);
    for (const waiter of events.values()) waiter.reject(error);
    pending.clear();
    events.clear();
  };
  const responses = runState.responses;
  const exceptions = runState.exceptions;
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.method === 'Page.loadEventFired') runState.pageLoads++;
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
  function send(method, params = {}, sessionId = null) {
    if (scenarioError) return Promise.reject(scenarioError);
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
      socket.send(JSON.stringify(sessionId ? { id, method, params, sessionId } : { id, method, params }));
    });
  }
  function waitEvent(method) {
    if (scenarioError) return Promise.reject(scenarioError);
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Event timeout: ${method}`)), 30000);
      events.set(method, { resolve: value => { clearTimeout(timer); resolve(value); }, reject });
    });
  }
  closeBrowser = async () => {
    const id = ++nextId;
    socket.send(JSON.stringify({ id, method: 'Browser.close', params: {} }));
    let timer;
    try {
      const exit = await Promise.race([browserExitPromise, new Promise((_, reject) => {
        timer = setTimeout(() => reject(new Error('Browser.close timeout')), 10000);
      })]);
      if (!exit?.chromeExited) throw new Error(`Browser.close не завершил Chrome: ${JSON.stringify(exit)}`);
    } finally {
      clearTimeout(timer);
    }
  };
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Network.enable');
  await send('Log.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: String.raw`
    const host = (() => { try { return window.top || window; } catch { return window; } })();
    host.__nativePrintCalls ??= 0;
    host.__nativePrintArguments ??= [];
    host.__afterprintListeners ??= new Set();
    host.__afterprintEvents ??= [];
    host.__printWindows ??= [];
    host.__browser04NextWindowId ??= 0;
    host.__failNativePrint ??= false;
    window.__afterprintListeners = host.__afterprintListeners;
    window.__browser04WindowId ??= ++host.__browser04NextWindowId;
    window.__browser04AfterprintCount = target => host.__afterprintEvents.filter(event => event.windowId === target).length;
    window.__browser04AfterprintWrappers ??= new Map();
    const browser04AddEventListener = window.addEventListener.bind(window);
    const browser04RemoveEventListener = window.removeEventListener.bind(window);
    window.addEventListener = (name, callback, options) => {
      if (name === 'afterprint') {
        host.__afterprintListeners.add(callback);
        const wrapped = event => {
          host.__afterprintEvents.push({ windowId: window.__browser04WindowId, at: Date.now(), trusted: event.isTrusted });
          if (window.__browser04HoldAfterprintCleanup) {
            window.__browser04DeferredAfterprint = { event, callback };
            return;
          }
          if (typeof callback === 'function') callback.call(window, event);
          else if (callback && typeof callback.handleEvent === 'function') callback.handleEvent(event);
        };
        window.__browser04AfterprintWrappers.set(callback, wrapped);
        return browser04AddEventListener(name, wrapped, options);
      }
      return browser04AddEventListener(name, callback, options);
    };
    window.__browser04ReleaseAfterprint = () => {
      const deferred = window.__browser04DeferredAfterprint;
      window.__browser04DeferredAfterprint = null;
      if (!deferred) return false;
      if (typeof deferred.callback === 'function') deferred.callback.call(window, deferred.event);
      else if (deferred.callback && typeof deferred.callback.handleEvent === 'function') deferred.callback.handleEvent(deferred.event);
      return true;
    };
    window.removeEventListener = (name, callback, options) => {
      if (name === 'afterprint') {
        host.__afterprintListeners.delete(callback);
        const wrapped = window.__browser04AfterprintWrappers.get(callback) || callback;
        window.__browser04AfterprintWrappers.delete(callback);
        return browser04RemoveEventListener(name, wrapped, options);
      }
      return browser04RemoveEventListener(name, callback, options);
    };
    window.print = (...args) => {
      host.__nativePrintCalls++;
      host.__nativePrintArguments = args;
      host.__printWindows.push(window);
      if (host.__failNativePrint || window.__failNativePrint) {
        host.__failNativePrint = window.__failNativePrint = false;
        throw new Error('Синтетический сбой native print');
      }
      return true;
    };
    window.__dossierPrintRoot = () => {
      for (const frame of document.querySelectorAll('iframe.persons-print-frame')) {
        const root = frame.contentDocument?.querySelector('.persons-print-root');
        if (root) return root;
      }
      return null;
    };
    window.__dossierPrintRows = () => window.__dossierPrintRoot()?.querySelectorAll('.persons-row') || [];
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
      if (el.checkVisibility && !el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) return false;
      const r = window.__clipRect(el);
      if (r.right <= r.left || r.bottom <= r.top) return false;
      const hit = document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2);
      return !!(hit && (hit === el || el.contains(hit)));
    };
    window.__computedColor = value => {
      const probe = document.createElement('span');
      probe.style.outlineColor = value;
      document.body.appendChild(probe);
      const color = getComputedStyle(probe).outlineColor;
      probe.remove();
      return color;
    };
    window.__focusState = el => {
      if (!el) return null;
      const style = getComputedStyle(el);
      const commands = el.closest('.clay-search-page .clay-page-bar__commands');
      return { tag: el.tagName, id: el.id, text: (el.value || el.innerText || '').slice(0, 120),
        active: el === document.activeElement, focusRole: el.getAttribute('data-browser04-focus-role'),
        visible: window.__visibleHit(el), focusVisible: el.matches(':focus-visible'),
        outlineStyle: style.outlineStyle, outlineWidth: style.outlineWidth, outlineColor: style.outlineColor,
        backgroundColor: style.backgroundColor, surroundingBackgroundColor: window.__surroundingBackground(el), boxShadow: style.boxShadow,
        inCommands: !!commands, commandIndex: commands ? Array.from(commands.querySelectorAll('button')).indexOf(el) : -1,
        forcedColors: matchMedia('(forced-colors: active)').matches,
        systemHighlight: window.__computedColor('Highlight'),
        themeFocus: window.__computedColor('var(--clay-field-focus, var(--clay-focus, var(--mud-palette-primary)))') };
    };
    window.__colorVisible = color => !!color && color !== 'transparent' &&
      !/^rgba\(\s*[\d.]+\s*,\s*[\d.]+\s*,\s*[\d.]+\s*,\s*0(?:\.0+)?\s*\)$/i.test(color);
    window.__shadowIndicated = shadow => !!shadow && shadow !== 'none' && shadow.split(/,(?![^(]*[)])/g).some(part =>
      window.__colorVisible(part.trim()) && (part.match(/-?\d*\.?\d+px/g) || []).some(value => parseFloat(value) !== 0));
    window.__surroundingBackground = el => {
      for (let parent = el?.parentElement; parent; parent = parent.parentElement) {
        const color = getComputedStyle(parent).backgroundColor;
        if (window.__colorVisible(color)) return color;
      }
      return getComputedStyle(document.body).backgroundColor;
    };
    window.__focusIndicated = state => !!(state && state.active && state.visible && state.focusVisible &&
      ((state.outlineStyle !== 'none' && parseFloat(state.outlineWidth) > 0 && window.__colorVisible(state.outlineColor)) ||
       window.__shadowIndicated(state.boxShadow)));
    window.__focusSibling = (el, offset) => {
      const items = Array.from(document.querySelectorAll('button, a[href], input, select, textarea, [tabindex]'))
        .filter(item => !item.disabled && item.tabIndex >= 0 && item.getClientRects().length > 0);
      return items[items.indexOf(el) + offset] || null;
    };
    window.__targetFocusMatches = (state, index) => !!(state && state.active && state.inCommands && state.commandIndex === index &&
      state.focusRole === 'target' && state.text.includes('Создание физического лица') && window.__focusIndicated(state) &&
      state.outlineColor !== state.backgroundColor && state.outlineColor !== state.surroundingBackgroundColor);
    window.__focusTransitionMatches = (transition, expected) => {
      const start = transition?.start, end = transition?.state;
      const startIndex = transition?.direction === 'Tab' ? expected.previousIndex : expected.nextIndex;
      const startRole = transition?.direction === 'Tab' ? 'previous' : 'next';
      return !!(start && end && start.active && end.active && start.focusRole === startRole && end.focusRole === 'target' &&
        start.commandIndex === startIndex && end.commandIndex === expected.targetIndex &&
        start.commandIndex !== end.commandIndex && start.focusRole !== end.focusRole &&
        window.__targetFocusMatches(end, expected.targetIndex));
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
  await Promise.all([loaded, send('Page.navigate', { url: address })]);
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
  async function printActiveFramePdf(step) {
    const before = await evaluate(`(() => {
      const source=window.__dossierPrintRoot();
      const frame=source?.ownerDocument.defaultView?.frameElement;
      if(!source || !frame?.matches('iframe.persons-print-frame')) return null;
      window.__browser04PdfFrame=frame;
      window.__browser04PdfSource=source;
      window.__browser04PdfFrameWindowId=frame.contentWindow.__browser04WindowId;
      window.__browser04ParentHadPrinting=document.body.classList.contains('persons-printing');
      const clone=source.cloneNode(true);
      clone.id='browser04-pdf-root';
      document.body.appendChild(clone);
      document.body.classList.add('persons-printing');
      return { frameConnected:frame.isConnected, sourceRootPresent:window.__dossierPrintRoot()===source,
        listenerCount:window.__afterprintListeners.size, parentHadPrinting:window.__browser04ParentHadPrinting,
        frameWindowId:window.__browser04PdfFrameWindowId,
        afterprintEventCount:window.__browser04AfterprintCount(window.__browser04PdfFrameWindowId) };
    })()`);
    if (!before || !before.frameConnected || !before.sourceRootPresent)
      throw new Error('PDF: нет активного print iframe');
    let after;
    let pdf;
    try {
      const printStyle = await evaluate(`(() => {
        const row=document.querySelector('#browser04-pdf-root .persons-row');
        const style=row ? getComputedStyle(row) : null;
        return { fontSize:style?.fontSize,lineHeight:style?.lineHeight,rowHeight:row?.getBoundingClientRect().height,
          viewportWidth:innerWidth,viewportHeight:innerHeight };
      })()`);
      if (step.cancelBeforePdf && step.holdAfterprintCleanup) throw new Error('PDF: конфликтующая модель завершения');
      if (step.cancelBeforePdf) await evaluate(`window.personsDossierPrint.cancel(); true`);
      if (step.holdAfterprintCleanup) await evaluate(`window.__browser04PdfFrame.contentWindow.__browser04HoldAfterprintCleanup=true; true`);
      pdf = await send('Page.printToPDF', {
        printBackground: step.printBackground !== false, paperWidth: 8.27, paperHeight: 11.69,
        marginTop: 0.4, marginBottom: 0.4, marginLeft: 0.4, marginRight: 0.4
      });
      pdf.printStyle = printStyle;
      await evaluate(`window.__lastPdfStyle=${JSON.stringify(printStyle)}; true`);
      pdf.printEvidence = { before, source: 'CDP Page.printToPDF родительской страницы с клоном корня активного iframe B' };
      return pdf;
    } finally {
      after = await evaluate(`(() => {
        document.querySelector('#browser04-pdf-root')?.remove();
        const frame=window.__browser04PdfFrame;
        if (frame?.contentWindow) {
          frame.contentWindow.__browser04HoldAfterprintCleanup=false;
          frame.contentWindow.__browser04ReleaseAfterprint();
        }
        const connected=frame?.isConnected===true;
        const sourceRootPresent=window.__dossierPrintRoot()===window.__browser04PdfSource;
        const listenerCount=window.__afterprintListeners.size;
        const expectedPrinting=window.__browser04ParentHadPrinting && connected && sourceRootPresent;
        document.body.classList.toggle('persons-printing',expectedPrinting);
        const result={ frameConnected:connected, sourceRootPresent, listenerCount,
          frameWindowId:connected ? frame.contentWindow.__browser04WindowId : null,
          afterprintEventCount:window.__browser04AfterprintCount(window.__browser04PdfFrameWindowId),
          afterprintWindowIds:window.__afterprintEvents.filter(event=>event.windowId===window.__browser04PdfFrameWindowId).map(event=>event.windowId),
          parentClassRestored:document.body.classList.contains('persons-printing')===expectedPrinting };
        return result;
      })()`);
      after = resolvePrintOutcome(before, after);
      const evidence = { before, after, source: 'CDP Page.printToPDF родительской страницы с клоном корня активного iframe B' };
      if (pdf?.printEvidence) pdf.printEvidence.after = after;
      try {
        assertPrintOutcome(before, after, after.parentClassRestored);
      } catch (error) {
        error.printEvidence = evidence;
        error.pdfGenerated = !!pdf?.data;
        throw error;
      }
      await evaluate(`window.__lastPdfEvidence=${JSON.stringify({ before, after })}; true`);
    }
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
  async function key(keyName, legacy = false, shift = false) {
    const codes = { Tab: 9, Enter: 13, Escape: 27, Backspace: 8, Space: 32,
      ArrowDown: 40, ArrowUp: 38, ArrowLeft: 37, ArrowRight: 39, Home: 36, End: 35 };
    const code = codes[keyName] || keyName.toUpperCase().charCodeAt(0);
    const down = { type: legacy || keyName === 'Enter' || keyName === 'Space' ? 'keyDown' : 'rawKeyDown',
      key: keyName, code: keyName, windowsVirtualKeyCode: code, nativeVirtualKeyCode: code };
    if (shift) down.modifiers = 8;
    if (!legacy && keyName === 'Enter') { down.text = '\r'; down.unmodifiedText = '\r'; }
    if (!legacy && keyName === 'Space') { down.key = ' '; down.text = ' '; down.unmodifiedText = ' '; }
    await send('Input.dispatchKeyEvent', down);
    await new Promise(resolve => setTimeout(resolve, 50));
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: down.key, code: keyName,
      windowsVirtualKeyCode: code, nativeVirtualKeyCode: code, ...(shift ? { modifiers: 8 } : {}) });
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
      const targets = await fetchJsonBounded(`http://127.0.0.1:${port}/json/list`);
      const matches = targets.filter(item => item.type === 'page' && item.url !== previousUrl &&
        item.url !== 'about:blank' && item.url.length > 0 && item.url.includes(expected) &&
        new URL(item.url).origin === origin);
      if (matches.length > 1) throw new Error(`Открыто несколько подходящих вкладок: ${matches.length}`);
      if (matches.length === 1) return { url: matches[0].url, id: matches[0].id,
        webSocketDebuggerUrl: matches[0].webSocketDebuggerUrl };
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    throw new Error('Новая вкладка не открыта');
  }
  async function closeTarget(id) {
    const response = await fetchBounded(`http://127.0.0.1:${port}/json/close/${id}`);
    if (!response.ok) throw new Error(`Не удалось закрыть вкладку: HTTP ${response.status}`);
    for (let attempt = 0; attempt < 100; attempt++) {
      const targets = await fetchJsonBounded(`http://127.0.0.1:${port}/json/list`);
      if (!targets.some(item => item.id === id)) return;
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    throw new Error('Вкладка не закрылась');
  }
  async function inspectDossier(target, expectedHref) {
    const tab = new WebSocket(target.webSocketDebuggerUrl);
    await withTimeout(new Promise((resolve, reject) => {
      tab.addEventListener('open', resolve, { once: true });
      tab.addEventListener('error', reject, { once: true });
    }), 10000, 'Dossier WebSocket timeout');
    const pending = new Map();
    let nextId = 0;
    tab.addEventListener('message', event => {
      const message = JSON.parse(event.data);
      if (!message.id || !pending.has(message.id)) return;
      const waiter = pending.get(message.id);
      pending.delete(message.id);
      if (message.error) waiter.reject(new Error(JSON.stringify(message.error)));
      else waiter.resolve(message.result);
    });
    async function evaluateTab(expression) {
      const id = ++nextId;
      const result = await new Promise((resolve, reject) => {
        const timer = setTimeout(() => { pending.delete(id); reject(new Error('Dossier CDP timeout')); }, 30000);
        pending.set(id, { resolve: value => { clearTimeout(timer); resolve(value); },
          reject: error => { clearTimeout(timer); reject(error); } });
        tab.send(JSON.stringify({ id, method: 'Runtime.evaluate',
          params: { expression, returnByValue: true, awaitPromise: true } }));
      });
      if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
      return result.result.value;
    }
    try {
      const expectedId = new URL(expectedHref).searchParams.get('id');
      const ready = await evaluateTab(`new Promise(resolve=>{
        const start=Date.now(); const timer=setInterval(()=>{
          if(new URL(location.href).searchParams.get('id')===${JSON.stringify(expectedId)} &&
             document.querySelector('[title="Лицо"]') && document.querySelectorAll('.persons-section .persons-row').length>0){
            clearInterval(timer);resolve(true);
          }
          if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
        },50);
      })`);
      if (!ready) throw new Error(`Досье не отрисовалось: ${target.url}`);
      const state = await evaluateTab(`({url:location.href,title:document.title,
        rows:document.querySelectorAll('.persons-section .persons-row').length,
        blazorError:!!document.querySelector('#blazor-error-ui') && getComputedStyle(document.querySelector('#blazor-error-ui')).display!=='none'})`);
      if (state.blazorError) throw new Error(`Ошибка Blazor в досье: ${target.url}`);
      return state;
    } finally {
      tab.close();
    }
  }
  async function exerciseRowAndReset(openRow, expectedLinks) {
    let opened = null;
    if (openRow) {
      const expectedHref = await evaluate(`document.querySelector('#persons-search-grid tbody a').href`);
      await click('#persons-search-grid tbody a');
      opened = await waitNewPage(address, 'Dossier.aspx');
      opened.render = await inspectDossier(opened, expectedHref);
      await closeTarget(opened.id);
    }
    await evaluate(`(()=>{const filters=document.querySelector('.persons-search-filters-scroll'); filters.scrollTop=0; return true;})()`);
    const filterTitle = 'Использовать ограничения по проверке лиц бухгалтерией при поиске';
    const header = `.persons-search-filters-scroll [role="checkbox"][title=${JSON.stringify(filterTitle)}]`;
    let marked = await evaluate(`(()=>{const item=Array.from(document.querySelectorAll('.persons-search-filters-scroll [role="checkbox"]')).find(x=>x.innerText.trim()==='проверенные'); if(!item)return false; item.setAttribute('data-browser04-filter-probe','true'); return true;})()`);
    if (!marked) {
      await click(header);
      const appeared = await evaluate(`new Promise(resolve=>{
        const start=Date.now(); const timer=setInterval(()=>{
          if(Array.from(document.querySelectorAll('.persons-search-filters-scroll [role="checkbox"]')).some(x=>x.innerText.trim()==='проверенные')){clearInterval(timer);resolve(true);}
          if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
        },50);
      })`);
      if (!appeared) throw new Error('Вложенный фильтр не появился после включения секции');
      marked = await evaluate(`(()=>{const item=Array.from(document.querySelectorAll('.persons-search-filters-scroll [role="checkbox"]')).find(x=>x.innerText.trim()==='проверенные'); if(!item)return false; item.setAttribute('data-browser04-filter-probe','true'); return true;})()`);
    }
    if (!marked) throw new Error('Фильтр для проверки сброса не найден');
    const toggle = '[data-browser04-filter-probe]';
    const input = toggle;
    const before = await evaluate(`document.querySelector(${JSON.stringify(input)}).getAttribute('aria-checked')`);
    const expectedFilteredLinks = expectedLinks === 30 ? 15 : expectedLinks;
    await click(toggle);
    const changed = await evaluate(`new Promise(resolve=>{
      const start=Date.now(); const timer=setInterval(()=>{
        if(document.querySelector(${JSON.stringify(input)}).getAttribute('aria-checked')!==${JSON.stringify(before)}){clearInterval(timer);resolve(true);}
        if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
      },50);
    })`);
    if (!changed) throw new Error('Фильтр не изменился перед сбросом');
    async function searchAndExpect(count) {
      await evaluate(`document.querySelector('.clay-search-entry button').scrollIntoView({block:'center'}); true`);
      await click('.clay-search-entry button');
      const applied = await evaluate(`new Promise(resolve=>{
        const start=Date.now(); const timer=setInterval(()=>{
          if(document.querySelectorAll('#persons-search-grid tbody a').length===${count}){clearInterval(timer);resolve(true);}
          if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
        },50);
      })`);
      if (!applied) throw new Error(`Поиск не применил условия: ожидалось ссылок ${count}`);
      return applied;
    }
    const filteredApplied = await searchAndExpect(expectedFilteredLinks);
    await evaluate(`document.querySelector('.persons-search-filters-scroll').scrollTop=document.querySelector('.persons-search-filters-scroll').scrollHeight; true`);
    await click('.clay-filter-reset');
    const restored = await evaluate(`new Promise(resolve=>{
      const start=Date.now(); const timer=setInterval(()=>{
        if(document.querySelector(${JSON.stringify(header)}).getAttribute('aria-checked')==='false'){clearInterval(timer);resolve(true);}
        if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
      },50);
    })`);
    if (!restored) {
      const state = await evaluate(`({filter:document.querySelector(${JSON.stringify(header)})?.getAttribute('aria-checked'), rows:document.querySelectorAll('#persons-search-grid tbody tr').length, links:document.querySelectorAll('#persons-search-grid tbody a').length, search:document.querySelector('.clay-search-input input')?.value, reset:document.querySelector('.clay-filter-reset')?.outerHTML})`);
      throw new Error(`Сброс не восстановил фильтр и выдачу: ${JSON.stringify({ state, before, expectedLinks })}`);
    }
    const resetApplied = await searchAndExpect(expectedLinks);
    return { opened, filterBefore: before, filterChanged: changed, expectedFilteredLinks,
      expectedLinks, filteredApplied, filterRestored: restored, resetApplied };
  }
  const steps = runState.steps;
  const scenario = JSON.parse(scenarioBytes.toString('utf8'));
  for (let index = 0; index < scenario.length; index++) {
    if (scenarioError) throw scenarioError;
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
        const marker = `data-browser04-r8-click-${index}`;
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
      else if (step.entryMatrix) {
        for (const width of step.entryMatrix) {
          await send('Emulation.setDeviceMetricsOverride', {
            width, height: width >= 1920 ? 1080 : 800, deviceScaleFactor: 1, mobile: width <= 650
          });
          for (const mode of ['empty', 'filled']) {
            const relative = mode === 'empty' ? 'Search.aspx?execute=1&Search=NO_MATCH' : 'Search.aspx?execute=1';
            const loadedEntry = waitEvent('Page.loadEventFired');
            await Promise.all([loadedEntry, send('Page.navigate', { url: new URL(relative, address).href })]);
            const ready = mode === 'empty'
              ? `document.querySelector('.clay-filter-reset') && document.body.innerText.includes('По данному критерию лица не найдены')`
              : `document.querySelector('.clay-filter-reset') && document.querySelectorAll('#persons-search-grid tbody tr').length===30`;
            const loadedRows = await evaluate(`new Promise(resolve=>{
              const start=Date.now();
              const timer=setInterval(()=>{
                if(${ready}){clearInterval(timer);resolve(true);}
                if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
              },50);
            })`);
            if (!loadedRows) throw new Error(`Прямой вход ${width}/${mode}: выдача не загрузилась`);
            await evaluate(`document.activeElement?.blur(); true`);
            await key('Tab');
            const focus = await evaluate(`window.__focusState(document.activeElement)`);
            if (!await evaluate(`window.__focusIndicated(${JSON.stringify(focus)}) &&
                ${JSON.stringify(focus)}.outlineColor!==${JSON.stringify(focus)}.backgroundColor &&
                ${JSON.stringify(focus)}.outlineColor!==${JSON.stringify(focus)}.surroundingBackgroundColor`))
              throw new Error(`Прямой вход ${width}/${mode}: фокус после Tab не видим: ${JSON.stringify(focus)}`);
            const metrics = await evaluate(`(() => {
              const filters = document.querySelector('.persons-search-filters-scroll');
              if (filters) filters.scrollTop = filters.scrollHeight;
              const pane = document.querySelector('.clay-tree-panel-pane');
              const details = document.querySelector('.clay-tree-panel-details');
              const last = document.querySelector('.clay-filter-reset');
              const first = document.querySelector('#persons-search-grid tbody a');
              return { width: innerWidth, documentWidth: document.documentElement.scrollWidth,
                overlap: window.__actualOverlap(last, details), lastVisible: window.__visibleHit(last),
                firstVisible: first ? window.__visibleHit(first) : null, links: document.querySelectorAll('#persons-search-grid tbody a').length,
                paneBottom: pane.getBoundingClientRect().bottom, detailsTop: details.getBoundingClientRect().top };
            })()`);
            if (metrics.documentWidth !== width || metrics.overlap || !metrics.lastVisible ||
                (mode === 'filled' ? metrics.firstVisible !== true : metrics.links !== 0))
              throw new Error(`Прямой вход ${width}/${mode}: ${JSON.stringify(metrics)}`);
            const clickEvidence = await exerciseRowAndReset(mode === 'filled', mode === 'filled' ? 30 : 0);
            steps.push({ directEntry: width, mode, metrics, focus, clickEvidence, result: 'PASS' });
          }
        }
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
          const clickEvidence = await exerciseRowAndReset(await evaluate(`!!document.querySelector('#persons-search-grid tbody a')`), 30);
          steps.push({ matrix: width, metrics, clickEvidence, result: 'PASS' });
        }
      }
      else if (step.key) await key(step.key, step.legacy === true, step.shift === true);
      else if (step.tabTo) {
        let focused = false;
        const focusTrace = [];
        for (let attempt = 0; attempt < 50 && !focused; attempt++) {
          focused = await evaluate(`document.querySelector(${JSON.stringify(step.tabTo)})===document.activeElement`);
          focusTrace.push(await evaluate(`window.__focusState(document.activeElement)`));
          if (!focused) await key('Tab', false, step.shift === true);
        }
        if (!focused) throw new Error(`Фокус не достигнут через Tab: ${step.tabTo}: ${JSON.stringify(focusTrace)}`);
      }
      else if (step.focus) {
        const focused = await evaluate(`(() => { const x = document.querySelector(${JSON.stringify(step.focus)});
          if (!x) return false; x.focus(); return document.activeElement === x; })()`);
        if (!focused) throw new Error(`Фокус не установлен: ${step.focus}`);
      } else if (step.assert) {
        const value = await evaluate(step.assert);
        if (!value) throw new Error(`Проверка не пройдена: ${step.assert}`);
      } else if (step.afterprintWindow !== undefined) await evaluate(`window.__printWindows[${Number(step.afterprintWindow)}].dispatchEvent(new Event('afterprint'))`);
      else if (step.afterprint) {
        const completion = await evaluate(`(() => {
          const before=window.__lastPdfEvidence?.before;
          const frame=window.__browser04PdfFrame;
          const wasActive=before && frame?.isConnected===true && window.__dossierPrintRoot()===window.__browser04PdfSource;
          for (const current of document.querySelectorAll('iframe.persons-print-frame')) current.contentWindow.dispatchEvent(new Event('afterprint'));
          if (!wasActive) return null;
          const connected=frame.isConnected===true;
          window.__lastPdfEvidence=null;
          return { before, after: {
            frameConnected:connected, sourceRootPresent:window.__dossierPrintRoot()===window.__browser04PdfSource,
            listenerCount:window.__afterprintListeners.size,
            frameWindowId:connected ? frame.contentWindow.__browser04WindowId : null,
            afterprintEventCount:window.__browser04AfterprintCount(before.frameWindowId),
            afterprintWindowIds:window.__afterprintEvents.filter(event=>event.windowId===before.frameWindowId).map(event=>event.windowId),
            parentClassRestored:!document.body.classList.contains('persons-printing')
          } };
        })()`);
        if (completion) {
          completion.after = resolvePrintOutcome(completion.before, completion.after);
          assertPrintOutcome(completion.before, completion.after, completion.after.parentClassRestored);
          steps.push({ step: index + 1, printCompletion: completion });
        }
      }
      else if (step.forcedColors !== undefined) await send('Emulation.setEmulatedMedia', {
        media: step.media || 'screen', features: [{ name: 'forced-colors', value: step.forcedColors ? 'active' : 'none' }]
      });
      else if (step.media) await send('Emulation.setEmulatedMedia', { media: step.media });
      else if (step.viewport) await send('Emulation.setDeviceMetricsOverride', {
        width: step.viewport.width, height: step.viewport.height, deviceScaleFactor: 1, mobile: step.viewport.width <= 650
      });
      else if (step.spaNavigate) {
        const loads = runState.pageLoads;
        await evaluate(`(()=>{const link=document.createElement('a'); link.id='browser04-spa-link'; link.href=${JSON.stringify(step.spaNavigate)}; link.innerText='SPA'; document.body.appendChild(link); return true;})()`);
        await evaluate(`document.querySelector('#browser04-spa-link').scrollIntoView({block:'center'}); true`);
        await evaluate(`new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))`);
        await click('#browser04-spa-link');
        const ready = await evaluate(`new Promise(resolve=>{
          const start=Date.now(); const timer=setInterval(()=>{
            if(location.href.includes(${JSON.stringify(step.spaNavigate)})){clearInterval(timer);resolve(true);}
            if(Date.now()-start>15000){clearInterval(timer);resolve(false);}
          },50);
        })`);
        if (!ready) throw new Error(`SPA-навигация не завершилась: ${step.spaNavigate}`);
        if (runState.pageLoads !== loads) throw new Error('SPA-навигация привела к полной перезагрузке');
        steps.push({ spaNavigate: step.spaNavigate, pageLoads: runState.pageLoads, result: 'PASS' });
      }
      else if (step.navigate) {
        const loadedStep = waitEvent('Page.loadEventFired');
        await Promise.all([loadedStep, send('Page.navigate', { url: new URL(step.navigate, address).href })]);
      } else if (step.preferences) {
        const query = new URLSearchParams({ token, ...step.preferences });
        const response = await fetchBounded(`${origin}/__browser04/preferences?${query}`);
        if (!response.ok) throw new Error(`Не удалось задать фикстуру оформления: HTTP ${response.status}`);
      } else if (step.eval) steps.push({ eval: step.eval, value: await evaluate(step.eval) });
      else if (step.expectPage) steps.push({ expectPage: await waitNewPage(address, step.expectPage === true ? '' : step.expectPage) });
      else if (step.closePage) {
        const opened = steps.findLast(item => item.expectPage)?.expectPage;
        if (!opened) throw new Error('Нет вкладки для закрытия');
        const response = await fetchBounded(`http://127.0.0.1:${port}/json/close/${opened.id}`);
        if (!response.ok) throw new Error(`Не удалось закрыть вкладку: HTTP ${response.status}`);
        for (let attempt = 0; attempt < 100; attempt++) {
          const targets = await fetchJsonBounded(`http://127.0.0.1:${port}/json/list`);
          if (!targets.some(item => item.id === opened.id)) break;
          if (attempt === 99) throw new Error('Вкладка не закрылась');
          await new Promise(resolve => setTimeout(resolve, 50));
        }
      }
      else if (step.pdf) {
        let pdf;
        try {
          pdf = await printActiveFramePdf(step);
        } catch (error) {
          if (!step.expectPrintCompletionMissing || error.code !== 'BROWSER04_PRINT_COMPLETION_UNKNOWN' || !error.pdfGenerated)
            throw error;
          steps.push({ cancelledPdf: step.pdf, printEvidence: error.printEvidence, rejected: true, pdfGenerated: true });
          steps.push({ step: index + 1, action: Object.keys(step)[0], result: 'PASS' });
          continue;
        }
        const file = join(output, `${name}-${index + 1}-${step.pdf}.pdf`);
        await writeFile(file, Buffer.from(pdf.data, 'base64'));
        steps.push({ pdfStyle: pdf.printStyle, pdfEvidence: pdf.printEvidence });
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
        steps.push({ step: index + 1, pdf: file, pdfName: step.pdf, pages: texts.map((text, page) => ({ page: page + 1, length: text.length })),
          printStyle: pdf.printStyle, printEvidence: pdf.printEvidence });
      }
      if (step.shot) steps.push({ shot: await capture(`${name}-${index + 1}-${step.shot}`) });
      steps.push({ step: index + 1, action: Object.keys(step)[0], result: 'PASS' });
    } catch (error) {
      await handleStepFailure({ error, index, step, steps, recorder: failureRecorder,
        capture: () => capture(`${name}-${index + 1}-fail`),
        evaluate: () => evaluate(`({text:document.body.innerText,scripts:Array.from(document.scripts).map(x=>x.src),blazorError:document.querySelector('#blazor-error-ui')?.innerText||null})`) });
    }
  }
  if (scenarioError) throw scenarioError;
  stage = 'page-check';
  const pageErrors = await evaluate(`({blazor:!!document.querySelector('#blazor-error-ui') && getComputedStyle(document.querySelector('#blazor-error-ui')).display!=='none'})`);
  const navigationDisconnects = runState.exceptions.filter(item =>
    JSON.stringify(item).includes("Cannot send data if the connection is not in the 'Connected' State."));
  const unexpectedExceptions = runState.exceptions.filter(item =>
    !JSON.stringify(item).includes("Cannot send data if the connection is not in the 'Connected' State."));
  if (pageErrors.blazor || unexpectedExceptions.length || runState.networkFailures.length ||
      responses.some(item => item.status >= 400) || responses.some(item => new URL(item.url).origin !== origin))
    throw new Error(`Ошибки страницы/сети: ${JSON.stringify({ pageErrors, exceptions: unexpectedExceptions, failures: runState.networkFailures, responses })}`);
  runState.navigationDisconnects = navigationDisconnects;
  stage = 'snapshot';
  snapshot = await evaluate(`({ url: location.href, title: document.title,
    text: document.body.innerText.slice(0, 8000), viewport: { width: innerWidth, height: innerHeight, dpr: devicePixelRatio },
    active: document.activeElement ? { tag: document.activeElement.tagName, text: document.activeElement.value || document.activeElement.textContent } : null })`);
  snapshot.steps = steps;
  snapshot.responses = responses;
  snapshot.exceptions = unexpectedExceptions;
  snapshot.networkFailures = runState.networkFailures;
  snapshot.navigationDisconnects = runState.navigationDisconnects || [];
} catch (error) {
  scenarioError = error;
  await failureRecorder.record(error, stage);
} finally {
  const cleanupErrors = [];
  async function readIsolation(endpoint, signal) {
    return await fetchJsonBounded(`${origin}/__browser04/${endpoint}?token=${encodeURIComponent(token)}`, { signal });
  }
  const cleanupOutcome = await runCleanupSteps([
    { name: 'chrome-stop', timeoutMs: 60000, run: async () => {
      stopEvidence = browser
        ? await stopOwnedChrome({ browser, browserExitPromise, profile, gracefulClose: closeBrowser })
        : { chromePid: null, taskkillExitCode: null, taskkillError: null, chromeExitCode: null,
          chromeSignal: null, chromeError: null, chromeStopped: false, stopFailure: true };
      if (stopEvidence.stopFailure) throw new Error(`Chrome не остановлен достоверно: ${JSON.stringify(stopEvidence)}`);
    } },
    { name: 'password-cache', dependsOn: ['chrome-stop'], run: async () => {
      if (process.platform !== 'win32') return;
      const localState = JSON.parse(await readFile(join(profile, 'Local State'), 'utf8'));
      passwordCache = { blank: localState.password_manager?.os_password_blank ?? null,
        timestampType: typeof localState.password_manager?.os_password_last_changed };
      if (passwordCache.blank !== false || passwordCache.timestampType !== 'string')
        throw new Error(`Password cache не сохранился: ${JSON.stringify(passwordCache)}`);
    } },
    { name: 'profile-cleanup', dependsOn: ['chrome-stop', 'password-cache'], shouldRun: () => shouldRemoveProfile(stopEvidence), run: async signal => {
      await removeProfileBounded(profile, { signal });
    } },
    { name: 'seal', run: async signal => {
      sealSnapshot = await readIsolation('drain', signal);
      validateIsolationSnapshot(sealSnapshot, 'sealed');
      if (sealSnapshot.postflightCompleted !== false)
        throw new Error(`Пломбирование завершило postflight преждевременно: ${JSON.stringify(sealSnapshot)}`);
      for (let attempt = 0; attempt < 20; attempt++) {
        if (signal.aborted) throw new Error('Cleanup aborted: seal');
        await new Promise(resolve => setTimeout(resolve, 100));
        const observed = await readIsolation('isolation', signal);
        validateIsolationSnapshot(observed, 'sealed');
        if (observed.postflightCompleted !== false)
          throw new Error(`Postflight завершился до явной команды: ${JSON.stringify(observed)}`);
        postflightObservations.push({ phase: 'sealed', snapshot: observed });
      }
    } },
    { name: 'postflight', run: async signal => {
      postflightSnapshot = await readIsolation('postflight', signal);
      validateIsolationSnapshot(postflightSnapshot, 'postflight');
      for (let attempt = 0; attempt < 20; attempt++) {
        if (signal.aborted) throw new Error('Cleanup aborted: postflight');
        await new Promise(resolve => setTimeout(resolve, 100));
        finalIsolation = await readIsolation('isolation', signal);
        validateIsolationSnapshot(finalIsolation, attempt === 19 ? 'final' : 'completed');
        postflightObservations.push({ phase: 'completed', snapshot: finalIsolation });
      }
    } }
  ], { timeoutMs: 30000 });
  cleanupErrors.push(...cleanupOutcome);
  const cleanupSkipped = cleanupOutcome.skipped ?? [];
  try { if (socket) socket.close(); } catch (error) { cleanupErrors.push({ step: 'socket-close', error: String(error) }); }
  if (!scenarioError && cleanupErrors.length) {
    scenarioError = new Error(`Ошибки очистки: ${JSON.stringify(cleanupErrors)}`);
    await failureRecorder.record(scenarioError, 'cleanup');
  } else if (scenarioError && cleanupErrors.length) {
    console.error(`Ошибки очистки: ${JSON.stringify(sanitizeDiagnostic(cleanupErrors, [token]))}; первичная ошибка: ${failureRecorder.sanitizeError(scenarioError)}`);
  }
  const isolationEvidence = { preflight, seal: sealSnapshot || null, postflight: postflightSnapshot || null,
    final: finalIsolation || null, observations: postflightObservations, stopEvidence, passwordCache, cleanupErrors,
    cleanupSkipped };
  if (!scenarioError) {
    try {
      validateCompletionEvidence(isolationEvidence);
    } catch (error) {
      scenarioError = error;
      await failureRecorder.record(error, 'completion-validation');
    }
  }
  if (scenarioError) {
    await failureRecorder.finalize({
      execution: { ...execution, finishedAt: new Date().toISOString() },
      steps: runState.steps, responses: runState.responses, exceptions: runState.exceptions,
      networkFailures: runState.networkFailures, isolation: isolationEvidence,
      evidenceErrors: failureRecorder.evidenceErrors
    });
    console.error(`Свидетельства сбоя: ${failureRecorder.failurePath} ${failureRecorder.finalFailurePath}`);
    throw failureRecorder.sanitizeError(scenarioError);
  }
  snapshot.isolation = isolationEvidence;
  snapshot.execution = { ...execution, finishedAt: new Date().toISOString() };
  const json = join(output, `${name}.json`);
  await writeFile(json, JSON.stringify(snapshot, null, 2));
  console.log(JSON.stringify({ url: snapshot.url, title: snapshot.title, steps: runState.steps, json,
    responses: runState.responses.length, exceptions: runState.exceptions.length }, null, 2));
}
