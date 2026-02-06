import React, { useState } from 'react';
import { WorkflowEditor } from './components/WorkflowEditor';
import { SidePanel } from './components/SidePanel';
import { Header } from './components/Header';
import { useWorkflowStore } from './store/workflowStore';

function App() {
  const [showSidePanel, setShowSidePanel] = useState(true);

  return (
    <div className="h-screen flex flex-col bg-gray-100">
      <Header onToggleSidePanel={() => setShowSidePanel(!showSidePanel)} />
      
      <div className="flex-1 flex overflow-hidden">
        <div className={`flex-1 ${showSidePanel ? 'mr-80' : ''} transition-all duration-300`}>
          <WorkflowEditor />
        </div>
        
        {showSidePanel && (
          <SidePanel onClose={() => setShowSidePanel(false)} />
        )}
      </div>
    </div>
  );
}

export default App;
