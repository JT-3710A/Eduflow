import React, { useRef, useState } from 'react';
import { uploadDocument } from '../services/api';
import LoadingSpinner from './common/LoadingSpinner';
import ErrorMessage from './common/ErrorMessage';

function DocumentUpload() {
  const fileRef = useRef();
  const [message, setMessage] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleUpload = async () => {
    const file = fileRef.current?.files[0];
    if (!file) { setError('Please select a file first.'); return; }
    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const result = await uploadDocument(file);
      setMessage(result.message);
    } catch {
      setError('Upload failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="document-upload card">
      <h2>Upload Document</h2>
      <div className="upload-controls">
        <input id="file-input" type="file" ref={fileRef} className="file-input" accept=".pdf,.txt,.docx,.md" />
        <button onClick={handleUpload} className="btn btn-primary" disabled={loading}>
          Upload
        </button>
      </div>
      {loading && <LoadingSpinner />}
      {error && <ErrorMessage message={error} />}
      {message && <p className="success-message">{message}</p>}
    </div>
  );
}

export default DocumentUpload;
