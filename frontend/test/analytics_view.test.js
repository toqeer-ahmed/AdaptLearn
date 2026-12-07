/**
 * Instructor analytics view-model tests.
 *
 * Requirements Traceability:
 * - FR-22: Student roster with per-topic mastery.
 * - FR-24: Question statistics (times answered, percentage correct).
 * Defect: the analytics page read `student.topics`, `mastery_score`, `percentage_correct`,
 * `total_attempts`, `correct_attempts` and `statement`, but the API returns
 * `topic_masteries`, `score`, `correct_percentage`, `times_answered`, `correct_count`
 * and `question_text`. The roster cells were empty and opening Question Performance
 * Stats crashed the page (TypeError on `percentage_correct.toFixed`).
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { questionStatRow, rosterTopics } from '../src/utils/analyticsView.js';

// Shapes returned by GET /api/v1/courses/{id}/analytics/* (captured from the live API).
const rosterStudent = {
  student_id: 101,
  student_name: 'Student 101',
  topic_masteries: [{ topic_id: 1, topic_name: 'Arrays', score: 1.0, mastery_level: 'Proficient' }],
};
const questionStat = {
  question_id: 1,
  question_text: 'Index of the first element in an array?',
  topic_id: 1,
  topic_name: 'Arrays',
  difficulty: 'Easy',
  times_answered: 4,
  correct_count: 3,
  correct_percentage: 75.0,
};

test('rosterTopics reads topic_masteries and labels each with its score', () => {
  const topics = rosterTopics(rosterStudent);
  assert.equal(topics.length, 1);
  assert.equal(topics[0].topic_name, 'Arrays');
  assert.equal(topics[0].mastery_level, 'Proficient');
  assert.equal(topics[0].title, 'Arrays: 100%');
});

test('rosterTopics tolerates a student with no topic data', () => {
  assert.deepEqual(rosterTopics({ student_id: 102 }), []);
});

test('questionStatRow maps the question statistics API fields', () => {
  const row = questionStatRow(questionStat);
  assert.equal(row.statement, 'Index of the first element in an array?');
  assert.equal(row.timesAnswered, 4);
  assert.equal(row.correctCount, 3);
  assert.equal(row.percentLabel, '75.0%');
  assert.equal(row.band, 'high');
});

test('questionStatRow never throws on a missing percentage (zero answers)', () => {
  const row = questionStatRow({ ...questionStat, times_answered: 0, correct_count: 0, correct_percentage: undefined });
  assert.equal(row.percentLabel, '—');
  assert.equal(row.band, 'low');
});

test('questionStatRow bands: >=70 high, >=40 medium, else low', () => {
  assert.equal(questionStatRow({ ...questionStat, correct_percentage: 40 }).band, 'medium');
  assert.equal(questionStatRow({ ...questionStat, correct_percentage: 39.9 }).band, 'low');
});
