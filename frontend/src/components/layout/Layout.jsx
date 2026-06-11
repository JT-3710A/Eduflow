import React from 'react';
import { useParams } from 'react-router-dom';
import SourcesPanel from './SourcesPanel';
import WorkspacePanel from './WorkspacePanel';

const Layout = () => {
  const { notebookId } = useParams();

  return (
    <div className="app-shell" style={{ display: 'flex', flexDirection: 'row', width: '100vw', height: '100vh', overflow: 'hidden' }}>
      <SourcesPanel notebookId={notebookId} />
      <WorkspacePanel notebookId={notebookId} />
    </div>
  );
};

export default Layout;
