// SPDX-License-Identifier: AGPL-3.0-only
// Only genuine no-gain results qualify; errors and already-met targets do not.
export function compressionAdvice(result, request, pathCount) {
  if (!result || request?.custom || !Number.isSafeInteger(pathCount) || pathCount < 1) return null;
  const eligible = row => row && (row.status === 'unchanged' || row.saved === false)
    && row.target_status !== 'already' && (row.target_status === undefined || row.target_status === 'missed');
  if (Array.isArray(result.results)) {
    if (result.results.length !== pathCount) return null;
    const indices = result.results.flatMap((row, i) => eligible(row) && row.status === 'unchanged' ? [i] : []);
    return indices.length ? {indices, attempted: null, before: null, imageHint:indices.some(i=>result.results[i].large_image_hint===true)} : null;
  }
  if (pathCount !== 1 || !eligible(result) || result.saved !== false) return null;
  const before = Number.isSafeInteger(result.before) && result.before > 0 ? result.before : null;
  const attempted = before !== null && Number.isSafeInteger(result.attempted_bytes)
    && result.attempted_bytes >= before ? result.attempted_bytes : null;
  return {indices:[0],before,attempted,imageHint:result.large_image_hint===true};
}
export function advicePaths(paths, advice) {
  if (!Array.isArray(paths) || !Array.isArray(advice?.indices)) return [];
  return [...new Set(advice.indices)].filter(i => Number.isInteger(i) && i >= 0 && i < paths.length).map(i => paths[i]);
}
