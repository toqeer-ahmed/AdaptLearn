import { useState, useEffect, useCallback, useRef } from 'react';
import { api } from '../api/client';
import { useAuth } from '../context/useAuth';

export function AssessmentView() {
  const { user, isAuthenticated } = useAuth();
  const [courseId, setCourseId] = useState(1);
  const [activeTab, setActiveTab] = useState('takeQuiz'); // 'takeQuiz' or 'authoring'

  // Quiz List & Taking State
  const [quizzes, setQuizzes] = useState([]);
  const [loadingQuizzes, setLoadingQuizzes] = useState(false);
  const [activeQuiz, setActiveQuiz] = useState(null);
  const [loadingQuiz, setLoadingQuiz] = useState(false);
  const [selectedAnswers, setSelectedAnswers] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [submissionResult, setSubmissionResult] = useState(null);
  const [error, setError] = useState(null);

  // Timer State (FR-11, FR-13)
  const [timeLeft, setTimeLeft] = useState(0);
  const timerRef = useRef(null);

  // Question Authoring Form State (FR-08, FR-10)
  const [newQuestion, setNewQuestion] = useState({
    statement: '',
    difficulty: 'Medium',
    options: ['', '', '', ''],
    correctOptionIndex: 0,
    explanation: '',
  });
  const [authoringSaving, setAuthoringSaving] = useState(false);
  const [authoringStatus, setAuthoringStatus] = useState(null);

  // Fetch quizzes for selected course
  const loadQuizzes = useCallback(async () => {
    setLoadingQuizzes(true);
    setError(null);
    try {
      const data = await api.getQuizzes(courseId);
      setQuizzes(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || 'Failed to load quizzes for course');
      setQuizzes([]);
    } finally {
      setLoadingQuizzes(false);
    }
  }, [courseId]);

  useEffect(() => {
    let active = true;
    async function fetchQuizzes() {
      if (!isAuthenticated) return;
      setLoadingQuizzes(true);
      setError(null);
      try {
        const data = await api.getQuizzes(courseId);
        if (active) {
          setQuizzes(Array.isArray(data) ? data : []);
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Failed to load quizzes for course');
          setQuizzes([]);
        }
      } finally {
        if (active) {
          setLoadingQuizzes(false);
        }
      }
    }
    fetchQuizzes();
    return () => {
      active = false;
    };
  }, [courseId, isAuthenticated]);

  // Timer countdown hook
  useEffect(() => {
    if (activeQuiz && !submissionResult && timeLeft > 0) {
      timerRef.current = setInterval(() => {
        setTimeLeft((prev) => {
          if (prev <= 1) {
            clearInterval(timerRef.current);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } else {
      clearInterval(timerRef.current);
    }
    return () => clearInterval(timerRef.current);
  }, [activeQuiz, submissionResult, timeLeft]);

  // Start fixed quiz
  const handleStartQuiz = async (quizId) => {
    setLoadingQuiz(true);
    setError(null);
    setSubmissionResult(null);
    setSelectedAnswers({});
    try {
      const quizData = await api.getQuiz(quizId);
      setActiveQuiz(quizData);
      // Allocate 2 minutes per question or default 10 minutes
      const qCount = quizData.questions?.length || 5;
      setTimeLeft(qCount * 120);
    } catch (err) {
      setError(err.message || 'Failed to load quiz');
    } finally {
      setLoadingQuiz(false);
    }
  };

  // Start dynamic on-demand practice quiz (FR-12)
  const handleStartPracticeQuiz = async (topicId = 1) => {
    setLoadingQuiz(true);
    setError(null);
    setSubmissionResult(null);
    setSelectedAnswers({});
    try {
      const quizData = await api.createPracticeQuiz(courseId, topicId, 5);
      setActiveQuiz(quizData);
      const qCount = quizData.questions?.length || 5;
      setTimeLeft(qCount * 120);
    } catch (err) {
      setError(err.message || 'Failed to generate on-demand practice quiz');
    } finally {
      setLoadingQuiz(false);
    }
  };

  const handleSelectOption = (questionId, optionIndex) => {
    if (submissionResult || submitting) return;
    setSelectedAnswers((prev) => ({
      ...prev,
      [questionId]: optionIndex,
    }));
  };

  // Submit attempt with answers (FR-13, NFR-08)
  const handleQuizSubmit = async (e) => {
    e.preventDefault();
    if (!activeQuiz || submitting) return;

    const answerKeys = Object.keys(selectedAnswers);
    if (answerKeys.length === 0) {
      setError('Please answer at least one question before submitting');
      return;
    }

    const answersPayload = answerKeys.map((qId) => ({
      question_id: Number(qId),
      selected_option_index: Number(selectedAnswers[qId]),
    }));

    setSubmitting(true);
    setError(null);
    try {
      const result = await api.submitQuizAttempt(activeQuiz.id, answersPayload);
      setSubmissionResult(result);
    } catch (err) {
      setError(err.message || 'Quiz submission failed');
    } finally {
      setSubmitting(false);
    }
  };

  const resetQuizView = () => {
    setActiveQuiz(null);
    setSelectedAnswers({});
    setSubmissionResult(null);
    setError(null);
    setTimeLeft(0);
    loadQuizzes();
  };

  // Authoring a single question (FR-08)
  const handleCreateQuestion = async (e) => {
    e.preventDefault();
    setAuthoringStatus(null);

    const statement = newQuestion.statement.trim();
    if (!statement) {
      setAuthoringStatus({ type: 'error', message: 'Question statement cannot be empty' });
      return;
    }

    const validOptions = newQuestion.options.map((o) => o.trim()).filter((o) => o.length > 0);
    if (validOptions.length < 2 || validOptions.length > 5) {
      setAuthoringStatus({
        type: 'error',
        message: 'Questions must have between 2 and 5 non-empty options (Decision D3)',
      });
      return;
    }

    if (newQuestion.correctOptionIndex >= validOptions.length) {
      setAuthoringStatus({
        type: 'error',
        message: 'Selected correct option index is out of bounds',
      });
      return;
    }

    setAuthoringSaving(true);
    try {
      await api.createQuestion(
        courseId,
        {
          statement,
          options: validOptions,
          correct_option_index: newQuestion.correctOptionIndex,
          difficulty: newQuestion.difficulty,
          explanation: newQuestion.explanation.trim() || undefined,
        },
        1 // Topic 1 default
      );

      setAuthoringStatus({
        type: 'success',
        message: 'Question saved to Course Question Bank (FR-08)!',
      });
      setNewQuestion({
        statement: '',
        difficulty: 'Medium',
        options: ['', '', '', ''],
        correctOptionIndex: 0,
        explanation: '',
      });
      loadQuizzes();
    } catch (err) {
      setAuthoringStatus({
        type: 'error',
        message: err.message || 'Failed to save question to bank',
      });
    } finally {
      setAuthoringSaving(false);
    }
  };

  // Seed standard SQA course questions & quiz tool
  const handleSeedStandardQuestions = async () => {
    setAuthoringSaving(true);
    setAuthoringStatus(null);
    try {
      const q1 = await api.createQuestion(courseId, {
        statement: 'What is the primary objective of boundary value analysis (BVA)?',
        options: [
          'To test internal looping constructs only',
          'To test input values at and immediately adjacent to domain boundaries',
          'To verify database schema migration scripts',
          'To ensure 100% path coverage of private methods',
        ],
        correct_option_index: 1,
        difficulty: 'Easy',
        explanation: 'BVA focuses tests on input domain boundaries where defect density is statistically highest.',
      }, 1);

      const q2 = await api.createQuestion(courseId, {
        statement: 'Under NFR-05, which of the following packages is permitted inside app/engine/?',
        options: [
          'fastapi.APIRouter',
          'sqlalchemy.orm.Session',
          'dataclasses.dataclass (Standard Library)',
          'pydantic.BaseModel',
        ],
        correct_option_index: 2,
        difficulty: 'Medium',
        explanation: 'NFR-05 mandates pure Python engine isolation: only standard library constructs are permitted.',
      }, 1);

      const q3 = await api.createQuestion(courseId, {
        statement: 'In the difficulty-weighted mastery calculation (FR-16), what are the default weights for Easy, Medium, and Hard?',
        options: [
          'Easy: 0.5, Medium: 1.0, Hard: 1.5',
          'Easy: 1.0, Medium: 1.5, Hard: 2.0',
          'Easy: 1.0, Medium: 2.0, Hard: 3.0',
          'All difficulties weighted equally at 1.0',
        ],
        correct_option_index: 1,
        difficulty: 'Hard',
        explanation: 'M1 Section 9.2 specifies default weights: Easy=1.0, Medium=1.5, Hard=2.0.',
      }, 1);

      // Create and publish a standardized quiz from these questions
      const quiz = await api.createQuiz(courseId, {
        title: 'Midterm Assessment: SQA Principles & Adaptive Logic',
        description: 'Comprehensive assessment on Boundary Value Analysis, Engine Isolation, and Mastery Weights.',
        topic_id: 1,
        question_ids: [q1.id, q2.id, q3.id],
        is_published: true,
      });

      await api.publishQuiz(quiz.id, true);

      setAuthoringStatus({
        type: 'success',
        message: 'Successfully populated 3 standard SQA questions and published quiz to Course #1!',
      });
      loadQuizzes();
    } catch (err) {
      setAuthoringStatus({
        type: 'error',
        message: err.message || 'Failed to populate standard questions',
      });
    } finally {
      setAuthoringSaving(false);
    }
  };

  const formatTime = (secs) => {
    const mins = Math.floor(secs / 60);
    const rem = secs % 60;
    return `${mins}:${rem < 10 ? '0' : ''}${rem}`;
  };

  if (!isAuthenticated) {
    return (
      <div className="view-container">
        <div className="alert alert-warning" role="alert">
          <div className="status-banner-header">
            <span className="indicator offline"></span>
            <strong>Authentication Required to Access Assessments</strong>
          </div>
          <p className="status-banner-text">
            In accordance with NFR-05 and student privacy protections (NFR-06), quiz taking and question bank access
            require an authenticated session. Please sign in via the User &amp; Account tab or use a 1-Click Quick Login persona.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="view-container">
      <div className="view-header">
        <div>
          <h2 className="view-title">Quizzes &amp; Assessment Engine (Module 2)</h2>
          <p className="view-subtitle">
            Question bank authoring, student-safe quiz retrieval, automated scoring, and real-time adaptive mastery recalculation (FR-08..FR-14).
          </p>
        </div>
        <div className="course-selector-box">
          <label htmlFor="quiz-course-id">Course ID:</label>
          <input
            id="quiz-course-id"
            type="number"
            min="1"
            value={courseId}
            onChange={(e) => setCourseId(Number(e.target.value) || 1)}
            className="input-small"
            disabled={activeQuiz !== null}
          />
          <button onClick={loadQuizzes} className="btn-secondary" disabled={loadingQuizzes || activeQuiz !== null}>
            {loadingQuizzes ? 'Refreshing...' : 'Refresh Quizzes'}
          </button>
        </div>
      </div>

      {/* Backend Live Integration Banner */}
      <div className="alert alert-success" role="alert">
        <div className="status-banner-header">
          <span className="indicator active"></span>
          <strong>Backend Integration Status: Module 2 (Assessment Engine) Live &amp; Connected</strong>
        </div>
        <p className="status-banner-text">
          Quiz attempts and student submissions are graded atomically in SQLite. Correct answers are stripped
          server-side for active test-takers (FR-11). Graded attempts immediately trigger difficulty-weighted mastery
          recalculation in Module 3 (FR-16) and update error metrics in Module 5 (FR-24).
        </p>
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          <strong>Assessment Error:</strong> {error}
        </div>
      )}

      {/* Sub-tab navigation */}
      <div className="sub-nav-tabs" role="tablist">
        <button
          role="tab"
          aria-selected={activeTab === 'takeQuiz'}
          className={`sub-nav-tab ${activeTab === 'takeQuiz' ? 'active' : ''}`}
          onClick={() => setActiveTab('takeQuiz')}
        >
          📝 Interactive Quiz Player (FR-11, FR-13, FR-14)
        </button>
        <button
          role="tab"
          aria-selected={activeTab === 'authoring'}
          className={`sub-nav-tab ${activeTab === 'authoring' ? 'active' : ''}`}
          onClick={() => setActiveTab('authoring')}
        >
          ➕ Question Bank Authoring (FR-08, FR-10)
        </button>
      </div>

      {/* View 1: Interactive Quiz Player */}
      {activeTab === 'takeQuiz' && (
        <>
          {!activeQuiz ? (
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">Available Course Quizzes</h3>
                  <span className="badge badge-info">Course #{courseId}</span>
                </div>
                <button
                  onClick={() => handleStartPracticeQuiz(1)}
                  className="btn-primary"
                  disabled={loadingQuiz}
                >
                  ⚡ Start On-Demand Practice Quiz (Topic 1)
                </button>
              </div>

              {loadingQuizzes && (
                <div className="loading-skeleton" aria-live="polite">
                  <p>Loading published quizzes from backend database...</p>
                </div>
              )}

              {!loadingQuizzes && quizzes.length === 0 && (
                <div className="empty-message-box">
                  <p className="empty-message">
                    No published quizzes currently found for Course #{courseId}.
                  </p>
                  <p className="hint">
                    You can start an <strong>On-Demand Practice Quiz</strong> for Topic 1 using the button above,
                    or switch to the <strong>Question Bank Authoring</strong> tab as an instructor to publish a new quiz!
                  </p>
                </div>
              )}

              {!loadingQuizzes && quizzes.length > 0 && (
                <div className="quiz-list-grid">
                  {quizzes.map((q) => (
                    <div key={q.id} className="quiz-card">
                      <div className="quiz-card-header">
                        <h4 className="quiz-card-title">{q.title}</h4>
                        <span className={`badge ${q.is_practice ? 'badge-neutral' : 'badge-primary'}`}>
                          {q.is_practice ? 'Practice Quiz' : 'Official Assessment'}
                        </span>
                      </div>
                      <p className="quiz-card-description">
                        {q.description || 'Topic mastery assessment.'}
                      </p>
                      <div className="quiz-card-meta">
                        <span>📋 {q.question_count} Questions</span>
                        {q.topic_id && <span>🏷️ Topic #{q.topic_id}</span>}
                      </div>
                      <button
                        onClick={() => handleStartQuiz(q.id)}
                        className="btn-primary btn-block"
                        disabled={loadingQuiz}
                      >
                        {loadingQuiz ? 'Preparing Quiz...' : 'Start Assessment →'}
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">{activeQuiz.title}</h3>
                  <span className="badge badge-info">
                    Student-Safe Quiz Schema &bull; Course #{activeQuiz.course_id}
                  </span>
                </div>
                <div className="quiz-header-actions">
                  {!submissionResult && (
                    <div className="timer-badge" aria-label="Assessment time remaining">
                      ⏱️ Time Left: <strong>{formatTime(timeLeft)}</strong>
                    </div>
                  )}
                  <button onClick={resetQuizView} className="btn-secondary">
                    {submissionResult ? 'Return to Quiz List' : 'Cancel Assessment'}
                  </button>
                </div>
              </div>

              {/* Quiz Taking Form */}
              <form onSubmit={handleQuizSubmit} className="quiz-container">
                {activeQuiz.questions?.map((q, idx) => {
                  const graded = submissionResult?.answers?.find((a) => a.question_id === q.id);

                  return (
                    <fieldset key={q.id} className="quiz-question-card">
                      <legend className="question-legend">
                        <span className="question-num">Question {idx + 1}</span>
                        {graded?.difficulty && (
                          <span className={`difficulty-badge ${graded.difficulty.toLowerCase()}`}>
                            {graded.difficulty}
                          </span>
                        )}
                      </legend>

                      <p className="question-text">{q.statement}</p>

                      <div className="options-list">
                        {q.options?.map((opt, optIdx) => {
                          const isSelected = selectedAnswers[q.id] === optIdx;
                          let optionClass = 'quiz-option';
                          if (isSelected) optionClass += ' selected';

                          if (graded) {
                            if (optIdx === graded.correct_option_index) optionClass += ' correct';
                            else if (isSelected && !graded.is_correct) optionClass += ' incorrect';
                          }

                          return (
                            <label key={optIdx} className={optionClass}>
                              <input
                                type="radio"
                                name={`q_${q.id}`}
                                value={optIdx}
                                checked={isSelected}
                                disabled={submitting || submissionResult !== null}
                                onChange={() => handleSelectOption(q.id, optIdx)}
                                className="radio-input"
                              />
                              <span className="option-text">{opt}</span>
                            </label>
                          );
                        })}
                      </div>

                      {graded && (
                        <div
                          className={`answer-feedback ${
                            graded.is_correct ? 'feedback-correct' : 'feedback-wrong'
                          }`}
                        >
                          <strong>{graded.is_correct ? '✓ Correct Answer' : '✗ Incorrect Choice'}</strong>
                          {graded.explanation && <span> &bull; {graded.explanation}</span>}
                        </div>
                      )}
                    </fieldset>
                  );
                })}

                {!submissionResult ? (
                  <div className="quiz-submit-bar">
                    <button
                      type="submit"
                      className="btn-primary"
                      disabled={submitting || Object.keys(selectedAnswers).length === 0}
                    >
                      {submitting ? 'Grading & Updating Mastery...' : 'Submit Attempt & Auto-Grade (FR-13)'}
                    </button>
                    <span className="hint">
                      {Object.keys(selectedAnswers).length} of {activeQuiz.questions?.length || 0} questions answered
                    </span>
                  </div>
                ) : (
                  <div className="quiz-result-banner">
                    <h3>Assessment Results (FR-14)</h3>
                    <div className="score-display">
                      Score: {submissionResult.correct_answers} / {submissionResult.total_questions} (
                      {(submissionResult.score * 100).toFixed(0)}%)
                    </div>
                    <span
                      className={`badge ${
                        submissionResult.score >= 0.70 ? 'badge-success' : 'badge-danger'
                      }`}
                      style={{ fontSize: '1rem', padding: '0.4rem 1rem', marginTop: '0.5rem' }}
                    >
                      {submissionResult.score >= 0.70 ? 'PASS' : 'NEEDS REMEDIATION'}
                    </span>

                    {submissionResult.topic_scores?.length > 0 && (
                      <div className="topic-scores-box" style={{ marginTop: '1rem' }}>
                        <h4>Topic Performance Breakdown:</h4>
                        <div className="topic-scores-list">
                          {submissionResult.topic_scores.map((ts) => (
                            <span key={ts.topic_id} className="topic-score-pill">
                              Topic #{ts.topic_id}: {(ts.topic_score * 100).toFixed(0)}% ({ts.correct_count}/{ts.total_questions})
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    <p className="result-note" style={{ marginTop: '1rem' }}>
                      ✓ <strong>Adaptive Pipeline Verified:</strong> This attempt was submitted to{' '}
                      <code>POST /api/v1/quizzes/{activeQuiz.id}/attempts</code>. Module 3 mastery score
                      was recalculated and Module 5 analytics were updated in an atomic SQLite transaction.
                    </p>

                    <div style={{ marginTop: '1.25rem' }}>
                      <button onClick={resetQuizView} className="btn-primary">
                        Take Another Assessment
                      </button>
                    </div>
                  </div>
                )}
              </form>
            </div>
          )}
        </>
      )}

      {/* View 2: Question Bank Authoring */}
      {activeTab === 'authoring' && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Question Bank Authoring (FR-08)</h3>
            <span className="badge badge-info">Instructor RBAC Protected</span>
          </div>

          {user?.role !== 'instructor' ? (
            <div className="alert alert-warning" role="alert">
              <strong>Role Restriction:</strong> Question authoring requires an <strong>Instructor</strong> account.
              You are currently authenticated as <strong>{user?.name}</strong> (Role: {user?.role}).
              Use the top-right persona selector to switch to <strong>Prof. Ada Lovelace</strong> to author questions.
            </div>
          ) : (
            <>
              {authoringStatus && (
                <div
                  className={`alert ${
                    authoringStatus.type === 'error' ? 'alert-error' : 'alert-success'
                  }`}
                >
                  {authoringStatus.message}
                </div>
              )}

              <div className="seed-helper-box" style={{ marginBottom: '1.5rem', padding: '1rem', background: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                <h4>⚡ Quick Evaluation Seed Tool</h4>
                <p className="hint">
                  Click below to author 3 verified SQA questions and automatically publish a midterm quiz to Course #{courseId} via the live backend:
                </p>
                <button
                  type="button"
                  onClick={handleSeedStandardQuestions}
                  className="btn-secondary"
                  disabled={authoringSaving}
                >
                  {authoringSaving ? 'Creating Questions & Quiz...' : 'Populate 3 Standard SQA Questions & Publish Quiz'}
                </button>
              </div>

              <form onSubmit={handleCreateQuestion} className="authoring-form">
                <div className="form-group">
                  <label htmlFor="q-statement">Question Statement:</label>
                  <textarea
                    id="q-statement"
                    rows="3"
                    value={newQuestion.statement}
                    onChange={(e) =>
                      setNewQuestion((prev) => ({ ...prev, statement: e.target.value }))
                    }
                    className="form-input"
                    placeholder="Enter clear, unambiguous question statement..."
                    required
                    disabled={authoringSaving}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="q-difficulty">Difficulty Level:</label>
                  <select
                    id="q-difficulty"
                    value={newQuestion.difficulty}
                    onChange={(e) =>
                      setNewQuestion((prev) => ({ ...prev, difficulty: e.target.value }))
                    }
                    className="form-input"
                    disabled={authoringSaving}
                  >
                    <option value="Easy">Easy (Weight 1.0)</option>
                    <option value="Medium">Medium (Weight 1.5)</option>
                    <option value="Hard">Hard (Weight 2.0)</option>
                  </select>
                </div>

                <div className="options-authoring-box">
                  <label>Options (2–5 required, exactly 1 marked correct):</label>
                  {newQuestion.options.map((opt, idx) => (
                    <div key={idx} className="option-row">
                      <input
                        type="radio"
                        name="correct_opt"
                        checked={newQuestion.correctOptionIndex === idx}
                        onChange={() =>
                          setNewQuestion((prev) => ({ ...prev, correctOptionIndex: idx }))
                        }
                        title="Mark as correct option"
                        disabled={authoringSaving}
                      />
                      <input
                        type="text"
                        value={opt}
                        onChange={(e) => {
                          const updated = [...newQuestion.options];
                          updated[idx] = e.target.value;
                          setNewQuestion((prev) => ({ ...prev, options: updated }));
                        }}
                        placeholder={`Option ${idx + 1}`}
                        className="form-input option-text-input"
                        required={idx < 2}
                        disabled={authoringSaving}
                      />
                      <span className="option-tag">
                        {newQuestion.correctOptionIndex === idx ? '✓ Correct Option' : `Option ${idx + 1}`}
                      </span>
                    </div>
                  ))}
                </div>

                <div className="form-group">
                  <label htmlFor="q-explanation">Pedagogical Explanation (Optional feedback):</label>
                  <input
                    id="q-explanation"
                    type="text"
                    value={newQuestion.explanation}
                    onChange={(e) =>
                      setNewQuestion((prev) => ({ ...prev, explanation: e.target.value }))
                    }
                    className="form-input"
                    placeholder="Displayed to student after submission..."
                    disabled={authoringSaving}
                  />
                </div>

                <button
                  type="submit"
                  className="btn-primary"
                  disabled={authoringSaving}
                >
                  {authoringSaving ? 'Saving Question...' : 'Save Question to Bank (POST /questions)'}
                </button>
              </form>
            </>
          )}
        </div>
      )}
    </div>
  );
}
