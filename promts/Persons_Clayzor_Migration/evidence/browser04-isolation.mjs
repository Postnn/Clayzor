import { isDeepStrictEqual } from 'node:util';

const stages = {
  preflight: { completed: false, allowOpen: false, requireAttempt: false },
  sealed: { completed: false, allowOpen: true, requireAttempt: false },
  postflight: { completed: true, allowOpen: false, requireAttempt: true },
  completed: { completed: true, allowOpen: false, requireAttempt: true },
  final: { completed: true, allowOpen: false, requireAttempt: true }
};

function requireCondition(condition, message) {
  if (!condition) throw new Error(message);
}

export function validateIsolationSnapshot(manifest, stage) {
  const rule = stages[stage];
  requireCondition(rule, `Неизвестная стадия изоляции: ${stage}`);
  requireCondition(manifest && typeof manifest === 'object' && !Array.isArray(manifest), `Нет снимка изоляции: ${stage}`);
  requireCondition(manifest.isolated === true && manifest.requiredTransports === true, `${stage}: изоляция`);
  requireCondition(manifest.transport === 'Browser04GuardedConnection(ScriptedConnection)', `${stage}: transport`);
  requireCondition(manifest.recipientPolicy === 'loopback-only' && manifest.serverSettings === 'in-memory', `${stage}: recipients`);
  requireCondition(Array.isArray(manifest.backgroundOperations) && manifest.backgroundOperations.length === 11, `${stage}: backgroundOperations`);
  requireCondition(JSON.stringify(manifest.transportTypes) === JSON.stringify(['Browser04GuardedConnection']), `${stage}: transportTypes`);
  requireCondition(JSON.stringify(manifest.loggingProviders) === JSON.stringify(['ConsoleLoggerProvider']), `${stage}: loggingProviders`);
  requireCondition(Array.isArray(manifest.unknownCommands) && manifest.unknownCommands.length === 0, `${stage}: unknownCommands`);
  requireCondition(Array.isArray(manifest.blockedTransports) && manifest.blockedTransports.length === 0, `${stage}: blockedTransports`);
  requireCondition(!Object.hasOwn(manifest, 'realSqlConnections') && !Object.hasOwn(manifest, 'realRecipientCalls'), `${stage}: real recipients`);
  for (const field of ['backgroundOperationsPending', 'openConnectionsAtSeal', 'forcedConnectionCloses',
    'connectionAttempts', 'preferenceLoads', 'preferenceSaves', 'openConnections']) {
    requireCondition(Number.isInteger(manifest[field]) && manifest[field] >= 0, `${stage}.${field}`);
  }
  requireCondition(manifest.postflightCompleted === rule.completed, `${stage}.postflightCompleted`);
  requireCondition(manifest.backgroundOperationsPending === 0, `${stage}.backgroundOperationsPending`);
  requireCondition(rule.allowOpen || manifest.openConnections === 0, `${stage}.openConnections`);
  requireCondition(!rule.requireAttempt || manifest.connectionAttempts >= 1, `${stage}.connectionAttempts`);
  return true;
}

export function validateStopEvidence(stop) {
  requireCondition(stop && typeof stop === 'object' && !Array.isArray(stop), 'Нет stopEvidence');
  requireCondition(stop.stopFailure === false && stop.chromeStopped === true && stop.chromeExited === true, 'Chrome не остановлен');
  requireCondition(stop.chromeError === null, 'Ошибка Chrome');
  requireCondition(stop.chromeExitCode === 0, 'Код выхода Chrome');
  requireCondition(Object.hasOwn(stop, 'chromeSignal') && stop.chromeSignal === null, 'Сигнал Chrome');
  requireCondition(stop.profileQueryError === null && Array.isArray(stop.ownerValidationErrors) && stop.ownerValidationErrors.length === 0, 'Владелец Chrome');
  requireCondition(stop.taskkillError === null && stop.taskkillExitCode === null, 'Принудительное завершение');
  requireCondition(Array.isArray(stop.terminationErrors) && stop.terminationErrors.length === 0, 'Ошибки завершения');
  requireCondition(stop.gracefulStopAttempted === true && stop.gracefulStopSucceeded === true && stop.gracefulStopError === null, 'Browser.close');
  requireCondition(Array.isArray(stop.profileChromeProcessIds) && stop.profileChromeProcessIds.length === 0, 'Процессы профиля');
  requireCondition(Array.isArray(stop.descendantStops), 'descendantStops');
  for (const descendant of stop.descendantStops) {
    requireCondition(Number.isInteger(descendant.exitCode) && [0, 128].includes(descendant.exitCode) && descendant.error === null, 'Дочерний процесс');
  }
  return true;
}

export function validateCompletionEvidence({ final, observations, stopEvidence, cleanupSkipped }) {
  validateIsolationSnapshot(final, 'final');
  validateStopEvidence(stopEvidence);
  requireCondition(Array.isArray(observations) && observations.length === 40, 'Нужны 40 наблюдений postflight');
  for (const [index, observation] of observations.entries()) {
    const phase = index < 20 ? 'sealed' : 'completed';
    requireCondition(observation.phase === phase, `Фаза наблюдения ${index}`);
    validateIsolationSnapshot(observation.snapshot, phase);
  }
  const last = observations.at(-1);
  requireCondition(isDeepStrictEqual(last.snapshot, final), 'Final не совпадает с последним наблюдением');
  requireCondition(Array.isArray(cleanupSkipped) && cleanupSkipped.length === 0, 'Обязательная очистка пропущена');
  return true;
}
