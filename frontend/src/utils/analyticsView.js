/**
 * View helpers for the instructor analytics page.
 *
 * They map the field names of GET /api/v1/courses/{id}/analytics/student-roster
 * and /analytics/questions to what the page displays.
 */
import { formatScore } from './progressView.js';

/** A roster student's per-topic mastery, each with a hover label such as "Arrays: 100%". */
export function rosterTopics(student) {
  return (student?.topic_masteries ?? []).map((t) => ({
    ...t,
    title: `${t.topic_name}: ${formatScore(t.score)}`,
  }));
}

/** One row of the question statistics table; a missing percentage shows a dash. */
export function questionStatRow(q) {
  const pct = q.correct_percentage;
  const hasPct = typeof pct === 'number' && !Number.isNaN(pct);
  let band = 'low';
  if (hasPct && pct >= 70) {
    band = 'high';
  } else if (hasPct && pct >= 40) {
    band = 'medium';
  }
  return {
    statement: q.question_text,
    timesAnswered: q.times_answered,
    correctCount: q.correct_count,
    percentLabel: hasPct ? `${pct.toFixed(1)}%` : '—',
    band,
  };
}
