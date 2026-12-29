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

export async function fetchBounded(url, { fetchImpl = fetch, timeoutMs = 5000, ...init } = {}) {
  const controller = new AbortController();
  if (init.signal?.aborted) controller.abort();
  else init.signal?.addEventListener('abort', () => controller.abort(), { once: true });
  const response = await withTimeout(
    Promise.resolve().then(() => fetchImpl(url, { ...init, signal: controller.signal })),
    timeoutMs, `HTTP timeout: ${url}`, () => controller.abort());
  return response;
}

export async function fetchJsonBounded(url, { fetchImpl = fetch, timeoutMs = 5000, ...init } = {}) {
  const controller = new AbortController();
  if (init.signal?.aborted) controller.abort();
  else init.signal?.addEventListener('abort', () => controller.abort(), { once: true });
  const response = await withTimeout(
    Promise.resolve().then(() => fetchImpl(url, { ...init, signal: controller.signal })),
    timeoutMs, `HTTP timeout: ${url}`, () => controller.abort());
  if (!response.ok) throw new Error(`HTTP ${response.status}: ${url}`);
  return await withTimeout(Promise.resolve().then(() => response.json()), timeoutMs,
    `HTTP JSON timeout: ${url}`, () => controller.abort());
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
    if (dependencies.some(name => !states.get(name)?.ok || !states.get(name)?.settled) ||
        step.shouldRun && !step.shouldRun(states)) {
      errors.skipped.push({ step: step.name });
      states.set(step.name, { ok: false, settled: true, skipped: true });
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
  writeFileImpl = writeFile, renameImpl = rename }) {
  const failurePath = `${output}/${name}-failure.json`;
  const evidenceErrors = [];
  let chain = Promise.resolve();
  let primary = null;
  const startedAt = new Date().toISOString();
  const writePayload = payload => {
    chain = chain.then(async () => {
      const controller = new AbortController();
      const temporary = `${failurePath}.${randomUUID()}.tmp`;
      try {
        await withTimeout((async () => {
          await writeFileImpl(temporary, JSON.stringify(payload, null, 2), { signal: controller.signal });
          if (controller.signal.aborted) return;
          await renameImpl(temporary, failurePath);
        })(), timeoutMs, 'Failure evidence write timeout', () => controller.abort());
      } catch (error) {
        evidenceErrors.push(String(error));
        console.error(`Не удалось записать ${failurePath}: ${error}`);
      }
    });
    return chain;
  };
  return {
    failurePath,
    evidenceErrors,
    async record(error, stage, extra = {}) {
      if (primary) return;
      primary = { runId, scenario: name, stage, error: String(error), message: error?.message ?? null,
        stack: error?.stack ?? null, recordedAt: new Date().toISOString(), ...extra };
      console.error(`Browser04 primary failure runId=${runId} scenario=${name} stage=${stage}: ${error}`);
      await writePayload({ ...primary, execution: { runId, scenario: name, startedAt, finishedAt: null } });
    },
    async finalize(extra = {}) {
      if (!primary) throw new Error('Primary failure is not recorded');
      await writePayload({ ...primary, ...extra, primary });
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
  return async signal => {
    await recorder.record(new Error(`External abort: ${signal}`), 'external-abort');
    onExit(1);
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
