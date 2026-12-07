import { useState, useEffect } from 'react';
import { api } from '../api/client';
import { healthBadge } from '../utils/healthView';

export function SystemHealth() {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastChecked, setLastChecked] = useState(null);

  const checkHealth = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.getHealth();
      setHealth(data);
      setLastChecked(new Date().toLocaleTimeString());
    } catch (err) {
      setError(err.message || 'Failed to reach FastAPI backend');
      setHealth(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const data = await api.getHealth();
        if (active) {
          setHealth(data);
          setLastChecked(new Date().toLocaleTimeString());
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Failed to reach FastAPI backend');
          setHealth(null);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="view-container">
      <div className="view-header">
        <div>
          <h2 className="view-title">System Diagnostics &amp; Health (REQ-SYS-001)</h2>
          <p className="view-subtitle">
            Verify real-time communication with the FastAPI backend, API routes, and architectural layers.
          </p>
        </div>
        <button onClick={checkHealth} className="btn-primary" disabled={loading}>
          {loading ? 'Checking...' : 'Ping /health'}
        </button>
      </div>

      <div className="health-card-container">
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Backend API Health Status</h3>
            <span className={`badge ${healthBadge(health, error).className}`}>
              {healthBadge(health, error).label}
            </span>
          </div>

          {health && (
            <div className="status-box success">
              <span className="indicator active"></span>
              <div>
                <strong>Backend Online &amp; Responding:</strong>
                <pre>{JSON.stringify(health, null, 2)}</pre>
                {lastChecked && (
                  <p className="hint">Last ping successfully answered at: {lastChecked}</p>
                )}
              </div>
            </div>
          )}

          {error && (
            <div className="status-box error">
              <span className="indicator offline"></span>
              <div>
                <strong>Connection Error:</strong> {error}
                <p className="hint">
                  Ensure the FastAPI backend server is running: <code>uvicorn app.main:app --reload --port 8000</code>
                </p>
              </div>
            </div>
          )}

          <div className="diagnostics-summary">
            <h4>Live Architectural Integration Status:</h4>
            <ul className="diag-list">
              <li>
                <span className="status-dot green"></span>
                <strong>Module 3 (Adaptive Engine)</strong>: Fully operational (`/courses/{'{id}'}/recommendations`, `/adaptive-settings`).
              </li>
              <li>
                <span className="status-dot green"></span>
                <strong>Module 5 (Progress &amp; Analytics)</strong>: Fully operational (`/progress`, `/attempts`, `/analytics/*`).
              </li>
              <li>
                <span className="status-dot green"></span>
                <strong>Module 1 (Course Management)</strong>: Backend operational (`/courses`, `/topics`, prerequisites, enrolment). No frontend screens yet; use Swagger at `/docs`.
              </li>
              <li>
                <span className="status-dot green"></span>
                <strong>Module 2 (Quiz &amp; Assessment Engine)</strong>: Fully operational (`/questions`, `/quizzes`, `/attempts`).
              </li>
              <li>
                <span className="status-dot amber"></span>
                <strong>Module 4 (Learning Paths)</strong>: Backend operational (`/courses/{'{id}'}/learning-path`). No frontend screen yet; use Swagger at `/docs`.
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
