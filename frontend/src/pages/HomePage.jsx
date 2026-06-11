import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, BookOpen, Trash2, Sparkles, GraduationCap } from 'lucide-react';
import { api } from '../services/api';
import './HomePage.css';

const HomePage = () => {
  const [notebooks, setNotebooks] = useState([]);
  const [newName, setNewName] = useState('');
  const [isCreating, setIsCreating] = useState(false);
  const [showInput, setShowInput] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchNotebooks();
  }, []);

  const fetchNotebooks = async () => {
    setIsLoading(true);
    try {
      const data = await api.getNotebooks();
      setNotebooks(data);
    } catch (e) {
      console.error('Failed to fetch notebooks:', e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!newName.trim()) return;
    setIsCreating(true);
    try {
      const nb = await api.createNotebook(newName.trim());
      setNewName('');
      setShowInput(false);
      navigate(`/notebook/${nb.id}`);
    } catch (e) {
      console.error('Failed to create notebook:', e);
    } finally {
      setIsCreating(false);
    }
  };

  const handleDelete = async (e, id) => {
    e.stopPropagation();
    if (!window.confirm('Delete this notebook and all its data? This cannot be undone.')) return;
    try {
      await api.deleteNotebook(id);
      setNotebooks(prev => prev.filter(nb => nb.id !== id));
    } catch (e) {
      console.error('Failed to delete notebook:', e);
    }
  };

  const formatDate = (isoString) => {
    if (!isoString) return '';
    return new Date(isoString).toLocaleDateString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric'
    });
  };

  // Gradient colors per notebook (cycles through)
  const gradients = [
    'rgba(139, 92, 246, 0.15)',
    'rgba(59, 130, 246, 0.15)',
    'rgba(16, 185, 129, 0.15)',
    'rgba(245, 158, 11, 0.15)',
    'rgba(236, 72, 153, 0.15)',
    'rgba(99, 102, 241, 0.15)',
  ];

  return (
    <div className="home-page">
      {/* Hero Header */}
      <header className="home-header">
        <div className="home-brand">
          <div className="home-logo">
            <GraduationCap size={40} />
          </div>
          <h1>EduFlow</h1>
        </div>
        <p className="home-subtitle">Your personal AI-powered study notebooks</p>
      </header>

      {/* Main Content */}
      <div className="home-content">
        <div className="home-toolbar">
          <h2>My Notebooks</h2>

          {!showInput ? (
            <button className="btn btn-primary create-nb-btn" onClick={() => setShowInput(true)}>
              <Plus size={18} /> New Notebook
            </button>
          ) : (
            <form onSubmit={handleCreate} className="create-form">
              <input
                autoFocus
                className="input"
                placeholder="e.g. Biology Chapter 5..."
                value={newName}
                onChange={e => setNewName(e.target.value)}
                maxLength={60}
              />
              <button type="submit" className="btn btn-primary" disabled={isCreating || !newName.trim()}>
                {isCreating ? 'Creating...' : 'Create'}
              </button>
              <button type="button" className="btn btn-secondary" onClick={() => { setShowInput(false); setNewName(''); }}>
                Cancel
              </button>
            </form>
          )}
        </div>

        {isLoading ? (
          <div className="home-loading">
            <div className="spinner" style={{ width: '36px', height: '36px', borderWidth: '3px' }}></div>
          </div>
        ) : notebooks.length === 0 ? (
          <div className="empty-home">
            <div className="empty-icon">
              <Sparkles size={48} />
            </div>
            <h3>No notebooks yet</h3>
            <p>Create your first notebook to start your AI-powered study journey!</p>
            <button className="btn btn-primary mt-md" onClick={() => setShowInput(true)}>
              <Plus size={18} /> Create First Notebook
            </button>
          </div>
        ) : (
          <div className="notebooks-grid">
            {/* "New Notebook" card */}
            <div className="notebook-card new-card" onClick={() => setShowInput(true)}>
              <div className="new-card-inner">
                <Plus size={32} />
                <span>New Notebook</span>
              </div>
            </div>

            {/* Existing notebooks */}
            {notebooks.map((nb, index) => (
              <div
                key={nb.id}
                className="notebook-card glass-panel"
                onClick={() => navigate(`/notebook/${nb.id}`)}
                style={{ '--card-bg': gradients[index % gradients.length] }}
              >
                <div className="notebook-icon" style={{ background: gradients[index % gradients.length] }}>
                  <BookOpen size={28} />
                </div>
                <h3 className="notebook-name">{nb.name}</h3>
                <p className="notebook-meta">
                  {nb.document_count || 0} source{(nb.document_count || 0) !== 1 ? 's' : ''} · {formatDate(nb.created_at)}
                </p>
                <button
                  className="nb-delete-btn"
                  onClick={e => handleDelete(e, nb.id)}
                  title="Delete notebook"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default HomePage;
