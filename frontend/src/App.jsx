import { useState } from 'react';
import './App.css';
import { AuthProvider } from './context/AuthContext';
import { useAuth } from './context/useAuth';
import { Navigation } from './components/Navigation';
import { StudentDashboard } from './components/StudentDashboard';
import { InstructorAnalytics } from './components/InstructorAnalytics';
import { AdaptiveSettings } from './components/AdaptiveSettings';
import { AssessmentView } from './components/AssessmentView';
import { AuthView } from './components/AuthView';
import { SystemHealth } from './components/SystemHealth';

function UnauthenticatedGuard({ onGoToAuth }) {
  return (
    <div className="view-container">
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">🔒 Authentication Required</h3>
          <span className="badge badge-warning">Protected Workflow</span>
        </div>
        <p className="card-description">
          This educational workflow is protected under server-side role-based access control (NFR-05).
          Please log in or select a 1-click test persona to continue.
        </p>
        <div className="form-actions" style={{ marginTop: '1rem' }}>
          <button onClick={onGoToAuth} className="btn-primary">
            Go to User Login &amp; Personas
          </button>
        </div>
      </div>
    </div>
  );
}

function AppContent() {
  const { isAuthenticated } = useAuth();
  const [activeTab, setActiveTab] = useState(() => {
    return localStorage.getItem('adaptlearn_token') ? 'student' : 'auth';
  });

  return (
    <div className="container">
      {/* Top Application Header */}
      <header className="header">
        <div className="logo-section">
          <div className="logo-icon" aria-hidden="true">AL</div>
          <div>
            <h1 className="logo-title">AdaptLearn</h1>
            <p className="logo-subtitle">Adaptive Educational Learning Platform</p>
          </div>
        </div>
        <div className="header-meta">
          <span className="badge">SE431 Software Quality Assurance</span>
        </div>
      </header>

      {/* Main Navigation Bar */}
      <Navigation activeTab={activeTab} onTabChange={setActiveTab} />

      {/* Dynamic View Area */}
      <main className="main-content" role="main">
        {activeTab === 'student' && (
          isAuthenticated ? <StudentDashboard /> : <UnauthenticatedGuard onGoToAuth={() => setActiveTab('auth')} />
        )}
        {activeTab === 'analytics' && (
          isAuthenticated ? <InstructorAnalytics /> : <UnauthenticatedGuard onGoToAuth={() => setActiveTab('auth')} />
        )}
        {activeTab === 'settings' && (
          isAuthenticated ? <AdaptiveSettings /> : <UnauthenticatedGuard onGoToAuth={() => setActiveTab('auth')} />
        )}
        {activeTab === 'quizzes' && (
          isAuthenticated ? <AssessmentView /> : <UnauthenticatedGuard onGoToAuth={() => setActiveTab('auth')} />
        )}
        {activeTab === 'auth' && <AuthView />}
        {activeTab === 'health' && <SystemHealth />}
      </main>

      {/* Platform Footer */}
      <footer className="footer">
        <p>AdaptLearn &bull; Software Quality Assurance (SE431) University Project</p>
        <p className="footer-sub">Team Naproxen: Hiba Zulfiqar, Mustajaab Ul Fida Qadri, Toqeer Ahmed</p>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}
