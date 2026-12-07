import { useState, useEffect, useCallback } from 'react';
import { api } from '../api/client';
import { useAuth } from '../context/useAuth';

export function InstructorAnalytics() {
  const { user } = useAuth();
  const [courseId, setCourseId] = useState(1);
  const [activeSubTab, setActiveSubTab] = useState('distribution');
  const [distribution, setDistribution] = useState(null);
  const [roster, setRoster] = useState(null);
  const [questions, setQuestions] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchAnalytics = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [distData, rosterData, qData] = await Promise.all([
        api.getMasteryDistribution(courseId),
        api.getStudentRoster(courseId),
        api.getQuestionStats(courseId),
      ]);
      setDistribution(distData);
      setRoster(rosterData);
      setQuestions(qData);
    } catch (err) {
      setError(err.message || 'Failed to load instructor analytics');
      setDistribution(null);
      setRoster(null);
      setQuestions(null);
    } finally {
      setLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const [distData, rosterData, qData] = await Promise.all([
          api.getMasteryDistribution(courseId),
          api.getStudentRoster(courseId),
          api.getQuestionStats(courseId),
        ]);
        if (active) {
          setDistribution(distData);
          setRoster(rosterData);
          setQuestions(qData);
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Failed to load instructor analytics');
          setDistribution(null);
          setRoster(null);
          setQuestions(null);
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
  }, [courseId]);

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
          <h2 className="view-title">Instructor Progress Analytics</h2>
          <p className="view-subtitle">
            Cohort-level topic distributions, student mastery matrix, and question difficulty metrics (FR-22, FR-23, FR-24).
          </p>
        </div>
        <div className="course-selector-box">
          <label htmlFor="analytics-course-id">Course ID:</label>
          <input
            id="analytics-course-id"
            type="number"
            min="1"
            value={courseId}
            onChange={(e) => setCourseId(Number(e.target.value) || 1)}
            className="input-small"
          />
          <button onClick={fetchAnalytics} className="btn-secondary" disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          <strong>Access Control / Error:</strong> {error}
          <div className="auth-hint-box">
            <p>
              <strong>Security & Privacy Enforcement (NFR-05, TC-03-1, TC-22-2):</strong>
            </p>
            <ul>
              <li>Students cannot view instructor analytics (403 Forbidden).</li>
              <li>Instructors can only view analytics for courses they own (403 Forbidden for non-owners).</li>
            </ul>
            <p className="hint">
              Current active session: <strong>{user?.name}</strong> (Role: {user?.role}). Switch role above to test access rules!
            </p>
          </div>
        </div>
      )}

      {loading && !distribution && (
        <div className="loading-skeleton" aria-live="polite">
          <p>Aggregating cohort mastery and question metrics from database...</p>
        </div>
      )}

      {!error && (
        <>
          {/* Sub-tab navigation */}
          <div className="sub-nav-tabs" role="tablist">
            <button
              role="tab"
              aria-selected={activeSubTab === 'distribution'}
              className={`sub-nav-tab ${activeSubTab === 'distribution' ? 'active' : ''}`}
              onClick={() => setActiveSubTab('distribution')}
            >
              📊 Topic Mastery Distribution (FR-23)
            </button>
            <button
              role="tab"
              aria-selected={activeSubTab === 'roster'}
              className={`sub-nav-tab ${activeSubTab === 'roster' ? 'active' : ''}`}
              onClick={() => setActiveSubTab('roster')}
            >
              👥 Student Roster Matrix (FR-22)
            </button>
            <button
              role="tab"
              aria-selected={activeSubTab === 'questions'}
              className={`sub-nav-tab ${activeSubTab === 'questions' ? 'active' : ''}`}
              onClick={() => setActiveSubTab('questions')}
            >
              ❓ Question Performance Stats (FR-24)
            </button>
          </div>

          {/* Sub-View 1: Topic Mastery Distribution (FR-23) */}
          {activeSubTab === 'distribution' && distribution && (
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Course Topic Mastery Distribution</h3>
                <span className="badge badge-info">Course #{distribution.course_id}</span>
              </div>
              <p className="card-description">
                Aggregated headcounts of enrolled students at each discrete mastery tier.
              </p>

              <div className="distribution-grid">
                {distribution.topics?.map((topic) => (
                  <div key={topic.topic_id} className="distribution-card">
                    <h4 className="dist-topic-title">{topic.topic_name}</h4>
                    <span className="dist-total-students">
                      {topic.total_students} Enrolled Students
                    </span>

                    <div className="tier-breakdown">
                      <div className="tier-row">
                        <span className="tier-name weak">Weak (&lt;0.50):</span>
                        <span className="tier-count">{topic.weak_count}</span>
                      </div>
                      <div className="tier-row">
                        <span className="tier-name developing">Developing (0.50-0.79):</span>
                        <span className="tier-count">{topic.developing_count}</span>
                      </div>
                      <div className="tier-row">
                        <span className="tier-name proficient">Proficient (&ge;0.80):</span>
                        <span className="tier-count">{topic.proficient_count}</span>
                      </div>
                      <div className="tier-row">
                        <span className="tier-name not-assessed">Not Assessed:</span>
                        <span className="tier-count">{topic.not_assessed_count}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Sub-View 2: Student Roster Matrix (FR-22) */}
          {activeSubTab === 'roster' && roster && (
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Student Roster & Per-Topic Mastery Matrix</h3>
                <span className="badge badge-neutral">
                  {roster.students?.length || 0} Students Enrolled
                </span>
              </div>
              <div className="table-responsive">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Student ID</th>
                      <th>Student Name</th>
                      <th>Email</th>
                      <th>Topic Mastery Levels</th>
                    </tr>
                  </thead>
                  <tbody>
                    {roster.students?.map((student) => (
                      <tr key={student.student_id}>
                        <td>#{student.student_id}</td>
                        <td className="font-semibold">{student.student_name}</td>
                        <td className="text-muted">{student.student_email}</td>
                        <td>
                          <div className="roster-topics-cell">
                            {student.topics?.map((t) => (
                              <span
                                key={t.topic_id}
                                className={`mastery-badge ${getMasteryBadgeClass(t.mastery_level)}`}
                                title={`${t.topic_name}: ${(t.mastery_score * 100).toFixed(0)}% (${t.response_count} responses)`}
                              >
                                {t.topic_name}: {t.mastery_level}
                              </span>
                            ))}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Sub-View 3: Question Performance Stats (FR-24) */}
          {activeSubTab === 'questions' && questions && (
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Question Answering Frequency & Difficulty</h3>
                <span className="badge badge-info">
                  {questions.questions?.length || 0} Questions Evaluated
                </span>
              </div>
              <div className="table-responsive">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Question ID</th>
                      <th>Difficulty</th>
                      <th>Statement</th>
                      <th>Total Attempts</th>
                      <th>Correct Answers</th>
                      <th>Percentage Correct</th>
                    </tr>
                  </thead>
                  <tbody>
                    {questions.questions?.map((q) => (
                      <tr key={q.question_id}>
                        <td>#{q.question_id}</td>
                        <td>
                          <span className={`difficulty-badge ${q.difficulty.toLowerCase()}`}>
                            {q.difficulty}
                          </span>
                        </td>
                        <td className="question-statement">{q.statement}</td>
                        <td>{q.total_attempts}</td>
                        <td>{q.correct_attempts}</td>
                        <td>
                          <span
                            className={
                              q.percentage_correct >= 70
                                ? 'text-success font-bold'
                                : q.percentage_correct >= 40
                                ? 'text-warning font-bold'
                                : 'text-danger font-bold'
                            }
                          >
                            {q.percentage_correct.toFixed(1)}%
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
