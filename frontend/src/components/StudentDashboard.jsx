import { useState, useEffect, useCallback } from 'react';
import { api } from '../api/client';
import { useAuth } from '../context/useAuth';

export function StudentDashboard() {
  const { user } = useAuth();
  const [courseId, setCourseId] = useState(1);
  const [progress, setProgress] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [attempts, setAttempts] = useState([]);
  const [attemptPage, setAttemptPage] = useState(1);
  const [totalAttempts, setTotalAttempts] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchStudentData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [progressData, recData, attemptsData] = await Promise.all([
        api.getCourseProgress(courseId),
        api.getRecommendations(courseId, 3),
        api.getAttemptHistory(courseId, attemptPage, 5),
      ]);
      setProgress(progressData);
      setRecommendations(recData.recommendations || []);
      setAttempts(attemptsData.attempts || []);
      setTotalAttempts(attemptsData.total_attempts || 0);
    } catch (err) {
      setError(err.message || 'Failed to load student progress');
    } finally {
      setLoading(false);
    }
  }, [courseId, attemptPage]);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const [progressData, recData, attemptsData] = await Promise.all([
          api.getCourseProgress(courseId),
          api.getRecommendations(courseId, 3),
          api.getAttemptHistory(courseId, attemptPage, 5),
        ]);
        if (active) {
          setProgress(progressData);
          setRecommendations(recData.recommendations || []);
          setAttempts(attemptsData.attempts || []);
          setTotalAttempts(attemptsData.total_attempts || 0);
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Failed to load student progress');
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
  }, [courseId, attemptPage]);

  const getMasteryBadgeClass = (level) => {
    switch (level?.toLowerCase()) {
      case 'proficient':
        return 'badge-proficient';
      case 'developing':
        return 'badge-developing';
      case 'weak':
        return 'badge-weak';
      default:
        return 'badge-not-assessed';
    }
  };

  return (
    <div className="view-container">
      <div className="view-header">
        <div>
          <h2 className="view-title">Student Learning Dashboard</h2>
          <p className="view-subtitle">
            Consolidated course progression, difficulty-adjusted mastery, and recommended learning sequence (FR-21).
          </p>
        </div>
        <div className="course-selector-box">
          <label htmlFor="course-select">Course ID:</label>
          <input
            id="course-select"
            type="number"
            min="1"
            value={courseId}
            onChange={(e) => setCourseId(Number(e.target.value) || 1)}
            className="input-small"
          />
          <button onClick={fetchStudentData} className="btn-secondary" disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          <strong>Error Loading Progress:</strong> {error}
          {user?.role === 'instructor' && (
            <p className="hint">
              Tip: You are currently viewing as an instructor. Switch session to Student to test student-owned views.
            </p>
          )}
        </div>
      )}

      {loading && !progress && (
        <div className="loading-skeleton" aria-live="polite">
          <p>Loading course mastery and recommendations from adaptive engine...</p>
        </div>
      )}

      {progress && (
        <>
          {/* Progress Overview Card */}
          <div className="dashboard-grid">
            <div className="metric-card">
              <span className="metric-label">Course Completion</span>
              <div className="metric-value">{progress.completion_percentage.toFixed(1)}%</div>
              <div className="progress-bar-container" aria-label="Course completion percentage">
                <div
                  className="progress-bar-fill"
                  style={{ width: `${Math.min(100, progress.completion_percentage)}%` }}
                ></div>
              </div>
              <span className="metric-caption">
                {progress.topics?.filter((t) => t.mastery_level === 'Proficient').length || 0} of{' '}
                {progress.topics?.length || 0} topics mastered
              </span>
            </div>

            <div className="metric-card">
              <span className="metric-label">Total Attempts Made</span>
              <div className="metric-value">{totalAttempts}</div>
              <span className="metric-caption">Logged across all course topics (FR-15)</span>
            </div>

            <div className="metric-card">
              <span className="metric-label">Enrolled Student</span>
              <div className="metric-value-text">{user?.name || `Student #${progress.student_id}`}</div>
              <span className="metric-caption">Role: {user?.role || 'student'}</span>
            </div>
          </div>

          {/* Recommendations Card (FR-18, FR-19) */}
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">🎯 Recommended Topics for Remediation (FR-18, FR-19)</h3>
              <span className="badge badge-info">Pure Adaptive Engine (M3/M4)</span>
            </div>
            {recommendations.length === 0 ? (
              <p className="empty-message">
                🎉 No topics currently recommended! You have either mastered all prerequisites or have no weak/developing topics.
              </p>
            ) : (
              <div className="recommendations-list">
                {recommendations.map((rec, idx) => (
                  <div key={rec.topic_id} className="recommendation-item">
                    <div className="rec-rank">#{idx + 1}</div>
                    <div className="rec-content">
                      <div className="rec-title-row">
                        <h4 className="rec-topic-name">{rec.topic_name}</h4>
                        <span className={`mastery-badge ${getMasteryBadgeClass(rec.mastery_level)}`}>
                          {rec.mastery_level} ({(rec.mastery_score * 100).toFixed(0)}%)
                        </span>
                      </div>
                      <p className="rec-rationale">
                        <strong>Pedagogical Rationale:</strong> {rec.rationale}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Topic Mastery Breakdown Table (FR-16, FR-17) */}
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">📚 Topic Mastery Status (FR-16, FR-17)</h3>
            </div>
            <div className="table-responsive">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Topic ID</th>
                    <th>Topic Title</th>
                    <th>Mastery Level</th>
                    <th>Score</th>
                    <th>Responses Evaluated</th>
                  </tr>
                </thead>
                <tbody>
                  {progress.topics?.map((topic) => (
                    <tr key={topic.topic_id}>
                      <td>#{topic.topic_id}</td>
                      <td className="font-semibold">{topic.topic_name}</td>
                      <td>
                        <span className={`mastery-badge ${getMasteryBadgeClass(topic.mastery_level)}`}>
                          {topic.mastery_level}
                        </span>
                      </td>
                      <td>{(topic.mastery_score * 100).toFixed(1)}%</td>
                      <td>{topic.response_count} responses</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Attempt History Table (FR-15) */}
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">⏱️ Quiz Attempt History (FR-15)</h3>
              <span className="badge badge-neutral">Paginated View</span>
            </div>
            {attempts.length === 0 ? (
              <p className="empty-message">No quiz attempts recorded yet for this course.</p>
            ) : (
              <>
                <div className="table-responsive">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Attempt ID</th>
                        <th>Quiz ID</th>
                        <th>Score</th>
                        <th>Submitted At</th>
                      </tr>
                    </thead>
                    <tbody>
                      {attempts.map((att) => (
                        <tr key={att.attempt_id}>
                          <td>#{att.attempt_id}</td>
                          <td>Quiz #{att.quiz_id}</td>
                          <td>
                            <span className="font-bold">
                              {(att.score * 100).toFixed(0)}%
                            </span>
                          </td>
                          <td className="text-muted">
                            {new Date(att.submitted_at).toLocaleString()}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/* Pagination Controls */}
                <div className="pagination-bar">
                  <button
                    className="btn-secondary"
                    disabled={attemptPage <= 1}
                    onClick={() => setAttemptPage((p) => Math.max(1, p - 1))}
                  >
                    &larr; Previous Page
                  </button>
                  <span className="page-indicator">
                    Page {attemptPage} (Showing up to 5 attempts per page)
                  </span>
                  <button
                    className="btn-secondary"
                    disabled={attempts.length < 5 || attemptPage * 5 >= totalAttempts}
                    onClick={() => setAttemptPage((p) => p + 1)}
                  >
                    Next Page &rarr;
                  </button>
                </div>
              </>
            )}
          </div>
        </>
      )}
    </div>
  );
}
