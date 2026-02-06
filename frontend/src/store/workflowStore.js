import { create } from 'zustand';
import { v4 as uuidv4 } from 'uuid';

const API_URL = 'http://localhost:3001/api';

const defaultNodes = [
  {
    id: 'start-1',
    type: 'input',
    data: { label: 'Start', node_type: 'start' },
    position: { x: 100, y: 100 },
    style: { backgroundColor: '#10b981', color: 'white', borderRadius: '8px' }
  },
  {
    id: 'agent-1',
    type: 'default',
    data: { 
      label: 'Agent', 
      node_type: 'agent',
      params: {
        model: 'gpt-4',
        system_prompt: 'You are a helpful assistant.',
        temperature: 0.7,
        allowed_tools: []
      }
    },
    position: { x: 300, y: 100 },
    style: { backgroundColor: '#3b82f6', color: 'white', borderRadius: '8px' }
  },
  {
    id: 'end-1',
    type: 'output',
    data: { label: 'End', node_type: 'end' },
    position: { x: 500, y: 100 },
    style: { backgroundColor: '#ef4444', color: 'white', borderRadius: '8px' }
  }
];

const defaultEdges = [
  { id: 'e1-2', source: 'start-1', target: 'agent-1' },
  { id: 'e2-3', source: 'agent-1', target: 'end-1' }
];

const NODE_TYPE_CONFIG = {
  start: { label: 'Start', color: '#10b981', icon: '▶' },
  agent: { label: 'Agent', color: '#3b82f6', icon: '🤖' },
  subagent: { label: 'Sub-Agent', color: '#6366f1', icon: '👥' },
  tool: { label: 'Tool', color: '#10b981', icon: '🔧' },
  end: { label: 'End', color: '#ef4444', icon: '⏹' }
};

