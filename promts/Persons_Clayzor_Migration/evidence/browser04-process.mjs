import { spawn, spawnSync } from 'node:child_process';

function taskkill(spawnImpl, id) {
  const child = spawnImpl('taskkill', ['/pid', String(id), '/t', '/f'], { stdio: 'ignore' });
  return new Promise(resolve => {
    child.once('error', error => resolve({ exitCode: null, error: String(error) }));
    child.once('exit', exitCode => resolve({ exitCode, error: null }));
  });
}

export async function stopOwnedChrome({ browser, browserExitPromise, profile,
  spawnImpl = spawn, spawnSyncImpl = spawnSync,
  waitImpl = async (promise, timeout) => {
    let timer;
    return await Promise.race([promise, new Promise(resolve => { timer = setTimeout(() => resolve(null), timeout); })])
      .finally(() => clearTimeout(timer));
  } }) {
  const evidence = { chromePid: browser.pid, taskkillExitCode: null, taskkillError: null,
    descendantStops: [], stalePidsSkipped: [], ownerValidationErrors: [],
    chromeExitCode: null, chromeSignal: null, chromeError: null,
    chromeStopped: false, profileChromeProcessIds: [], profileQueryError: null };
  const profileLiteral = profile.replaceAll("'", "''");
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
      const entries = parsed.items.map(item => ({ id: Number(item.ProcessId), name: item.Name, commandLine: item.CommandLine }));
      if (entries.some(item => !Number.isInteger(item.id) || item.id <= 0 || item.name !== 'chrome.exe' ||
          typeof item.commandLine !== 'string' || !item.commandLine.includes(profile)))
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
  evidence.profileQueryError = evidence.ownerValidationErrors.join('; ') || null;
  evidence.chromeStopped = exit?.chromeExited === true && evidence.profileChromeProcessIds.length === 0 &&
    !evidence.profileQueryError && (evidence.taskkillExitCode === null || evidence.taskkillExitCode === 0);
  evidence.stopFailure = !evidence.chromeStopped || evidence.taskkillError || evidence.chromeError ||
    evidence.taskkillExitCode !== null && evidence.taskkillExitCode !== 0 ||
    evidence.descendantStops.some(item => item.error);
  return evidence;
}
