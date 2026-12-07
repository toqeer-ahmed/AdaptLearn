import { useAuth } from '../context/useAuth';

export function Navigation({ activeTab, onTabChange }) {
  const { user, isAuthenticated, switchPreset, logout, loading } = useAuth();

  const navItems = [
    { id: 'student', label: '🎓 Student Dashboard', role: 'student' },
    { id: 'quizzes', label: '📝 Quizzes & Assessments', role: 'all' },
    { id: 'analytics', label: '📊 Instructor Analytics', role: 'instructor' },
    { id: 'settings', label: '⚙️ Adaptive Parameters', role: 'instructor' },
    { id: 'auth', label: '🔐 User & Account', role: 'all' },
    { id: 'health', label: '🩺 System Diagnostics', role: 'all' },
  ];

  return (
    <nav className="nav-container" aria-label="Main Navigation">
      <div className="nav-tabs" role="tablist">
        {navItems.map((item) => (
          <button
            key={item.id}
            role="tab"
            aria-selected={activeTab === item.id}
            className={`nav-tab ${activeTab === item.id ? 'active' : ''}`}
            onClick={() => onTabChange(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>

      <div className="nav-auth-controls" aria-label="User Session Controls">
        {isAuthenticated ? (
          <>
            <span className="auth-label">Active Session:</span>
            <select
              className="role-selector"
              value={
                user?.id === 101
                  ? 'student'
                  : user?.id === 1
                  ? 'instructor'
                  : user?.id === 2
                  ? 'nonOwnerInstructor'
                  : 'custom'
              }
              onChange={(e) => {
                if (e.target.value !== 'custom') {
                  switchPreset(e.target.value);
                }
              }}
              disabled={loading}
              aria-label="Switch Test Persona"
            >
              <option value="student">Student (Alice #101)</option>
              <option value="instructor">Instructor (Prof. Ada #1)</option>
              <option value="nonOwnerInstructor">Instructor (Prof. Alan #2)</option>
              {user?.id !== 101 && user?.id !== 1 && user?.id !== 2 && (
                <option value="custom">{user?.name} (#{user?.id})</option>
              )}
            </select>
            <span className={`role-badge ${user?.role || 'student'}`}>
              {user?.role?.toUpperCase() || 'STUDENT'}
            </span>
            <button
              onClick={logout}
              className="btn-secondary btn-small"
              title="Sign out of current account"
            >
              Sign Out
            </button>
          </>
        ) : (
          <>
            <span className="auth-label">Session:</span>
            <span className="role-badge not-assessed">GUEST</span>
            <button
              onClick={() => onTabChange('auth')}
              className="btn-primary btn-small"
            >
              Sign In / Register
            </button>
          </>
        )}
      </div>
    </nav>
  );
}
