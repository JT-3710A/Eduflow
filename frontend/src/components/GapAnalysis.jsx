import React, { useState } from 'react';
import { analyzeGaps } from '../services/api';
import ErrorMessage from './common/ErrorMessage';

function GapAnalysis() {
  const [results, setResults] = useState('');
  const [gaps, setGaps] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    setError(null);
    try {
      const parsed = JSON.parse(results);
      const data = await analyzeGaps(parsed);
      setGaps(data);
    } catch {
      setError('Invalid input. Paste valid JSON quiz results.');
    }
  };

  return (
    <div className="gap-analysis card">
      <h2>Knowledge Gap Analysis</h2>
      <textarea
        id="gap-input"
        value={results}
        onChange={e => setResults(e.target.value)}
        placeholder='Paste quiz results JSON, e.g. [{"topic":"Math","score":0.4}]'
        className="textarea"
        rows={4}
      />
      <button onClick={handleAnalyze} className="btn btn-secondary">Analyze Gaps</button>
      {error && <ErrorMessage message={error} />}
      {gaps && (
        <div className="gap-results">
          <h3>Weak Topics ({gaps.weak_count}/{gaps.total})</h3>
          <ul>{gaps.weak_topics?.map((t, i) => <li key={i} className="gap-item weak">{t}</li>)}</ul>
          <h3>Strong Topics</h3>
          <ul>{gaps.strong_topics?.map((t, i) => <li key={i} className="gap-item strong">{t}</li>)}</ul>
        </div>
      )}
    </div>
  );
}

export default GapAnalysis;
