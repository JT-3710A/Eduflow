import React, { useState, useEffect } from 'react';
import { Target, TrendingUp, TrendingDown } from 'lucide-react';
import { api } from '../../services/api';
import './Views.css';

const ProgressHub = ({ notebookId }) => {
  const [analysis, setAnalysis] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  // Reload analysis whenever the notebook changes
  useEffect(() => {
    if (!notebookId) return;
    fetchAnalysis();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [notebookId]);

  const fetchAnalysis = async () => {
    setIsLoading(true);
    setError('');
    try {
      const result = await api.getGapAnalysis(notebookId); // ← pass notebookId
      setAnalysis(result);
    } catch (err) {
      setError('Failed to load progress data. Take some quizzes to generate data!');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="view-container animate-fade-in" style={{ height: '100%' }}>

      {isLoading ? (
        <div className="flex-center py-xl">
          <span className="spinner" style={{ width: '40px', height: '40px', borderWidth: '3px' }}></span>
        </div>
      ) : error ? (
        <div className="empty-state">
          <Target size={48} className="text-muted mb-md" />
          <p className="text-muted mb-lg">{error}</p>
        </div>
      ) : analysis ? (
        <div className="dashboard-grid">
          {/* Weak Topics */}
          <div className="glass-panel">
            <h2 className="flex-center gap-sm mb-lg" style={{ justifyContent: 'flex-start' }}>
              <TrendingDown className="text-error" /> Needs Attention
            </h2>
            {analysis.weak_topics?.length > 0 ? (
              <div className="gap-list">
                {analysis.weak_topics.map((topic, i) => (
                  <div key={i} className="gap-item" style={{ background: 'rgba(239, 68, 68, 0.05)', border: '1px solid rgba(239, 68, 68, 0.1)' }}>
                    <div className="flex-between">
                      <span style={{ fontWeight: 500 }}>{topic.topic}</span>
                      <span className="badge badge-error">{topic.accuracy}%</span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted">No weak topics found yet. Keep it up!</p>
            )}
          </div>

          {/* Strong Topics */}
          <div className="glass-panel">
            <h2 className="flex-center gap-sm mb-lg" style={{ justifyContent: 'flex-start' }}>
              <TrendingUp className="text-success" /> Strong Areas
            </h2>
            {analysis.strong_topics?.length > 0 ? (
              <div className="gap-list">
                {analysis.strong_topics.map((topic, i) => (
                  <div key={i} className="gap-item" style={{ background: 'rgba(16, 185, 129, 0.05)', border: '1px solid rgba(16, 185, 129, 0.1)' }}>
                    <div className="flex-between">
                      <span style={{ fontWeight: 500 }}>{topic.topic}</span>
                      <span className="badge badge-success">{topic.accuracy}%</span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted">No strong topics found yet. Keep practicing!</p>
            )}
          </div>

          {/* AI Suggestions */}
          {analysis.suggestions && (
            <div className="glass-panel" style={{ gridColumn: '1 / -1', marginTop: 'var(--spacing-lg)' }}>
              <h2 className="mb-md">AI Learning Suggestions</h2>
              <div className="quiz-output" style={{ fontSize: '1rem', lineHeight: '1.6' }}>
                {analysis.suggestions}
              </div>
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
};

export default ProgressHub;
