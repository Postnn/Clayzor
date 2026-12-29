import { spawn, spawnSync } from 'node:child_process';
import { win32 as pathWin32 } from 'node:path';

function normalizeProfile(profile) {
  const normalized = pathWin32.normalize(profile).replaceAll('/', '\\').toLowerCase();
  return normalized.length > 1 ? normalized.replace(/\\+$/, '') : normalized;
}

function commandArguments(commandLine) {
  const args = [];
  let current = '', quoted = false, slashes = 0;
  const flush = () => {
    if (!current) return;
    args.push(current);
    current = '';
  };
  for (const character of commandLine) {
    if (character === '\\') { slashes++; continue; }
    if (character === '"') {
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
    current += '\\'.repeat(slashes);
    slashes = 0;
    current += character;
  }
  current += '\\'.repeat(slashes);
  flush();
  return args;
}

function profileArgument(commandLine) {
  const args = commandArguments(commandLine);
  const values = [];
  for (let index = 0; index < args.length; index++) {
    const argument = args[index].toLowerCase();
    if (argument === '--user-data-dir' && index + 1 < args.length) values.push(args[++index]);
    else if (argument.startsWith('--user-data-dir=')) values.push(args[index].slice('--user-data-dir='.length));
  }
  return values.length === 1 && values[0] ? normalizeProfile(values[0]) : null;
}

function taskkill(spawnImpl, id) {
  const child = spawnImpl('taskkill', ['/pid', String(id), '/t', '/f'], { stdio: 'ignore' });
  return new Promise(resolve => {
    child.once('error', error => resolve({ exitCode: null, error: String(error) }));
    child.once('exit', exitCode => resolve({ exitCode, error: null }));
  });
}

export async function stopOwnedChrome({ browser, browserExitPromise, profile, gracefulClose = null,
  spawnImpl = spawn, spawnSyncImpl = spawnSync,
  waitImpl = async (promise, timeout) => {
    let timer;
    return await Promise.race([promise, new Promise(resolve => { timer = setTimeout(() => resolve(null), timeout); })])
      .finally(() => clearTimeout(timer));
  } }) {
  const evidence = { chromePid: browser.pid, taskkillExitCode: null, taskkillError: null,
    gracefulStopAttempted: false, gracefulStopSucceeded: false, gracefulStopError: null,
    descendantStops: [], stalePidsSkipped: [], ownerValidationErrors: [], terminationErrors: [],
    chromeExitCode: null, chromeSignal: null, chromeError: null,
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
  const profileLiteral = profile.replaceAll("'", "''");
  const expectedProfile = normalizeProfile(profile);
  function inventory() {
    const query = spawnSyncImpl('powershell.exe', ['-NoProfile', '-Command',
      `$profile='${profileLiteral}'; $items=@(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -and $_.CommandLine.Contains($profile) } | Select-Object ProcessId,Name,CommandLine); [pscustomobject]@{items=$items} | ConvertTo-Json -Depth 3 -Compress`
    ], { encoding: 'utf8', timeout: 10000 });
    if (query.error) return { entries: [], error: String(query.error) };
    if (query.status !== 0) return { entries: [], error: query.stderr?.trim() || `PowerShell exit ${query.status}` };
    if (query.stderr?.trim()) return { entries: [], error: query.stderr.trim() };
    if (!query.stdout?.trim()) return { entries: [], error: 'Пустой ответ инвентаризации процессов' };
    try {
      const parsed = JSON.parse(query.stdout);
      if (!parsed || !Array.isArray(parsed.items)) return { entries: [], error: 'Некорректный ответ инвентаризации процессов' };
      const entries = parsed.items.map(item => ({ id: Number(item.ProcessId), name: item.Name, commandLine: item.CommandLine,
        profile: profileArgument(item.CommandLine) }));
      if (entries.some(item => !Number.isInteger(item.id) || item.id <= 0 || item.name.toLowerCase() !== 'chrome.exe' ||
          item.profile !== expectedProfile))
        return { entries: [], error: 'Инвентаризация содержит чужой процесс или PID' };
      return { entries, error: null };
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
  const root = initial.entries.find(item => item.id === browser.pid);
  if (!initial.error && browser.exitCode === null && browser.signalCode === null) {
    if (root) {
      const stopped = await taskkill(spawnImpl, browser.pid);
      evidence.taskkillExitCode = stopped.exitCode;
      evidence.taskkillError = stopped.error;
    } else {
      evidence.ownerValidationErrors.push('Корневой Chrome не подтверждён по PID и временному профилю');
    }
  }
  const exit = await waitImpl(browserExitPromise, 15000);
  evidence.chromeExitCode = exit?.chromeExitCode ?? null;
  evidence.chromeSignal = exit?.chromeSignal ?? null;
  evidence.chromeError = exit?.chromeError ?? null;
  if (!initial.error) {
    const remaining = inventory();
    if (!recordInventoryError(remaining)) {
      for (const item of remaining.entries) {
        const current = inventory();
        if (recordInventoryError(current)) break;
        if (!current.entries.some(candidate => candidate.id === item.id)) {
          evidence.stalePidsSkipped.push(item.id);
          continue;
        }
        evidence.descendantStops.push({ id: item.id, ...await taskkill(spawnImpl, item.id) });
      }
    }
  }
  const final = inventory();
  recordInventoryError(final);
  evidence.profileChromeProcessIds = final.entries.map(item => item.id);
  if (evidence.taskkillError) evidence.terminationErrors.push(evidence.taskkillError);
  if (evidence.taskkillExitCode !== null && evidence.taskkillExitCode !== 0 && evidence.taskkillExitCode !== 128)
    evidence.terminationErrors.push(`taskkill root exit ${evidence.taskkillExitCode}`);
  for (const stopped of evidence.descendantStops) {
    if (stopped.error || stopped.exitCode !== 0 && stopped.exitCode !== 128)
      evidence.terminationErrors.push(`taskkill descendant exit ${stopped.exitCode}: ${stopped.error || 'код ошибки'}`);
  }
  evidence.profileQueryError = evidence.ownerValidationErrors.join('; ') || null;
  evidence.chromeStopped = exit?.chromeExited === true && evidence.profileChromeProcessIds.length === 0 &&
    !evidence.profileQueryError && evidence.terminationErrors.length === 0 &&
    (evidence.taskkillExitCode === null || evidence.taskkillExitCode === 0 || evidence.taskkillExitCode === 128);
  evidence.stopFailure = !evidence.chromeStopped || Boolean(evidence.chromeError);
  return evidence;
}
