import React from 'react';
import Header from './common/Header';
import SearchBar from './SearchBar';
import QuizPanel from './QuizPanel';
import GapAnalysis from './GapAnalysis';
import DocumentUpload from './DocumentUpload';

function Dashboard() {
  return (
    <div className="dashboard">
      <Header />
      <main className="dashboard-content">
        <section className="dashboard-section">
          <DocumentUpload />
        </section>
        <section className="dashboard-section">
          <SearchBar />
        </section>
        <section className="dashboard-section">
          <QuizPanel />
        </section>
        <section className="dashboard-section">
          <GapAnalysis />
        </section>
      </main>
    </div>
  );
}

export default Dashboard;
