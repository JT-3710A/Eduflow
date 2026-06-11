import React, { useState } from 'react';
import { searchDocuments } from '../services/api';
import LoadingSpinner from './common/LoadingSpinner';
import ErrorMessage from './common/ErrorMessage';

function SearchBar() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const data = await searchDocuments(query);
      setResults(data.results);
    } catch {
      setError('Search failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleSearch();
  };

  return (
    <div className="search-bar card">
      <h2>Semantic Search</h2>
      <div className="search-controls">
        <input
          id="search-input"
          type="text"
          value={query}
          onChange={e => setQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Search your documents..."
          className="input"
        />
        <button onClick={handleSearch} className="btn btn-primary" disabled={loading}>
          Search
        </button>
      </div>
      {loading && <LoadingSpinner />}
      {error && <ErrorMessage message={error} />}
      <ul className="results-list">
        {results.map((r, i) => <li key={i} className="result-item">{r}</li>)}
      </ul>
    </div>
  );
}

export default SearchBar;
