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

export async function runCleanupSteps(steps, { timeoutMs = 5000 } = {}) {
  const errors = [];
  for (const step of steps) {
    const controller = new AbortController();
    try {
      await withTimeout(Promise.resolve().then(() => step.run(controller.signal)), step.timeoutMs ?? timeoutMs,
        `Cleanup timeout: ${step.name}`, () => controller.abort());
    } catch (error) {
      errors.push({ step: step.name, error: String(error) });
    }
  }
  return errors;
}
