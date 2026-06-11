import React from 'react';

function ErrorMessage({ message }) {
  if (!message) return null;
  return (
    <div className="error-message" role="alert">
      <span className="error-icon">âš ï¸</span>
      {message}
    </div>
  );
}

export default ErrorMessage;
