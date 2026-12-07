/**
 * Student dashboard view-model tests.
 *
 * Requirements Traceability:
 * - FR-17, FR-21: Student dashboard shows per-topic mastery and course completion.
 * - FR-18, FR-19: Recommendations show mastery level and score.
 * Defect: the dashboard read `progress.topics` / `mastery_score` / `response_count`,
 * but GET /courses/{id}/progress returns `topic_breakdown` with `score`, so the
 * mastery table was empty ("0 of 0 topics mastered") and scores showed "NaN%".
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { formatScore, summarizeTopics } from '../src/utils/progressView.js';

// Shape returned by GET /api/v1/courses/{id}/progress (captured from the live API).
const progressResponse = {
  course_id: 1,
  student_id: 101,
  completion_percentage: 33.3,
  topic_breakdown: [
    { topic_id: 1, topic_name: 'Arrays', score: 1.0, mastery_level: 'Proficient' },
    { topic_id: 2, topic_name: 'Linked Lists', score: 0.0, mastery_level: 'Not Assessed' },
    { topic_id: 3, topic_name: 'Trees', score: 0.0, mastery_level: 'Not Assessed' },
  ],
};

test('summarizeTopics reads topic_breakdown from the progress API', () => {
  const summary = summarizeTopics(progressResponse);
  assert.equal(summary.total, 3);
  assert.equal(summary.mastered, 1);
  assert.deepEqual(summary.rows.map((r) => r.topic_name), ['Arrays', 'Linked Lists', 'Trees']);
});

test('summarizeTopics handles a missing or empty breakdown', () => {
  assert.deepEqual(summarizeTopics({}), { total: 0, mastered: 0, rows: [] });
  assert.deepEqual(summarizeTopics(null), { total: 0, mastered: 0, rows: [] });
});

test('formatScore turns the API score (0..1) into a percentage', () => {
  assert.equal(formatScore(1.0), '100%');
  assert.equal(formatScore(0.6667, 1), '66.7%');
  assert.equal(formatScore(0), '0%');
});

test('formatScore never renders NaN for a missing score', () => {
  assert.equal(formatScore(undefined), '—');
  assert.equal(formatScore(null), '—');
});
