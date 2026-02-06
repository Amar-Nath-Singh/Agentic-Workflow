import React, { useCallback, useRef, useEffect } from 'react';
import {
  ReactFlow,
  Controls,
  Background,
  MiniMap,
  Panel,
  applyNodeChanges,
  applyEdgeChanges,
  Handle,
  Position
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useWorkflowStore, NODE_TYPE_CONFIG } from '../store/workflowStore';
import { Play, Square, Save, FolderOpen } from 'lucide-react';

const nodeIcons = {
  start: '▶',
  agent: '🤖',
  subagent: '👥',
  tool: '🔧',
  end: '⏹'
};

const inputNode = ({ data }) => (
  <div className="px-4 py-2 rounded-lg shadow-md min-w-[100px] text-center font-medium" style={{ backgroundColor: '#10b981' }}>
    <Handle type="source" position={Position.Right} id="agent-output" />
    <span className="mr-2">▶</span>
    {data.label}
  </div>
);

const outputNode = ({ data }) => (
  <div className="px-4 py-2 rounded-lg shadow-md min-w-[100px] text-center font-medium" style={{ backgroundColor: '#ef4444' }}>
    <Handle type="target" position={Position.Left} id="agent-input" />
    <span className="mr-2">⏹</span>
    {data.label}
  </div>
);

const agentNode = ({ data }) => {
  const config = NODE_TYPE_CONFIG.agent;
  return (
    <div 
      className="px-4 py-2 rounded-lg shadow-md min-w-[120px] text-center font-medium"
      style={{ backgroundColor: config.color }}
    >
      <Handle type="target" position={Position.Left} id="start-input" />
      <span className="mr-2">🤖</span>
      {data.label}
      <div className="flex gap-2 justify-center mt-1">
        <Handle type="source" position={Position.Bottom} id="tool-output" style={{ background: '#f59e0b' }} />
        <Handle type="source" position={Position.Bottom} id="subagent-output" style={{ background: '#8b5cf6' }} />
        <Handle type="source" position={Position.Right} id="end-output" />
      </div>
    </div>
  );
};

const subagentNode = ({ data }) => {
  const config = NODE_TYPE_CONFIG.subagent;
  return (
    <div 
      className="px-4 py-2 rounded-lg shadow-md min-w-[120px] text-center font-medium"
      style={{ backgroundColor: config.color }}
    >
      <Handle type="target" position={Position.Left} id="agent-input" />
      <span className="mr-2">👥</span>
      {data.label}
      <div className="flex gap-2 justify-center mt-1">
        <Handle type="source" position={Position.Bottom} id="tool-output" style={{ background: '#f59e0b' }} />
        <Handle type="source" position={Position.Right} id="end-output" />
      </div>
    </div>
  );
};

const toolNode = ({ data }) => {
  const config = NODE_TYPE_CONFIG.tool;
  return (
    <div 
      className="px-4 py-2 rounded-lg shadow-md min-w-[120px] text-center font-medium"
      style={{ backgroundColor: config.color }}
    >
      <Handle type="target" position={Position.Left} id="tool-input" />
      <span className="mr-2">🔧</span>
      {data.label}
    </div>
  );
};

const nodeTypes = {
  input: inputNode,
  output: outputNode,
  default: ({ data }) => {
    const nodeType = data.node_type || 'agent';
    switch (nodeType) {
      case 'agent': return agentNode({ data });
      case 'subagent': return subagentNode({ data });
      case 'tool': return toolNode({ data });
      default: return (
        <div className="px-4 py-2 rounded-lg shadow-md min-w-[100px] text-center font-medium" style={{ backgroundColor: '#3b82f6' }}>
          <Handle type="target" position={Position.Left} />
          {data.label}
          <Handle type="source" position={Position.Right} />
        </div>
      );
    }
  }
};

