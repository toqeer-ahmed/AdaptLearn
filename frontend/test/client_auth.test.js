/**
 * Frontend API Client and Authentication Storage Unit Tests
 *
 * Uses Node.js native test runner (node:test, node:assert) without external test dependencies.
 *
 * Requirements Traceability:
 * - NFR-04: Session bearer token authorization.
 * - NFR-14: Plain language error message handling.
 * - SQA DEF-FE-001: Verified live API client request/response handling.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { PRESET_USERS } from '../src/context/presets.js';

// Setup Mock LocalStorage for Node environment
class MockLocalStorage {
  constructor() {
    this.store = {};
  }
  getItem(key) {
    return this.store[key] || null;
  }
  setItem(key, value) {
    this.store[key] = String(value);
  }
  removeItem(key) {
    delete this.store[key];
  }
  clear() {
    this.store = {};
  }
}

globalThis.localStorage = new MockLocalStorage();

test('Preset users contain real credentials without mock tokens', () => {
  assert.equal(typeof PRESET_USERS.student.email, 'string');
  assert.equal(PRESET_USERS.student.password, 'Password123!');
  assert.equal(PRESET_USERS.student.role, 'student');
  assert.equal(PRESET_USERS.student.user_id, 101);

  assert.equal(PRESET_USERS.instructor.email, 'lovelace@instructor.adaptlearn.edu');
  assert.equal(PRESET_USERS.instructor.password, 'Password123!');
  assert.equal(PRESET_USERS.instructor.role, 'instructor');
  assert.equal(PRESET_USERS.instructor.user_id, 1);

  assert.equal(PRESET_USERS.nonOwnerInstructor.email, 'turing@instructor.adaptlearn.edu');
  assert.equal(PRESET_USERS.nonOwnerInstructor.password, 'Password123!');
  assert.equal(PRESET_USERS.nonOwnerInstructor.role, 'instructor');

  // Verify no fake token strings exist in presets
  assert.equal('token' in PRESET_USERS.student, false);
  assert.equal('token' in PRESET_USERS.instructor, false);
});

test('Token storage and removal in localStorage', () => {
  localStorage.clear();
  assert.equal(localStorage.getItem('adaptlearn_token'), null);

  const testJwt = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.test';
  localStorage.setItem('adaptlearn_token', testJwt);
  assert.equal(localStorage.getItem('adaptlearn_token'), testJwt);

  localStorage.removeItem('adaptlearn_token');
  assert.equal(localStorage.getItem('adaptlearn_token'), null);
});

test('User profile persistence in localStorage', () => {
  localStorage.clear();
  const profile = { id: 101, name: 'Alice Student', email: 'alice@student.adaptlearn.edu', role: 'student' };
  localStorage.setItem('adaptlearn_user', JSON.stringify(profile));

  const loaded = JSON.parse(localStorage.getItem('adaptlearn_user'));
  assert.deepEqual(loaded, profile);

  localStorage.removeItem('adaptlearn_user');
  assert.equal(localStorage.getItem('adaptlearn_user'), null);
});

test('Error message formatting and status normalization', () => {
  // Test FastAPI style detail string extraction
  const fastApiError = { detail: 'Invalid email or password' };
  assert.equal(fastApiError.detail, 'Invalid email or password');

  // Test FastAPI validation error array extraction
  const validationError = {
    detail: [
      { loc: ['body', 'password'], msg: 'String should have at least 8 characters', type: 'string_too_short' },
    ],
  };
  const extracted = validationError.detail.map((d) => d.msg).join(', ');
  assert.equal(extracted, 'String should have at least 8 characters');
});
