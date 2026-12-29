export function resolvePrintOutcome(before, after) {
  const frameWindowId = after.frameWindowId;
  const afterprintEventCount = after.afterprintEventCount;
  const afterprintObserved = Number.isInteger(afterprintEventCount) &&
    afterprintEventCount > before.afterprintEventCount &&
    Array.isArray(after.afterprintWindowIds) && after.afterprintWindowIds.length > 0 &&
    after.afterprintWindowIds.every(id => id === before.frameWindowId);
  const cleanupObserved = !after.frameConnected && !after.sourceRootPresent && after.listenerCount === 0;
  const alive = after.frameConnected && after.sourceRootPresent && after.listenerCount === before.listenerCount;
  const completed = cleanupObserved && afterprintObserved;
  return {
    ...after,
    frameWindowId,
    afterprintEventCount,
    afterprintObserved,
    cleanupObserved,
    completed,
    completionStatus: alive ? 'active' : completed ? 'completed' : 'uncertain'
  };
}

export function assertPrintOutcome(before, after, parentClassRestored) {
  const alive = after.frameConnected && after.sourceRootPresent && after.listenerCount === before.listenerCount;
  if ((!alive && !after.completed) || !parentClassRestored) {
    const error = new Error(`PDF: нет afterprint активного iframe B: ${JSON.stringify({ before, after })}`);
    error.code = 'BROWSER04_PRINT_COMPLETION_UNKNOWN';
    throw error;
  }
}
