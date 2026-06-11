import React from 'react';

function LoadingSpinner() {
  return (
    <div className="spinner-container" role="status" aria-label="Loading">
      <div className="spinner"></div>
      <span className="spinner-text">Loading...</span>
    </div>
  );
}

export default LoadingSpinner;