export function WorkflowEditor() {
  const reactFlowWrapper = useRef(null);

  const {
    nodes,
    edges,
    setNodes,
    setEdges,
    addNode,
    addEdge: storeAddEdge,
    setSelectedNode,
    detectCycles,
    saveWorkflow,
    loadWorkflows,
    isRunning,
    setExecutionState,
    setIsRunning,
    executeWorkflow,
    disconnectWebSocket,
    executionLogs,
    clearExecutionLogs
  } = useWorkflowStore();

  const onNodesChange = useCallback((changes) => {
    setNodes(applyNodeChanges(changes, nodes));
  }, [nodes, setNodes]);

  const onEdgesChange = useCallback((changes) => {
    setEdges(applyEdgeChanges(changes, edges));
  }, [edges, setEdges]);

  const onConnect = useCallback((params) => {
    const nodes = useWorkflowStore.getState().nodes;
    const sourceNode = nodes.find(n => n.id === params.source);
    const targetNode = nodes.find(n => n.id === params.target);

    if (!sourceNode || !targetNode) {
      console.warn('Source or target node not found');
      return;
    }

    const sourceType = sourceNode.data.node_type;
    const targetType = targetNode.data.node_type;
    const sourceHandle = params.sourceHandle;
    const targetHandle = params.targetHandle;

    const validConnections = {
      start: {
        'agent': ['agent-output']
      },
      agent: {
        'end': ['end-output'],
        'tool': ['tool-output'],
        'subagent': ['subagent-output']
      },
      subagent: {
        'end': ['end-output'],
        'tool': ['tool-output']
      },
      tool: {},
      end: {}
    };

    const isValid = validConnections[sourceType]?.[targetType]?.includes(sourceHandle) &&
                    (targetHandle === 'start-input' || targetHandle === 'agent-input' || targetHandle === 'tool-input');

    if (!isValid) {
      console.warn(`Invalid connection: ${sourceType} -> ${targetType}`);
      return;
    }

    storeAddEdge(params);
  }, [storeAddEdge]);

  const onNodeClick = useCallback((event, node) => {
    setSelectedNode(node);
  }, [setSelectedNode]);

  const onPaneClick = useCallback(() => {
    setSelectedNode(null);
  }, [setSelectedNode]);

  const handleDragOver = useCallback((event) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  const handleDrop = useCallback((event) => {
    event.preventDefault();
    const type = event.dataTransfer.getData('application/reactflow');
    if (!type) return;

    const reactFlowBounds = reactFlowWrapper.current.getBoundingClientRect();
    const position = {
      x: event.clientX - reactFlowBounds.left,
      y: event.clientY - reactFlowBounds.top
    };

    addNode(type, position);
  }, [addNode]);

  const handleRun = async () => {
    const cycles = detectCycles();
    if (cycles.length > 0) {
      const confirmed = window.confirm(
        'Cycles detected in workflow. This will create a loop. Continue?'
      );
      if (!confirmed) return;
    }

    setIsRunning(true);
    clearExecutionLogs();
    setExecutionState({ currentNode: 'Starting...', status: 'running' });

    try {
      await executeWorkflow({});
    } catch (error) {
      console.error('Execution failed:', error);
    }
  };

  const handleStop = () => {
    setIsRunning(false);
    setExecutionState(null);
    disconnectWebSocket();
  };

  useEffect(() => {
    loadWorkflows();
    return () => disconnectWebSocket();
  }, []);

  return (
    <div className="h-full flex flex-col">
      <div className="bg-white border-b px-4 py-2 flex items-center gap-2">
        <button
          onClick={handleRun}
          disabled={isRunning}
          className="flex items-center gap-2 px-3 py-1.5 bg-green-500 text-white rounded hover:bg-green-600 disabled:bg-gray-400"
        >
          <Play size={16} />
          Run
        </button>
        
        <button
          onClick={handleStop}
          disabled={!isRunning}
          className="flex items-center gap-2 px-3 py-1.5 bg-red-500 text-white rounded hover:bg-red-600 disabled:bg-gray-400"
        >
          <Square size={16} />
          Stop
        </button>
        
        <div className="border-l h-6 mx-2"></div>
        
        <button
          onClick={() => saveWorkflow()}
          className="flex items-center gap-2 px-3 py-1.5 bg-blue-500 text-white rounded hover:bg-blue-600"
        >
          <Save size={16} />
          Save
        </button>
        
        <button
          onClick={() => loadWorkflows()}
          className="flex items-center gap-2 px-3 py-1.5 bg-gray-500 text-white rounded hover:bg-gray-600"
        >
          <FolderOpen size={16} />
          Load
        </button>
      </div>

      <div className="flex-1 relative" ref={reactFlowWrapper}>
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={onNodeClick}
          onPaneClick={onPaneClick}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          nodeTypes={nodeTypes}
          fitView
        >
          <Controls />
          <MiniMap />
          <Background variant="dots" gap={12} size={1} />
          
          <Panel position="top-left" className="bg-white p-2 rounded shadow-lg">
            <div className="text-sm font-medium mb-2">Add Nodes</div>
            <div className="flex flex-col gap-1">
              <div
                draggable
                onDragStart={(e) => e.dataTransfer.setData('application/reactflow', 'start')}
                className="px-3 py-1.5 bg-green-500 text-white rounded cursor-move text-sm flex items-center gap-2"
              >
                <span>▶</span> Start
              </div>
              <div
                draggable
                onDragStart={(e) => e.dataTransfer.setData('application/reactflow', 'agent')}
                className="px-3 py-1.5 bg-blue-500 text-white rounded cursor-move text-sm flex items-center gap-2"
              >
                <span>🤖</span> Agent
              </div>
              <div
                draggable
                onDragStart={(e) => e.dataTransfer.setData('application/reactflow', 'subagent')}
                className="px-3 py-1.5 bg-indigo-500 text-white rounded cursor-move text-sm flex items-center gap-2"
              >
                <span>👥</span> Sub-Agent
              </div>
              <div
                draggable
                onDragStart={(e) => e.dataTransfer.setData('application/reactflow', 'tool')}
                className="px-3 py-1.5 bg-emerald-500 text-white rounded cursor-move text-sm flex items-center gap-2"
              >
                <span>🔧</span> Tool
              </div>
              <div
                draggable
                onDragStart={(e) => e.dataTransfer.setData('application/reactflow', 'end')}
                className="px-3 py-1.5 bg-red-500 text-white rounded cursor-move text-sm flex items-center gap-2"
              >
                <span>⏹</span> End
              </div>
            </div>
          </Panel>
          
          <Panel position="top-right" className="bg-white p-2 rounded shadow-lg w-64">
            <div className="text-sm font-medium mb-2">Tips</div>
            <ul className="text-xs text-gray-600 space-y-1">
              <li>Drag nodes to add them</li>
              <li>Click a node to edit properties</li>
              <li>Start → Agent (only)</li>
              <li>Agent → End | Tool | Sub-Agent</li>
              <li>Sub-Agent → End | Tool</li>
              <li>Tool (input only, invoked via {"{{TOOL:...}}"} syntax)</li>
              <li>End (input only, from Agent)</li>
            </ul>
          </Panel>
          
          {executionLogs.length > 0 && (
            <Panel position="bottom-right" className="bg-white p-2 rounded shadow-lg w-80 max-h-64 overflow-y-auto">
              <div className="text-sm font-medium mb-2">Execution Log</div>
              <div className="text-xs space-y-1">
                {executionLogs.slice(-10).map((log, i) => (
                  <div key={i} className={`p-1 rounded ${
                    log.type === 'node_started' ? 'bg-blue-100' :
                    log.type === 'node_completed' ? 'bg-green-100' :
                    log.type === 'failed' ? 'bg-red-100' :
                    'bg-gray-100'
                  }`}>
                    <span className="font-medium">{log.type}:</span> {log.node_label || log.status || ''}
                  </div>
                ))}
              </div>
            </Panel>
          )}
        </ReactFlow>
      </div>
    </div>
  );
}
