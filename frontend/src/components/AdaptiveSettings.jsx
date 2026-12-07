import { useState, useEffect, useCallback } from 'react';
import { api } from '../api/client';

export function AdaptiveSettings() {
  const [courseId, setCourseId] = useState(1);
  const [settings, setSettings] = useState(null);
  const [formData, setFormData] = useState({
    window_size: 5,
    easy_weight: 1.0,
    medium_weight: 1.5,
    hard_weight: 2.0,
    weak_threshold: 0.50,
    proficient_threshold: 0.80,
    min_responses: 3,
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [successMessage, setSuccessMessage] = useState(null);
  const [error, setError] = useState(null);

  const fetchSettings = useCallback(async () => {
    setLoading(true);
    setError(null);
    setSuccessMessage(null);
    try {
      const data = await api.getAdaptiveSettings(courseId);
      setSettings(data);
      setFormData({
        window_size: data.window_size,
        easy_weight: data.easy_weight,
        medium_weight: data.medium_weight,
        hard_weight: data.hard_weight,
        weak_threshold: data.weak_threshold,
        proficient_threshold: data.proficient_threshold,
        min_responses: data.min_responses,
      });
    } catch (err) {
      setError(err.message || 'Failed to load adaptive settings');
    } finally {
      setLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      setSuccessMessage(null);
      try {
        const data = await api.getAdaptiveSettings(courseId);
        if (active) {
          setSettings(data);
          setFormData({
            window_size: data.window_size,
            easy_weight: data.easy_weight,
            medium_weight: data.medium_weight,
            hard_weight: data.hard_weight,
            weak_threshold: data.weak_threshold,
            proficient_threshold: data.proficient_threshold,
            min_responses: data.min_responses,
          });
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Failed to load adaptive settings');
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

  const handleInputChange = (field, value) => {
    setFormData((prev) => ({
      ...prev,
      [field]: Number(value),
    }));
    setSuccessMessage(null);
    setError(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccessMessage(null);

    // Client-side validation (FR-20, FR-25)
    if (formData.weak_threshold >= formData.proficient_threshold) {
      setError('Validation Error: Weak threshold must be strictly less than Proficient threshold');
      return;
    }
    if (formData.window_size < 1) {
      setError('Validation Error: Window size N must be at least 1');
      return;
    }
    if (formData.min_responses < 1) {
      setError('Validation Error: Minimum responses must be at least 1');
      return;
    }

    setSaving(true);
    try {
      const updated = await api.updateAdaptiveSettings(courseId, formData);
      setSettings(updated);
      setSuccessMessage('Adaptive parameters successfully updated! Applies to future mastery calculations (FR-20).');
    } catch (err) {
      setError(err.message || 'Failed to save adaptive parameters');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="view-container">
      <div className="view-header">
        <div>
          <h2 className="view-title">Adaptive Engine Parameters (FR-20)</h2>
          <p className="view-subtitle">
            Configure the sliding window $N$, difficulty weights, evaluation thresholds, and minimum responses.
          </p>
        </div>
        <div className="course-selector-box">
          <label htmlFor="settings-course-id">Course ID:</label>
          <input
            id="settings-course-id"
            type="number"
            min="1"
            value={courseId}
            onChange={(e) => setCourseId(Number(e.target.value) || 1)}
            className="input-small"
          />
          <button onClick={fetchSettings} className="btn-secondary" disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          <strong>Error:</strong> {error}
        </div>
      )}

      {successMessage && (
        <div className="alert alert-success" role="alert">
          <strong>Success:</strong> {successMessage}
        </div>
      )}

      {loading && !settings ? (
        <div className="loading-skeleton" aria-live="polite">
          <p>Loading course adaptive settings from backend...</p>
        </div>
      ) : (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Course #{courseId} Adaptive Algorithm Configuration</h3>
            <span className="badge badge-info">Applies to New Attempts Only</span>
          </div>

          <form onSubmit={handleSubmit} className="settings-form">
            <div className="form-grid">
              {/* Window Size N */}
              <div className="form-group">
                <label htmlFor="window-size">
                  Recent Response Window ($N$):
                  <span className="field-hint">Number of recent responses used for mastery</span>
                </label>
                <input
                  id="window-size"
                  type="number"
                  min="1"
                  max="50"
                  value={formData.window_size}
                  onChange={(e) => handleInputChange('window_size', e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              {/* Minimum Responses */}
              <div className="form-group">
                <label htmlFor="min-responses">
                  Minimum Responses:
                  <span className="field-hint">Fewer responses classify as &quot;Not Assessed&quot;</span>
                </label>
                <input
                  id="min-responses"
                  type="number"
                  min="1"
                  max="20"
                  value={formData.min_responses}
                  onChange={(e) => handleInputChange('min_responses', e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              {/* Difficulty Weights */}
              <div className="form-group">
                <label htmlFor="easy-weight">Easy Difficulty Weight:</label>
                <input
                  id="easy-weight"
                  type="number"
                  step="0.1"
                  min="0.1"
                  max="10.0"
                  value={formData.easy_weight}
                  onChange={(e) => handleInputChange('easy_weight', e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="medium-weight">Medium Difficulty Weight:</label>
                <input
                  id="medium-weight"
                  type="number"
                  step="0.1"
                  min="0.1"
                  max="10.0"
                  value={formData.medium_weight}
                  onChange={(e) => handleInputChange('medium_weight', e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="hard-weight">Hard Difficulty Weight:</label>
                <input
                  id="hard-weight"
                  type="number"
                  step="0.1"
                  min="0.1"
                  max="10.0"
                  value={formData.hard_weight}
                  onChange={(e) => handleInputChange('hard_weight', e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              {/* Thresholds */}
              <div className="form-group">
                <label htmlFor="weak-thresh">
                  Weak Threshold (Upper Bound):
                  <span className="field-hint">Scores below this are &quot;Weak&quot; (default: 0.50)</span>
                </label>
                <input
                  id="weak-thresh"
                  type="number"
                  step="0.01"
                  min="0.05"
                  max="0.95"
                  value={formData.weak_threshold}
                  onChange={(e) => handleInputChange('weak_threshold', e.target.value)}
                  className="form-input"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="proficient-thresh">
                  Proficient Threshold (Lower Bound):
                  <span className="field-hint">Scores at or above this are &quot;Proficient&quot; (default: 0.80)</span>
                </label>
                <input
                  id="proficient-thresh"
                  type="number"
                  step="0.01"
                  min="0.10"
                  max="1.0"
                  value={formData.proficient_threshold}
                  onChange={(e) => handleInputChange('proficient_threshold', e.target.value)}
                  className="form-input"
                  required
                />
              </div>
            </div>

            <div className="form-actions">
              <button type="submit" className="btn-primary" disabled={saving}>
                {saving ? 'Saving Parameters...' : 'Save Course Parameters (PUT)'}
              </button>
              <button
                type="button"
                className="btn-secondary"
                onClick={fetchSettings}
                disabled={saving}
              >
                Reset to Current
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
