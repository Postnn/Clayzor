import { randomUUID } from 'node:crypto';
import { rename, rm, writeFile } from 'node:fs/promises';

export async function withTimeout(promise, timeoutMs, message, onTimeout = null) {
  let timer;
  try {
    return await Promise.race([
      promise,
      new Promise((_, reject) => {
        timer = setTimeout(() => {
          try { onTimeout?.(); } catch { }
          reject(new Error(message));
        }, timeoutMs);
      })
    ]);
  } finally {
    clearTimeout(timer);
  }
}

export function diagnosticUrl(value) {
  try {
    const parsed = new URL(value);
    return `${parsed.origin}${parsed.pathname}`;
  } catch {
    return String(value).replace(/[?#].*$/, '');
  }
}

export function sanitizeDiagnostic(value, sensitiveValues = []) {
  if (typeof value === 'string') {
    let text = value;
    for (const secret of sensitiveValues.filter(item => typeof item === 'string' && item.length > 0))
      text = text.split(secret).join('[redacted]');
    return text.replace(/https?:\/\/[^\s<>"')]+|\/__browser04\/[^\s<>"')]+/g,
      candidate => diagnosticUrl(candidate));
  }
  if (Array.isArray(value)) return value.map(item => sanitizeDiagnostic(item, sensitiveValues));
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, sanitizeDiagnostic(item, sensitiveValues)]));
  }
  return value;
}

function sanitizedError(error, sensitiveValues) {
  const safe = new Error(sanitizeDiagnostic(error?.message ?? String(error), sensitiveValues));
  safe.name = sanitizeDiagnostic(error?.name ?? 'Error', sensitiveValues);
  safe.stack = sanitizeDiagnostic(error?.stack ?? `${safe.name}: ${safe.message}`, sensitiveValues);
  return safe;
}

export async function fetchBounded(url, { fetchImpl = fetch, timeoutMs = 5000, ...init } = {}) {
  const controller = new AbortController();
  if (init.signal?.aborted) controller.abort();
  else init.signal?.addEventListener('abort', () => controller.abort(), { once: true });
  const response = await withTimeout(
    Promise.resolve().then(() => fetchImpl(url, { ...init, signal: controller.signal })),
    timeoutMs, `HTTP timeout: ${diagnosticUrl(url)}`, () => controller.abort());
  return response;
}

export async function fetchJsonBounded(url, { fetchImpl = fetch, timeoutMs = 5000, ...init } = {}) {
  const controller = new AbortController();
  if (init.signal?.aborted) controller.abort();
  else init.signal?.addEventListener('abort', () => controller.abort(), { once: true });
  const response = await withTimeout(
    Promise.resolve().then(() => fetchImpl(url, { ...init, signal: controller.signal })),
    timeoutMs, `HTTP timeout: ${diagnosticUrl(url)}`, () => controller.abort());
  if (!response.ok) throw new Error(`HTTP ${response.status}: ${diagnosticUrl(url)}`);
  return await withTimeout(Promise.resolve().then(() => response.json()), timeoutMs,
    `HTTP JSON timeout: ${diagnosticUrl(url)}`, () => controller.abort());
}

export async function waitForPageTarget({ listTargets, timeoutMs = 30000, requestTimeoutMs = 5000,
  intervalMs = 50, now = Date.now, sleep = milliseconds => new Promise(resolve => setTimeout(resolve, milliseconds)) }) {
  const started = now();
  while (now() - started < timeoutMs) {
    const remaining = timeoutMs - (now() - started);
    const pages = await withTimeout(Promise.resolve().then(() => listTargets(Math.min(requestTimeoutMs, remaining))),
      Math.min(requestTimeoutMs, remaining), 'Chrome page target timeout');
    if (!Array.isArray(pages)) throw new Error('Chrome page target response is not an array');
    const target = pages.find(page => page.type === 'page');
    if (target) return { pages, target };
    if (now() - started >= timeoutMs) break;
    await sleep(Math.min(intervalMs, timeoutMs - (now() - started)));
  }
  throw new Error('Chrome page target timeout');
}

export async function runCleanupSteps(steps, { timeoutMs = 5000, abortGraceMs = 250 } = {}) {
  const errors = [];
  errors.skipped = [];
  const states = new Map();
  for (const step of steps) {
    const dependencies = step.dependsOn ?? [];
    const blockedBy = dependencies.filter(name => !states.get(name)?.ok || !states.get(name)?.settled);
    if (blockedBy.length || step.shouldRun && !step.shouldRun(states)) {
      const reason = blockedBy.length ? `dependency:${blockedBy.join(',')}` : 'shouldRun:false';
      errors.skipped.push({ step: step.name, reason });
      states.set(step.name, { ok: false, settled: true, skipped: true, reason });
      continue;
    }
    const controller = new AbortController();
    const state = { ok: false, settled: false, skipped: false };
    states.set(step.name, state);
    let timedOut = false;
    const work = Promise.resolve().then(() => step.run(controller.signal));
    const tracked = work.then(value => {
      state.settled = true;
      if (!timedOut && !controller.signal.aborted) state.ok = true;
      return value;
    }, error => {
      state.settled = true;
      state.error = error;
      throw error;
    });
    try {
      await withTimeout(tracked, step.timeoutMs ?? timeoutMs, `Cleanup timeout: ${step.name}`, () => {
        timedOut = true;
        controller.abort();
      });
    } catch (error) {
      errors.push({ step: step.name, error: String(error) });
      if (!state.settled)
        await withTimeout(tracked, abortGraceMs, `Cleanup abort grace timeout: ${step.name}`).catch(() => { });
    }
  }
  return errors;
}

