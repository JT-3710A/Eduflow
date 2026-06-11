import React, { useState } from 'react';
import { generateQuiz } from '../services/api';
import LoadingSpinner from './common/LoadingSpinner';
import ErrorMessage from './common/ErrorMessage';

function QuizPanel() {
  const [topic, setTopic] = useState('');
  const [numQuestions, setNumQuestions] = useState(5);
  const [quiz, setQuiz] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGenerate = async () => {
    if (!topic.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const result = await generateQuiz(topic, numQuestions);
      setQuiz(result.quiz);
    } catch (err) {
      setError('Failed to generate quiz. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="quiz-panel card">
      <h2>Quiz Generator</h2>
      <div className="quiz-controls">
        <input
          id="quiz-topic"
          type="text"
          value={topic}
          onChange={e => setTopic(e.target.value)}
          placeholder="Enter a topic (e.g., Machine Learning)"
          className="input"
        />
        <input
          id="quiz-num-questions"
          type="number"
          value={numQuestions}
          onChange={e => setNumQuestions(Number(e.target.value))}
          min={1} max={20}
          className="input input-small"
        />
        <button onClick={handleGenerate} className="btn btn-primary" disabled={loading}>
          Generate Quiz
        </button>
      </div>
      {loading && <LoadingSpinner />}
      {error && <ErrorMessage message={error} />}
      {quiz && <pre className="quiz-output">{quiz}</pre>}
    </div>
  );
}

export default QuizPanel;
