import { spawnSync } from 'node:child_process';
import { win32 as pathWin32 } from 'node:path';

function normalizeProfile(profile) {
  const normalized = pathWin32.normalize(profile).replaceAll('/', '\\').toLowerCase();
  return normalized.length > 1 ? normalized.replace(/\\+$/, '') : normalized;
}

function commandArguments(commandLine) {
  const args = [];
  let current = '', quoted = false, slashes = 0, started = false;
  const flush = () => {
    if (!started) return;
    args.push(current);
    current = '';
    started = false;
  };
  for (const character of commandLine) {
    if (character === '\\') { slashes++; started = true; continue; }
    if (character === '"') {
      started = true;
      current += '\\'.repeat(Math.floor(slashes / 2));
      if (slashes % 2) current += '"';
      else quoted = !quoted;
      slashes = 0;
      continue;
    }
    if (/\s/.test(character) && !quoted) {
      current += '\\'.repeat(slashes);
      slashes = 0;
      flush();
      continue;
    }
    started = true;
    current += '\\'.repeat(slashes);
    slashes = 0;
    current += character;
  }
  current += '\\'.repeat(slashes);
  flush();
  return { args, unterminatedQuote: quoted };
}

function profileArgument(commandLine) {
  const { args, unterminatedQuote } = commandArguments(commandLine);
  if (unterminatedQuote) return { state: 'invalid', value: null };
  const values = [];
  for (let index = 0; index < args.length; index++) {
    const argument = args[index].toLowerCase();
    if (argument === '--') break;
    const match = argument.match(/^(?:--|-|\/)(?:user-data-dir)(?:=(.*))?$/i);
    if (!match) continue;
    if (match[1] !== undefined) {
      if (!match[1]) return { state: 'invalid', value: null };
      values.push(match[1]);
      continue;
    }
    if (index + 1 >= args.length || !args[index + 1] || args[index + 1].startsWith('--'))
      return { state: 'invalid', value: null };
    values.push(args[++index]);
  }
  if (values.length > 1) return { state: 'invalid', value: null };
  return values.length === 1
    ? { state: 'value', value: normalizeProfile(values[0]) }
    : { state: 'none', value: null };
}

export async function stopOwnedChrome({ browser, browserExitPromise, profile, gracefulClose = null,
  spawnSyncImpl = spawnSync,
  waitImpl = async (promise, timeout) => {
    let timer;
    return await Promise.race([promise, new Promise(resolve => { timer = setTimeout(() => resolve(null), timeout); })])
      .finally(() => clearTimeout(timer));
  } }) {
  const evidence = { chromePid: browser.pid, taskkillExitCode: null, taskkillError: null,
    gracefulStopAttempted: false, gracefulStopSucceeded: false, gracefulStopError: null,
    descendantStops: [], stalePidsSkipped: [], ownerValidationErrors: [], terminationErrors: [],
    chromeExited: false, chromeExitCode: null, chromeSignal: null, chromeError: null,
    chromeStopped: false, profileChromeProcessIds: [], profileQueryError: null };
  if (gracefulClose) {
    evidence.gracefulStopAttempted = true;
    try {
      await gracefulClose();
      evidence.gracefulStopSucceeded = true;
    } catch (error) {
      evidence.gracefulStopError = String(error);
    }
  }
  const expectedProfile = normalizeProfile(profile);
  const profileHint = expectedProfile;
  function inventory() {
    const query = spawnSyncImpl('powershell.exe', ['-NoProfile', '-Command',
      "$items=@(Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Select-Object ProcessId,Name,CommandLine,CreationDate); [pscustomobject]@{items=$items} | ConvertTo-Json -Depth 3 -Compress"
    ], { encoding: 'utf8', timeout: 10000 });
    if (query.error) return { entries: [], error: String(query.error) };
    if (query.status !== 0) return { entries: [], error: query.stderr?.trim() || `PowerShell exit ${query.status}` };
    if (query.stderr?.trim()) return { entries: [], error: query.stderr.trim() };
    if (!query.stdout?.trim()) return { entries: [], error: 'Пустой ответ инвентаризации процессов' };
    try {
      const parsed = JSON.parse(query.stdout);
      if (!parsed || !Array.isArray(parsed.items)) return { entries: [], error: 'Некорректный ответ инвентаризации процессов' };
      const entries = [];
      const errors = [];
      for (const item of parsed.items) {
        const id = Number(item.ProcessId);
        if (!Number.isInteger(id) || id <= 0 || typeof item.Name !== 'string' ||
            item.Name.toLowerCase() !== 'chrome.exe' || typeof item.CommandLine !== 'string')
          return { entries: [], error: 'Некорректная запись инвентаризации процессов' };
        const argument = profileArgument(item.CommandLine);
        if (argument.state === 'value' && argument.value === expectedProfile)
          entries.push({ id, name: item.Name, commandLine: item.CommandLine, creationDate: item.CreationDate ?? null });
        else if (argument.state !== 'value' && item.CommandLine.toLowerCase().replaceAll('/', '\\').includes(profileHint))
          errors.push(`Неоднозначный профиль процесса PID ${id}`);
      }
      return { entries, error: errors.join('; ') || null };
    } catch (error) {
      return { entries: [], error: String(error) };
    }
  }
  function recordInventoryError(result) {
    if (result.error) evidence.ownerValidationErrors.push(result.error);
    return result.error;
  }
  const initial = inventory();
  recordInventoryError(initial);
  if (initial.entries.length && !evidence.gracefulStopSucceeded)
    evidence.ownerValidationErrors.push('Принадлежность процессов конкретному запуску не подтверждена; taskkill отключён');
  const exit = await waitImpl(browserExitPromise, 15000);
  evidence.chromeExited = exit?.chromeExited === true;
  evidence.chromeExitCode = exit?.chromeExitCode ?? null;
  evidence.chromeSignal = exit?.chromeSignal ?? null;
  evidence.chromeError = exit?.chromeError ?? null;
  if (!evidence.chromeExited) evidence.terminationErrors.push('Выход Chrome не подтверждён');
  if (evidence.chromeExitCode !== null && evidence.chromeExitCode !== 0)
    evidence.terminationErrors.push(`Chrome exit ${evidence.chromeExitCode}`);
  if (evidence.chromeSignal !== null) evidence.terminationErrors.push(`Chrome signal ${evidence.chromeSignal}`);
  if (!evidence.gracefulStopSucceeded) evidence.terminationErrors.push('Browser.close не подтверждён');
  const final = inventory();
  recordInventoryError(final);
  evidence.profileChromeProcessIds = final.entries.map(item => item.id);
  evidence.stalePidsSkipped = initial.entries.map(item => item.id)
    .filter(id => !evidence.profileChromeProcessIds.includes(id));
  if (final.entries.length)
    evidence.terminationErrors.push('Остались процессы временного профиля; taskkill отключён');
  evidence.profileQueryError = evidence.ownerValidationErrors.join('; ') || null;
  evidence.chromeStopped = evidence.chromeExited && evidence.chromeExitCode === 0 && evidence.chromeSignal === null &&
    evidence.gracefulStopSucceeded && evidence.profileChromeProcessIds.length === 0 &&
    !evidence.profileQueryError && evidence.terminationErrors.length === 0 && !evidence.chromeError;
  evidence.stopFailure = !evidence.chromeStopped;
  return evidence;
}