export function createFailureRecorder({ output, name, runId, timeoutMs = 3000,
  writeFileImpl = writeFile, renameImpl = rename, sensitiveValues = [] }) {
  const failurePath = `${output}/${name}-failure.json`;
  const finalFailurePath = `${output}/${name}-failure-final.json`;
  const fallbackPath = `${failurePath}.fallback.json`;
  const evidenceErrors = [];
  let primary = null;
  let primaryWrite = null;
  let finalWrite = null;
  const startedAt = new Date().toISOString();
  const safePayload = payload => sanitizeDiagnostic(payload, sensitiveValues);
  async function fallback(path, payload) {
    const target = `${path}.fallback.json`;
    const controller = new AbortController();
    try {
      await withTimeout(writeFileImpl(target, JSON.stringify(safePayload(payload), null, 2),
        { signal: controller.signal }), timeoutMs, 'Failure fallback write timeout', () => controller.abort());
    } catch (error) {
      const safe = sanitizedError(error, sensitiveValues);
      evidenceErrors.push(`fallback: ${safe}`);
      console.error(`Не удалось записать резервную диагностику ${target}: ${safe}`);
    }
  }
  async function writePayload(path, payload) {
    const controller = new AbortController();
    const temporary = `${path}.${randomUUID()}.tmp`;
    try {
      await withTimeout((async () => {
        await writeFileImpl(temporary, JSON.stringify(safePayload(payload), null, 2), { signal: controller.signal });
        if (controller.signal.aborted) return;
        await renameImpl(temporary, path);
      })(), timeoutMs, 'Failure evidence write timeout', () => controller.abort());
    } catch (error) {
      const safe = sanitizedError(error, sensitiveValues);
      evidenceErrors.push(String(safe));
      console.error(`Не удалось записать ${path}: ${safe}`);
      await fallback(path, payload);
    }
  }
  return {
    failurePath,
    finalFailurePath,
    fallbackPath,
    evidenceErrors,
    sanitizeError: error => sanitizedError(error, sensitiveValues),
    record(error, stage, extra = {}) {
      if (primary) return primaryWrite;
      primary = safePayload({ runId, scenario: name, stage, error: String(error), message: error?.message ?? null,
        stack: error?.stack ?? null, recordedAt: new Date().toISOString(), ...extra });
      console.error(`Browser04 primary failure runId=${runId} scenario=${name} stage=${stage}: ${primary.error}`);
      primaryWrite = writePayload(failurePath,
        { ...primary, execution: { runId, scenario: name, startedAt, finishedAt: null } });
      return primaryWrite;
    },
    finalize(extra = {}) {
      if (!primary) throw new Error('Primary failure is not recorded');
      if (finalWrite) return finalWrite;
      finalWrite = (async () => {
        await primaryWrite;
        await writePayload(finalFailurePath, { ...primary, ...extra, primary });
      })();
      return finalWrite;
    }
  };
}

export async function handleStepFailure({ error, index, step, steps, recorder, capture, evaluate,
  diagnosticTimeoutMs = 5000 }) {
  steps.push({ step: index + 1, action: Object.keys(step)[0], result: 'FAIL', error: String(error) });
  await recorder.record(error, 'step', { step: index + 1, action: Object.keys(step)[0] });
  try {
    steps.push({ failureScreenshot: await withTimeout(capture(), diagnosticTimeoutMs, 'Failure screenshot timeout') });
  } catch (diagnosticError) {
    steps.push({ failureScreenshotError: String(diagnosticError) });
  }
  try {
    steps.push({ diagnostic: await withTimeout(evaluate(), diagnosticTimeoutMs, 'Failure diagnostic timeout') });
  } catch (diagnosticError) {
    steps.push({ diagnosticError: String(diagnosticError) });
  }
  throw error;
}

export function createExternalAbortHandler({ recorder, onExit = code => process.exit(code) }) {
  let aborting = null;
  return signal => {
    if (!aborting) {
      aborting = (async () => {
        await recorder.record(new Error(`External abort: ${signal}`), 'external-abort');
        onExit(1);
      })();
    }
    return aborting;
  };
}

export function shouldRemoveProfile(stopEvidence) {
  return stopEvidence?.chromeStopped === true && stopEvidence?.stopFailure === false;
}

export async function removeProfileBounded(profile, { signal, rmImpl = rm, attempts = 10, delayMs = 100 }) {
  for (let attempt = 0; attempt < attempts; attempt++) {
    if (signal?.aborted) throw new Error('Cleanup aborted: profile-cleanup');
    try {
      await rmImpl(profile, { recursive: true, force: true });
      return;
    } catch (error) {
      if (error.code !== 'EBUSY') throw error;
      if (attempt === attempts - 1)
        throw Object.assign(new Error(`Profile cleanup EBUSY exhausted: ${profile}`), { code: 'EBUSY', cause: error });
      let timer;
      try {
        await new Promise((resolve, reject) => {
          timer = setTimeout(resolve, delayMs);
          signal?.addEventListener('abort', () => {
            clearTimeout(timer);
            reject(new Error('Cleanup aborted: profile-cleanup'));
          }, { once: true });
        });
      } finally {
        clearTimeout(timer);
      }
    }
  }
}
