/**
 * System diagnostics view-model tests.
 *
 * Defect: the health badge checked `status === 'ok'`, but GET /health returns
 * `{"status": "healthy", ...}`, so the badge showed "CHECKING" while the backend was online.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { healthBadge } from '../src/utils/healthView.js';

test('healthBadge shows ONLINE for the real /health response', () => {
  const badge = healthBadge({ status: 'healthy', project: 'AdaptLearn' }, null);
  assert.equal(badge.label, '● ONLINE');
  assert.equal(badge.className, 'badge-success');
});

test('healthBadge shows OFFLINE when the ping failed', () => {
  assert.equal(healthBadge(null, 'Network error').label, '● OFFLINE');
});

test('healthBadge shows CHECKING before any answer', () => {
  assert.equal(healthBadge(null, null).label, 'CHECKING');
});
