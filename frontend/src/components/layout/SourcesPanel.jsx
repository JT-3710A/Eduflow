import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { FileText, Plus, Trash2, Loader2, AlertCircle, CheckCircle2 } from 'lucide-react';
import { api } from '../../services/api';
import './SourcesPanel.css';

const SourcesPanel = ({ notebookId }) => {
  const navigate = useNavigate();
  const [notebook, setNotebook] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isResetting, setIsResetting] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null);

  // Load notebook info + documents on mount / when notebookId changes
  useEffect(() => {
    if (!notebookId) return;
    fetchNotebook();
    fetchDocuments();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [notebookId]);

  const fetchNotebook = async () => {
    try {
      const nb = await api.getNotebook(notebookId);
      setNotebook(nb);
    } catch (e) {
      console.error('Failed to fetch notebook info:', e);
    }
  };

  const fetchDocuments = async () => {
    try {
      const data = await api.getDocuments(notebookId);
      // data.kb_status.status tells us if FAISS is active; 
      // we derive a simple doc list from the status info
      const status = data?.kb_status?.status || 'empty';
      const count  = data?.kb_status?.total_documents ?? 0;
      if (status === 'active' && count > 0) {
        // Build display entries (backend only returns count, not names — show generic entries)
        setDocuments(Array.from({ length: count }, (_, i) => `Source ${i + 1}`));
      } else {
        setDocuments([]);
      }
    } catch (e) {
      console.error('Failed to fetch documents:', e);
      setDocuments([]);
    }
  };

  const handleFileUpload = async (event) => {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    setIsUploading(true);
    setUploadStatus(null);

    let lastFilename = '';
    let uploadError = null;

    for (const file of Array.from(files)) {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('notebook_id', notebookId); // ← scope to this notebook
      try {
        const response = await api.uploadDocuments(formData);
        lastFilename = response.filename || file.name;
      } catch (error) {
        uploadError = error.response?.data?.message || `Failed to upload ${file.name}`;
        break;
      }
    }

    if (uploadError) {
      setUploadStatus({ type: 'error', message: uploadError });
    } else {
      setUploadStatus({ type: 'success', message: `✓ Added ${lastFilename}` });
      fetchDocuments();
      setTimeout(() => setUploadStatus(null), 3000);
    }

    setIsUploading(false);
    event.target.value = '';
  };

  const handleReset = async () => {
    if (!window.confirm('This will clear ALL sources from this notebook. Are you sure?')) return;

    setIsResetting(true);
    setUploadStatus(null);
    try {
      await api.resetKnowledgeBase(notebookId); // ← pass notebookId
      setDocuments([]);
      setUploadStatus({ type: 'success', message: 'Knowledge base cleared!' });
      setTimeout(() => setUploadStatus(null), 3000);
    } catch (error) {
      setUploadStatus({ type: 'error', message: 'Failed to clear knowledge base.' });
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <aside className="sources-panel">
      {/* ── Header ── */}
      <div className="sources-header">
        {/* Back to home */}
        <button
          className="back-home-btn"
          onClick={() => navigate('/')}
          title="Back to My Notebooks"
        >
          ← My Notebooks
        </button>

        {/* Notebook name */}
        <div className="brand flex-center gap-sm" style={{ marginTop: '0.5rem' }}>
          <div className="logo-glow"></div>
          <h2 style={{ fontSize: '1.1rem' }}>
            {notebook ? notebook.name : 'Loading...'}
          </h2>
        </div>
      </div>

      {/* ── Sources Section ── */}
      <div className="sources-content">
        <div className="sources-title-row mb-md">
          <h3 className="text-muted" style={{ fontSize: '0.8rem', textTransform: 'uppercase', letterSpacing: '1px' }}>
            Sources
          </h3>
          {documents.length > 0 && (
            <button
              className="clear-btn"
              onClick={handleReset}
              disabled={isResetting}
              title="Clear all sources"
            >
              {isResetting ? <Loader2 size={14} className="spin" /> : <Trash2 size={14} />}
            </button>
          )}
        </div>

        <div className="upload-section mb-lg">
          <input
            type="file"
            id="source-upload"
            accept=".pdf,.txt"
            multiple
            onChange={handleFileUpload}
            style={{ display: 'none' }}
            disabled={isUploading}
          />
          <label htmlFor="source-upload" className={`add-source-btn ${isUploading ? 'disabled' : ''}`}>
            {isUploading ? (
              <><Loader2 size={18} className="spin" /> Uploading...</>
            ) : (
              <><Plus size={18} /> Add Source</>
            )}
          </label>
        </div>

        {uploadStatus && (
          <div className={`status-pill ${uploadStatus.type} mb-md`}>
            {uploadStatus.type === 'success' ? <CheckCircle2 size={14} /> : <AlertCircle size={14} />}
            <span>{uploadStatus.message}</span>
          </div>
        )}

        <div className="sources-list">
          {documents.length === 0 ? (
            <div className="empty-sources text-muted text-sm text-center py-md">
              <p>No sources added yet.</p>
              <p className="mt-sm">Add PDFs or text files to build your knowledge base.</p>
            </div>
          ) : (
            documents.map((doc, i) => (
              <div key={i} className="source-item active">
                <FileText size={16} className="text-primary" />
                <span className="source-name truncate">{doc}</span>
              </div>
            ))
          )}
        </div>
      </div>

      {/* ── Footer ── */}
      <div className="sources-footer">
        <div className="user-profile">
          <div className="avatar text-sm">A</div>
          <span className="user-name">Admin</span>
        </div>
      </div>
    </aside>
  );
};

export default SourcesPanel;