const useWorkflowStore = create((set, get) => ({
  nodes: defaultNodes,
  edges: defaultEdges,
  workflows: [],
  selectedNode: null,
  currentWorkflow: null,
  executionState: null,
  executionLogs: [],
  isRunning: false,
  isDirty: false,
  availableTools: [],
  wsConnection: null,

  setNodes: (nodes) => set({ nodes, isDirty: true }),
  setEdges: (edges) => set({ edges, isDirty: true }),
  setSelectedNode: (node) => set({ selectedNode: node }),
  
  addNode: (type, position) => {
    const nodeConfig = NODE_TYPE_CONFIG[type] || { label: 'Node', color: '#6b7280', icon: '📦' };
    
    let params = {};
    if (type === 'agent') {
      params = {
        model: 'gpt-4',
        system_prompt: 'You are a helpful assistant.',
        temperature: 0.7,
        allowed_tools: []
      };
    } else if (type === 'subagent') {
      params = {
        workflow_id: '',
        task_description: '',
        input_from_context: '',
        output_to_context: '',
        can_use_tools: []
      };
    } else if (type === 'tool') {
      params = {
        tool_name: 'calculator',
        expression: ''
      };
    }
    
    const newNode = {
      id: uuidv4(),
      type: type === 'start' ? 'input' : type === 'end' ? 'output' : 'default',
      data: { 
        label: `${nodeConfig.label}`, 
        node_type: type, 
        params
      },
      position,
      style: { 
        backgroundColor: nodeConfig.color, 
        color: 'white', 
        borderRadius: '8px',
        padding: '10px'
      }
    };
    
    set(state => ({ 
      nodes: [...(state.nodes || []), newNode],
      isDirty: true
    }));
    
    return newNode;
  },

  updateNode: (nodeId, updates) => {
    set(state => ({
      nodes: state.nodes.map(node =>
        node.id === nodeId ? { ...node, ...updates } : node
      ),
      isDirty: true
    }));
  },

  removeNode: (nodeId) => {
    set(state => ({
      nodes: state.nodes.filter(node => node.id !== nodeId),
      edges: state.edges.filter(edge => edge.source !== nodeId && edge.target !== nodeId),
      selectedNode: state.selectedNode?.id === nodeId ? null : state.selectedNode,
      isDirty: true
    }));
  },

  addEdge: (connection) => {
    const { source, target, sourceHandle, targetHandle } = connection;
    const nodes = get().nodes;
    
    const sourceNode = nodes.find(n => n.id === source);
    const targetNode = nodes.find(n => n.id === target);
    
    if (!sourceNode || !targetNode) return null;

    const sourceType = sourceNode.data.node_type;
    const targetType = targetNode.data.node_type;

    const validConnections = {
      start: { agent: ['agent-output'] },
      agent: { end: ['end-output'], tool: ['tool-output'], subagent: ['subagent-output'] },
      subagent: { end: ['end-output'], tool: ['tool-output'] },
      tool: {},
      end: {}
    };

    const isValid = validConnections[sourceType]?.[targetType]?.includes(sourceHandle) &&
                    (targetHandle === 'start-input' || targetHandle === 'agent-input' || targetHandle === 'tool-input');

    if (!isValid) {
      console.warn(`Invalid connection: ${sourceType} -> ${targetType}`);
      return null;
    }

    const newEdge = {
      id: uuidv4(),
      source,
      target,
      sourceHandle,
      targetHandle,
      animated: sourceNode.data.node_type === 'subagent' || targetNode.data.node_type === 'subagent',
      style: sourceNode.data.node_type === 'subagent' || targetNode.data.node_type === 'subagent'
        ? { stroke: '#6366f1', strokeWidth: 2 }
        : { stroke: '#374151', strokeWidth: 1 }
    };
    
    set(state => ({
      edges: [...state.edges, newEdge],
      isDirty: true
    }));
    
    return newEdge;
  },

  removeEdge: (edgeId) => {
    set(state => ({
      edges: state.edges.filter(edge => edge.id !== edgeId),
      isDirty: true
    }));
  },

  detectCycles: () => {
    const { nodes, edges } = get();
    const adj = new Map();
    
    nodes.forEach(node => adj.set(node.id, []));
    edges.forEach(edge => {
      if (edge.source && edge.target) {
        adj.get(edge.source)?.push(edge.target);
      }
    });
    
    const visited = new Set();
    const recursionStack = new Set();
    const cycles = [];
    
    const dfs = (nodeId, path) => {
      visited.add(nodeId);
      recursionStack.add(nodeId);
      
      const neighbors = adj.get(nodeId) || [];
      for (const neighbor of neighbors) {
        if (!visited.has(neighbor)) {
          if (dfs(neighbor, [...path, neighbor])) return true;
        } else if (recursionStack.has(neighbor)) {
          cycles.push([...path, neighbor]);
          return true;
        }
      }
      
      recursionStack.delete(nodeId);
      return false;
    };
    
    nodes.forEach(node => {
      if (!visited.has(node.id)) {
        dfs(node.id, [node.id]);
      }
    });
    
    return cycles;
  },

  loadAvailableTools: async () => {
    try {
      const response = await fetch(`${API_URL}/tools`);
      const data = await response.json();
      set({ availableTools: data.tools || [] });
    } catch (error) {
      console.error('Failed to load tools:', error);
    }
  },

  loadWorkflows: async () => {
    try {
      const response = await fetch(`${API_URL}/workflows/`);
      const data = await response.json();
      set({ workflows: data.workflows || [] });
    } catch (error) {
      console.error('Failed to load workflows:', error);
    }
  },

  loadWorkflow: async (id) => {
    try {
      const response = await fetch(`${API_URL}/workflows/${id}`);
      if (response.ok) {
        const workflow = await response.json();
        set({ 
          nodes: workflow.nodes || [], 
          edges: workflow.edges || [],
          currentWorkflow: workflow,
          isDirty: false
        });
      }
    } catch (error) {
      console.error('Failed to load workflow:', error);
    }
  },

  saveWorkflow: async (name) => {
    const { nodes, edges, currentWorkflow } = get();
    const workflowData = {
      name: name || currentWorkflow?.name || 'Untitled Workflow',
      description: currentWorkflow?.description || '',
      shared_object: currentWorkflow?.shared_object || {},
      nodes,
      edges
    };
    
    try {
      const method = currentWorkflow?.id ? 'PUT' : 'POST';
      const url = currentWorkflow?.id 
        ? `${API_URL}/workflows/${currentWorkflow.id}` 
        : `${API_URL}/workflows/`;
      
      const response = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(workflowData)
      });
      
      if (response.ok) {
        const saved = await response.json();
        set({ currentWorkflow: saved, isDirty: false });
        await get().loadWorkflows();
        return saved;
      }
    } catch (error) {
      console.error('Failed to save workflow:', error);
    }
  },

  clearWorkflow: () => {
    set({ 
      nodes: [], 
      edges: [], 
      currentWorkflow: null,
      selectedNode: null,
      isDirty: false,
      executionLogs: []
    });
  },

  setExecutionState: (state) => set({ executionState: state }),
  setIsRunning: (isRunning) => set({ isRunning }),
  
  addExecutionLog: (log) => {
    set(state => ({
      executionLogs: [...state.executionLogs, log]
    }));
  },
  
  clearExecutionLogs: () => {
    set({ executionLogs: [] });
  },

  connectWebSocket: () => {
    const ws = new WebSocket('ws://localhost:3001/api/ws/execute');
    
    ws.onopen = () => {
      console.log('WebSocket connected');
    };
    
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      get().addExecutionLog(message);
      
      if (message.type === 'completed' || message.type === 'failed') {
        set({ isRunning: false });
      }
    };
    
    ws.onclose = () => {
      console.log('WebSocket disconnected');
    };
    
    set({ wsConnection: ws });
  },
  
  disconnectWebSocket: () => {
    const { wsConnection } = get();
    if (wsConnection) {
      wsConnection.close();
      set({ wsConnection: null });
    }
  },

  executeWorkflow: async (inputData = {}) => {
    const { currentWorkflow, wsConnection } = get();
    
    if (!currentWorkflow?.id) {
      console.error('No workflow loaded');
      return;
    }
    
    set({ isRunning: true, executionLogs: [] });
    
    if (!wsConnection || wsConnection.readyState !== WebSocket.OPEN) {
      get().connectWebSocket();
    }
    
    try {
      const response = await fetch(`${API_URL}/execute/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workflow_id: currentWorkflow.id,
          input_data: inputData
        })
      });
      
      if (!response.ok) {
        throw new Error('Execution failed');
      }
      
      const result = await response.json();
      return result;
    } catch (error) {
      console.error('Execute error:', error);
      set({ isRunning: false });
      throw error;
    }
  }
}));

export { useWorkflowStore, NODE_TYPE_CONFIG };
