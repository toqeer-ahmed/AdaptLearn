/**
 * View helpers for the student dashboard.
 *
 * They map GET /api/v1/courses/{id}/progress (which returns `topic_breakdown`
 * with a 0..1 `score` per topic) to what the dashboard displays.
 */

/** Per-topic rows plus how many topics are Proficient. */
export function summarizeTopics(progress) {
  const rows = progress?.topic_breakdown ?? [];
  return {
    total: rows.length,
    mastered: rows.filter((t) => t.mastery_level === 'Proficient').length,
    rows,
  };
}

/** Format a 0..1 score as a percentage; a missing score shows a dash, never "NaN%". */
export function formatScore(score, decimals = 0) {
  if (typeof score !== 'number' || Number.isNaN(score)) {
    return '—';
  }
  return `${Number((score * 100).toFixed(decimals))}%`;
}
