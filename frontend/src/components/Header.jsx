import React from 'react';
import { PanelLeft, FileText, Github, Bot } from 'lucide-react';
import { useWorkflowStore } from '../store/workflowStore';

export function Header({ onToggleSidePanel }) {
  const { currentWorkflow, isDirty, clearWorkflow, workflows, isRunning, executionState, executionLogs } = useWorkflowStore();

  const getStatusText = () => {
    if (!isRunning && !executionState) return null;
    
    if (isRunning) {
      if (executionLogs.length > 0) {
        const lastLog = executionLogs[executionLogs.length - 1];
        if (lastLog?.node_label) {
          return `Running: ${lastLog.node_label}`;
        }
      }
      return 'Running...';
    }
    
    if (executionState?.status === 'completed') {
      return '✓ Completed';
    }
    
    if (executionState?.status === 'failed') {
      return '✗ Failed';
    }
    
    return null;
  };

  return (
    <header className="bg-white border-b px-4 py-3 flex items-center justify-between">
      <div className="flex items-center gap-4">
        <button
          onClick={onToggleSidePanel}
          className="p-2 hover:bg-gray-100 rounded"
          title="Toggle side panel"
        >
          <PanelLeft size={20} />
        </button>
        
        <h1 className="text-xl font-bold text-gray-800 flex items-center gap-2">
          <Bot size={24} className="text-blue-500" />
          Agent Workflow Editor
        </h1>
        
        {currentWorkflow && (
          <div className="flex items-center gap-2 text-sm text-gray-600">
            <FileText size={16} />
            <span>{currentWorkflow.name}</span>
            {isDirty && <span className="text-orange-500">*</span>}
          </div>
        )}
        
        {getStatusText() && (
          <div className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm flex items-center gap-2">
            <span className="animate-pulse">●</span>
            {getStatusText()}
          </div>
        )}
      </div>
      
      <div className="flex items-center gap-4">
        {workflows.length > 0 && (
          <div className="text-sm text-gray-500">
            {workflows.length} workflow{workflows.length !== 1 ? 's' : ''} saved
          </div>
        )}
        
        <button
          onClick={clearWorkflow}
          className="px-3 py-1.5 text-sm text-gray-600 hover:bg-gray-100 rounded"
        >
          New
        </button>
        
        <a
          href="https://github.com"
          target="_blank"
          rel="noopener noreferrer"
          className="p-2 hover:bg-gray-100 rounded text-gray-600"
          title="View on GitHub"
        >
          <Github size={20} />
        </a>
      </div>
    </header>
  );
}
