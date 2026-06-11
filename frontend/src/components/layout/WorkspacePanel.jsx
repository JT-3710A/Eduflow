import React, { useState } from 'react';
import { MessageSquare, BrainCircuit, LineChart } from 'lucide-react';
import AITutor from '../views/AITutor';
import QuizArena from '../views/QuizArena';
import ProgressHub from '../views/ProgressHub';
import './WorkspacePanel.css';

const WorkspacePanel = ({ notebookId }) => {
  const [activeTab, setActiveTab] = useState('chat');

  return (
    <div className="workspace-panel">
      <header className="workspace-header">
        <div className="workspace-title">
          <h1>My Notebook</h1>
        </div>
        <div className="workspace-tabs">
          <button
            className={`tab-btn ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            <MessageSquare size={16} /> Chat
          </button>
          <button
            className={`tab-btn ${activeTab === 'quiz' ? 'active' : ''}`}
            onClick={() => setActiveTab('quiz')}
          >
            <BrainCircuit size={16} /> Quiz Arena
          </button>
          <button
            className={`tab-btn ${activeTab === 'progress' ? 'active' : ''}`}
            onClick={() => setActiveTab('progress')}
          >
            <LineChart size={16} /> Progress
          </button>
        </div>
      </header>

      <div className="workspace-content">
        {activeTab === 'chat'     && <AITutor     notebookId={notebookId} />}
        {activeTab === 'quiz'     && <QuizArena   notebookId={notebookId} />}
        {activeTab === 'progress' && <ProgressHub notebookId={notebookId} />}
      </div>
    </div>
  );
};

export default WorkspacePanel;
