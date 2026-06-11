import React, { useState, useEffect } from 'react';
import { Play, CheckCircle2, XCircle, ArrowRight } from 'lucide-react';
import { api } from '../../services/api';
import './Views.css';

const QuizArena = ({ notebookId }) => {
  const [topic, setTopic] = useState('');
  const [quiz, setQuiz] = useState(null); // will hold {topic, questions: []}
  const [currentIdx, setCurrentIdx] = useState(0);
  const [isGenerating, setIsGenerating] = useState(false);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [result, setResult] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [fallbackNotebookId, setFallbackNotebookId] = useState(null);
  const [errorMessage, setErrorMessage] = useState('');

  // Reset quiz state when switching notebooks
  useEffect(() => {
    // If notebookId is not provided, fetch the first available notebook as fallback
    if (!notebookId) {
      api.getNotebooks()
        .then(notebooks => {
          if (notebooks && notebooks.length > 0) {
            setFallbackNotebookId(notebooks[0].id);
          } else {
            setErrorMessage('No notebooks available. Please create a notebook first.');
          }
        })
        .catch(err => {
          console.error('Failed to fetch notebooks', err);
          setErrorMessage('Error fetching notebooks.');
        });
    }
    setTopic('');
    setQuiz(null);
    setResult(null);
    setSelectedAnswer(null);
  }, [notebookId]);


  const effectiveNotebookId = notebookId || fallbackNotebookId;

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (!topic.trim()) return;

    setIsGenerating(true);
    setResult(null);
    setSelectedAnswer(null);
    setErrorMessage('');

    try {
      const response = await api.generateQuiz(topic, effectiveNotebookId, 7); // request 7 questions
      if (response.success) {
        setQuiz(response.quiz);
        setCurrentIdx(0);
      } else {
        setErrorMessage(response.message || 'Failed to generate quiz');
      }
    } catch (error) {
      console.error('Failed to generate quiz', error);
      setErrorMessage('Network error while generating quiz');
    } finally {
      setIsGenerating(false);
    }
  };


  const handleEvaluate = async () => {
    if (selectedAnswer === null) return;

    setIsSubmitting(true);
    setErrorMessage('');
    try {
      const currentQuestion = quiz.questions[currentIdx];
      const response = await api.evaluateQuiz({
        question: currentQuestion.question,
        options: currentQuestion.options,
        user_answer: selectedAnswer,
        correct_answer: currentQuestion.correct_answer,
        explanation: currentQuestion.explanation || '',
        topic: topic,
        notebook_id: effectiveNotebookId,
      });
      setResult(response);
    } catch (error) {
      console.error('Failed to evaluate', error);
      setErrorMessage('Network error while evaluating answer');
    } finally {
      setIsSubmitting(false);
    }
  };

  const nextQuestion = () => {
    // Move to next question or finish quiz
    if (currentIdx + 1 < (quiz?.questions?.length || 0)) {
      setCurrentIdx(currentIdx + 1);
      setResult(null);
      setSelectedAnswer(null);
    } else {
      // All done – reset state for a new quiz
      setQuiz(null);
      setResult(null);
      setSelectedAnswer(null);
    }
  };

  return (
    <div className="view-container animate-fade-in" style={{ height: '100%' }}>
        {errorMessage && (
          <div className="alert alert-error" style={{ marginBottom: '1rem' }}>
            {errorMessage}
          </div>
        )}

      {!quiz ? (
        <div className="glass-panel text-center" style={{ maxWidth: '600px', margin: '0 auto' }}>
          <h2 className="mb-md">Ready to challenge yourself?</h2>
          <form onSubmit={handleGenerate}>
            <div className="input-wrapper mb-lg">
              <input
                type="text"
                className="input"
                placeholder="Enter a topic (e.g., Photosynthesis, Python basics)..."
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                style={{ textAlign: 'center', fontSize: '1.1rem', padding: '1rem' }}
              />
            </div>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={isGenerating || !topic.trim()}
              style={{ width: '100%', padding: '1rem', fontSize: '1.1rem' }}
            >
              {isGenerating ? (
                <><span className="spinner"></span> Generating Quiz...</>
              ) : (
                <><Play size={20} /> Start Quiz</>
              )}
            </button>
          </form>
        </div>
      ) : (
        <div className="glass-panel" style={{ maxWidth: '800px', margin: '0 auto' }}>
          <div className="flex-between mb-lg">
            <span className="badge badge-success">Topic: {topic}</span>
            <span>Question {currentIdx + 1} of {quiz.questions.length}</span>
          </div>

          <h2 className="mb-xl" style={{ fontSize: '1.5rem', lineHeight: '1.4' }}>{quiz.questions[currentIdx].question}</h2>

          <div className="quiz-options" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {quiz.questions[currentIdx].options.map((opt, i) => {
              const isSelected   = selectedAnswer === i;
              const isSubmitted  = result !== null;
              const isCorrect    = isSubmitted && quiz.questions[currentIdx].correct_answer === i;
              const isWrong      = isSubmitted && isSelected && quiz.questions[currentIdx].correct_answer !== i;

              let borderStyle = '1px solid var(--border-light)';
              if (isSelected && !isSubmitted) borderStyle = '2px solid var(--primary)';
              if (isCorrect) borderStyle = '2px solid var(--color-success)';
              if (isWrong)   borderStyle = '2px solid var(--color-error)';

              return (
                <div
                  key={i}
                  className="quiz-option"
                  onClick={() => !isSubmitted && setSelectedAnswer(i)}
                  style={{
                    padding: '1.25rem',
                    borderRadius: 'var(--radius)',
                    background: isSelected ? 'rgba(139, 92, 246, 0.1)' : 'var(--bg-surface)',
                    border: borderStyle,
                    cursor: isSubmitted ? 'default' : 'pointer',
                    transition: 'all 0.2s',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <span style={{ fontSize: '1.1rem' }}>{opt}</span>
                  {isCorrect && <CheckCircle2 className="text-success" />}
                  {isWrong && <XCircle className="text-error" />}
                </div>
              );
            })}
          </div>

          <div className="mt-xl flex-between">
            {!result ? (
              <button
                className="btn btn-primary"
                onClick={handleEvaluate}
                disabled={selectedAnswer === null || isSubmitting}
                style={{ width: '100%', padding: '1rem' }}
              >
                {isSubmitting ? 'Evaluating...' : 'Submit Answer'}
              </button>
            ) : (
              <div style={{ width: '100%' }}>
                <div className={`alert ${result.is_correct ? 'alert-success' : 'alert-error'} mb-lg`}>
                  {result.is_correct ? <CheckCircle2 /> : <XCircle />}
                  <div>
                    <strong>{result.is_correct ? 'Correct!' : 'Incorrect.'}</strong>
                    <p className="mt-sm">{result.feedback || result.explanation}</p>
                  </div>
                </div>
                <button className="btn btn-primary" onClick={nextQuestion} style={{ width: '100%' }}>
                  {currentIdx + 1 < quiz.questions.length ? 'Next Question' : 'Finish Quiz'} <ArrowRight size={20} />
                </button>
              </div>
            )}
          </div>
        </div>
      )}

        
      )}
    </div>
  );
};

export default QuizArena;
