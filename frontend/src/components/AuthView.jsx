import { useState } from 'react';
import { useAuth } from '../context/useAuth';
import { PRESET_USERS } from '../context/presets';

export function AuthView() {
  const { user, isAuthenticated, login, register, logout, switchPreset, loading, error } = useAuth();
  const [mode, setMode] = useState('login'); // 'login' or 'register'

  // Registration Form State (FR-01, Decision D5)
  const [regForm, setRegForm] = useState({
    name: '',
    email: '',
    password: '',
    role: 'Student',
  });

  // Login Form State (FR-02)
  const [loginForm, setLoginForm] = useState({
    email: '',
    password: '',
  });

  const [validationErrors, setValidationErrors] = useState({});
  const [actionSuccess, setActionSuccess] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const validateRegistration = () => {
    const errors = {};
    const trimmedName = regForm.name.trim();
    if (!trimmedName || trimmedName.length < 1 || trimmedName.length > 100) {
      errors.name = 'Name must be between 1 and 100 characters (Decision D5)';
    }
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!regForm.email || !emailRegex.test(regForm.email) || regForm.email.length > 254) {
      errors.email = 'Valid email address required (max 254 characters)';
    }
    if (!regForm.password || regForm.password.length < 8 || regForm.password.length > 72) {
      errors.password = 'Password must be between 8 and 72 characters (bcrypt limit, Decision D5)';
    }
    return errors;
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setActionSuccess(null);
    const errors = validateRegistration();
    setValidationErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setSubmitting(true);
    try {
      await register({
        name: regForm.name.trim(),
        email: regForm.email.trim().toLowerCase(),
        password: regForm.password,
        role: regForm.role.toLowerCase(),
      });
      setActionSuccess('Account successfully registered! Authenticated via signed JWT token.');
      setRegForm({ name: '', email: '', password: '', role: 'Student' });
    } catch {
      // Error is handled via AuthContext
    } finally {
      setSubmitting(false);
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setActionSuccess(null);
    if (!loginForm.email.trim() || !loginForm.password) {
      setValidationErrors({ login: 'Both email and password are required' });
      return;
    }
    setValidationErrors({});

    setSubmitting(true);
    try {
      await login(loginForm.email.trim().toLowerCase(), loginForm.password);
      setActionSuccess('Successfully logged in! Session token saved to localStorage.');
      setLoginForm({ email: '', password: '' });
    } catch {
      // Error is handled via AuthContext
    } finally {
      setSubmitting(false);
    }
  };

  const handleQuickLogin = async (presetKey) => {
    setActionSuccess(null);
    setValidationErrors({});
    try {
      await switchPreset(presetKey);
      setActionSuccess(`Authenticated as ${PRESET_USERS[presetKey].name} via live backend JWT!`);
    } catch {
      // Error caught by context
    }
  };

  return (
    <div className="view-container">
      <div className="view-header">
        <div>
          <h2 className="view-title">User Accounts &amp; Authentication (Module 1)</h2>
          <p className="view-subtitle">
            User registration, salted bcrypt credentials, signed JWT token issuance, and role-based permissions (FR-01, FR-02, NFR-03, NFR-04, NFR-05).
          </p>
        </div>
      </div>

      {/* Backend Integration Live Banner */}
      <div className="alert alert-success" role="alert">
        <div className="status-banner-header">
          <span className="indicator active"></span>
          <strong>Backend Integration Status: Real Authentication Active (FastAPI / Auth Engine)</strong>
        </div>
        <p className="status-banner-text">
          User registration (<code>POST /api/v1/auth/register</code>) and JWT issuance (<code>POST /api/v1/auth/login</code>)
          are fully operational and connected to SQLite with salted bcrypt hashing and cryptographic token validation.
          Course creation and student enrollment remain pending Hiba&apos;s upstream M1 module.
        </p>
      </div>

      {/* Authenticated User Status Card */}
      {isAuthenticated && user && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">👤 Active Authenticated Session</h3>
            <span className={`role-badge ${user.role || 'student'}`}>
              {(user.role || 'student').toUpperCase()}
            </span>
          </div>

          <div className="auth-profile-grid">
            <div className="profile-field">
              <span className="profile-label">Full Name:</span>
              <span className="profile-value">{user.name}</span>
            </div>
            <div className="profile-field">
              <span className="profile-label">Email Address:</span>
              <span className="profile-value">{user.email}</span>
            </div>
            <div className="profile-field">
              <span className="profile-label">User ID:</span>
              <span className="profile-value">#{user.id}</span>
            </div>
            <div className="profile-field">
              <span className="profile-label">Security Protocol:</span>
              <span className="profile-value">Signed Cryptographic JWT (HS256)</span>
            </div>
          </div>

          <div className="form-actions" style={{ marginTop: '1rem' }}>
            <button onClick={logout} className="btn-secondary">
              Sign Out of Current Account
            </button>
          </div>
        </div>
      )}

      {/* Quick Login / Persona Switcher */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">⚡ Quick Persona Authentication (Seeded Database Accounts)</h3>
          <span className="badge badge-info">1-Click Real Backend Login</span>
        </div>
        <p className="card-description">
          Authenticate directly against the FastAPI backend using verified seeded credentials.
          Each button executes a real <code>POST /api/v1/auth/login</code> request:
        </p>
        <div className="persona-buttons-grid">
          <button
            className={`btn-persona ${user?.id === 101 ? 'active' : ''}`}
            onClick={() => handleQuickLogin('student')}
            disabled={loading || submitting}
          >
            <strong>🎓 Alice Student (ID: 101)</strong>
            <span>{PRESET_USERS.student.description}</span>
          </button>
          <button
            className={`btn-persona ${user?.id === 1 ? 'active' : ''}`}
            onClick={() => handleQuickLogin('instructor')}
            disabled={loading || submitting}
          >
            <strong>👨‍🏫 Prof. Ada Lovelace (ID: 1)</strong>
            <span>{PRESET_USERS.instructor.description}</span>
          </button>
          <button
            className={`btn-persona ${user?.id === 2 ? 'active' : ''}`}
            onClick={() => handleQuickLogin('nonOwnerInstructor')}
            disabled={loading || submitting}
          >
            <strong>👩‍🏫 Prof. Alan Turing (ID: 2)</strong>
            <span>{PRESET_USERS.nonOwnerInstructor.description}</span>
          </button>
        </div>
      </div>

      {/* Login & Registration Forms Card */}
      <div className="card">
        <div className="sub-nav-tabs" role="tablist">
          <button
            role="tab"
            aria-selected={mode === 'login'}
            className={`sub-nav-tab ${mode === 'login' ? 'active' : ''}`}
            onClick={() => {
              setMode('login');
              setValidationErrors({});
              setActionSuccess(null);
            }}
          >
            🔑 User Login (FR-02)
          </button>
          <button
            role="tab"
            aria-selected={mode === 'register'}
            className={`sub-nav-tab ${mode === 'register' ? 'active' : ''}`}
            onClick={() => {
              setMode('register');
              setValidationErrors({});
              setActionSuccess(null);
            }}
          >
            📝 User Registration (FR-01)
          </button>
        </div>

        {/* Global Error Banner */}
        {error && (
          <div className="alert alert-error" role="alert">
            <strong>Authentication Error:</strong> {error}
          </div>
        )}

        {/* Success Banner */}
        {actionSuccess && (
          <div className="alert alert-success" role="alert">
            <strong>Success:</strong> {actionSuccess}
          </div>
        )}

        {mode === 'login' ? (
          <form onSubmit={handleLogin} className="auth-form" noValidate>
            <div className="form-group">
              <label htmlFor="login-email">Email Address:</label>
              <input
                id="login-email"
                type="email"
                value={loginForm.email}
                onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })}
                className="form-input"
                placeholder="e.g. alice@student.adaptlearn.edu"
                required
                disabled={submitting || loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="login-password">Password:</label>
              <input
                id="login-password"
                type="password"
                value={loginForm.password}
                onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                className="form-input"
                placeholder="Enter password (e.g. Password123!)"
                required
                disabled={submitting || loading}
              />
            </div>

            {validationErrors.login && (
              <span className="error-text">{validationErrors.login}</span>
            )}

            <button
              type="submit"
              className="btn-primary"
              disabled={submitting || loading}
            >
              {submitting || loading ? 'Authenticating with Backend...' : 'Log In (POST /api/v1/auth/login)'}
            </button>
          </form>
        ) : (
          <form onSubmit={handleRegister} className="auth-form" noValidate>
            <div className="form-group">
              <label htmlFor="reg-name">Full Name (1–100 characters):</label>
              <input
                id="reg-name"
                type="text"
                value={regForm.name}
                onChange={(e) => setRegForm({ ...regForm, name: e.target.value })}
                className={`form-input ${validationErrors.name ? 'input-error' : ''}`}
                placeholder="e.g. Toqeer Ahmed"
                required
                disabled={submitting || loading}
              />
              {validationErrors.name && (
                <span className="error-text">{validationErrors.name}</span>
              )}
            </div>

            <div className="form-group">
              <label htmlFor="reg-email">Email Address (&le; 254 characters):</label>
              <input
                id="reg-email"
                type="email"
                value={regForm.email}
                onChange={(e) => setRegForm({ ...regForm, email: e.target.value })}
                className={`form-input ${validationErrors.email ? 'input-error' : ''}`}
                placeholder="e.g. toqeer@adaptlearn.edu"
                required
                disabled={submitting || loading}
              />
              {validationErrors.email && (
                <span className="error-text">{validationErrors.email}</span>
              )}
            </div>

            <div className="form-group">
              <label htmlFor="reg-password">Password (8–72 characters, bcrypt limit):</label>
              <input
                id="reg-password"
                type="password"
                value={regForm.password}
                onChange={(e) => setRegForm({ ...regForm, password: e.target.value })}
                className={`form-input ${validationErrors.password ? 'input-error' : ''}`}
                placeholder="Minimum 8 characters..."
                required
                disabled={submitting || loading}
              />
              {validationErrors.password && (
                <span className="error-text">{validationErrors.password}</span>
              )}
            </div>

            <div className="form-group">
              <label htmlFor="reg-role">Role:</label>
              <select
                id="reg-role"
                value={regForm.role}
                onChange={(e) => setRegForm({ ...regForm, role: e.target.value })}
                className="form-input"
                disabled={submitting || loading}
              >
                <option value="Student">Student</option>
                <option value="Instructor">Instructor</option>
              </select>
            </div>

            <button
              type="submit"
              className="btn-primary"
              disabled={submitting || loading}
            >
              {submitting || loading ? 'Creating Account...' : 'Register Account (POST /api/v1/auth/register)'}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
