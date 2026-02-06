import React from 'react';
import { X, Trash2 } from 'lucide-react';
import { useWorkflowStore, NODE_TYPE_CONFIG } from '../store/workflowStore';

export function SidePanel({ onClose }) {
  const { 
    selectedNode, 
    updateNode, 
    removeNode, 
    nodes, 
    edges, 
    workflows,
    availableTools,
    loadAvailableTools
  } = useWorkflowStore();

  React.useEffect(() => {
    loadAvailableTools();
  }, []);

  if (!selectedNode) {
    return (
      <div className="w-80 bg-white border-l h-full flex flex-col">
        <div className="p-4 border-b flex justify-between items-center">
          <h2 className="font-semibold">Properties</h2>
          <button onClick={onClose} className="text-gray-500 hover:text-gray-700">
            <X size={20} />
          </button>
        </div>
        <div className="p-4 text-gray-500 text-center">
          Select a node to edit its properties
        </div>
      </div>
    );
  }

  const nodeType = selectedNode.data?.node_type || 'agent';
  const config = NODE_TYPE_CONFIG[nodeType] || NODE_TYPE_CONFIG.agent;

  const handleUpdate = (field, value) => {
    if (field === 'label') {
      updateNode(selectedNode.id, { data: { ...selectedNode.data, label: value } });
    } else {
      updateNode(selectedNode.id, { 
        data: { 
          ...selectedNode.data, 
          params: { ...selectedNode.data.params, [field]: value } 
        } 
      });
    }
  };

  const handleParamsChange = (newParams) => {
    updateNode(selectedNode.id, { 
      data: { ...selectedNode.data, params: { ...selectedNode.data.params, ...newParams } } 
    });
  };

  const incomingEdges = edges.filter(e => e.target === selectedNode.id);
  const outgoingEdges = edges.filter(e => e.source === selectedNode.id);

  const renderAgentParams = () => {
    const params = selectedNode.data?.params || {};
    
    return (
      <>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Model</label>
          <select
            value={params.model || 'gpt-4'}
            onChange={(e) => handleUpdate('model', e.target.value)}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="gpt-4">GPT-4</option>
            <option value="gpt-4-turbo">GPT-4 Turbo</option>
            <option value="gpt-3.5-turbo">GPT-3.5 Turbo</option>
            <option value="claude-3-opus">Claude 3 Opus</option>
            <option value="claude-3-sonnet">Claude 3 Sonnet</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            System Prompt
            <span className="text-xs text-gray-500 ml-2">Instructions for the agent</span>
          </label>
          <textarea
            value={params.system_prompt || ''}
            onChange={(e) => handleUpdate('system_prompt', e.target.value)}
            rows={4}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="You are a helpful assistant..."
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Temperature: {params.temperature || 0.7}
          </label>
          <input
            type="range"
            min="0"
            max="2"
            step="0.1"
            value={params.temperature || 0.7}
            onChange={(e) => handleUpdate('temperature', parseFloat(e.target.value))}
            className="w-full"
          />
          <p className="text-xs text-gray-500 mt-1">
            Lower = more focused, Higher = more creative
          </p>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Allowed Tools
            <span className="text-xs text-gray-500 ml-2">Select tools for this agent</span>
          </label>
          <div className="space-y-1 max-h-40 overflow-y-auto border rounded p-2">
            {availableTools.map(tool => (
              <label key={tool.name} className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={(params.allowed_tools || []).includes(tool.name)}
                  onChange={(e) => {
                    const current = params.allowed_tools || [];
                    const updated = e.target.checked
                      ? [...current, tool.name]
                      : current.filter(t => t !== tool.name);
                    handleUpdate('allowed_tools', updated);
                  }}
                />
                <span className="text-sm">{tool.name}</span>
              </label>
            ))}
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Use {"{{TOOL:toolName:param=value}}"} syntax in prompts
          </p>
        </div>
      </>
    );
  };

  const renderSubAgentParams = () => {
    const params = selectedNode.data?.params || {};
    
    return (
      <>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Sub-Workflow
            <span className="text-xs text-gray-500 ml-2">Workflow to delegate to</span>
          </label>
          <select
            value={params.workflow_id || ''}
            onChange={(e) => handleUpdate('workflow_id', e.target.value)}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Select a workflow...</option>
            {workflows.map(wf => (
              <option key={wf.id} value={wf.id}>{wf.name}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Task Description
            <span className="text-xs text-gray-500 ml-2">What the sub-agent should do</span>
          </label>
          <textarea
            value={params.task_description || ''}
            onChange={(e) => handleUpdate('task_description', e.target.value)}
            rows={3}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Research the latest AI news and provide a summary..."
          />
        </div>

          <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Input from Context
            <span className="text-xs text-gray-500 ml-2">Optional: {'${...}'}</span>
          </label>
          <input
            type="text"
            value={params.input_from_context || ''}
            onChange={(e) => handleUpdate('input_from_context', e.target.value)}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="${node.agent-1.output}"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Output to Context
            <span className="text-xs text-gray-500 ml-2">Where to store result</span>
          </label>
          <input
            type="text"
            value={params.output_to_context || ''}
            onChange={(e) => handleUpdate('output_to_context', e.target.value)}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="research_result"
          />
        </div>
      </>
    );
  };

  const renderToolParams = () => {
    const params = selectedNode.data?.params || {};
    const toolName = params.tool_name || 'calculator';
    
    return (
      <>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Tool</label>
          <select
            value={toolName}
            onChange={(e) => handleUpdate('tool_name', e.target.value)}
            className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {availableTools.map(tool => (
              <option key={tool.name} value={tool.name}>{tool.name}</option>
            ))}
          </select>
        </div>

        {toolName === 'calculator' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Expression</label>
            <input
              type="text"
              value={params.expression || ''}
              onChange={(e) => handleUpdate('expression', e.target.value)}
              className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="2 + 5 * 3"
            />
          </div>
        )}

        {toolName === 'web_search' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Query</label>
            <input
              type="text"
              value={params.query || ''}
              onChange={(e) => handleUpdate('query', e.target.value)}
              className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="weather in Paris"
            />
          </div>
        )}

        {toolName === 'read_file' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Path</label>
            <input
              type="text"
              value={params.path || ''}
              onChange={(e) => handleUpdate('path', e.target.value)}
              className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="/data/input.txt"
            />
          </div>
        )}

        {toolName === 'write_file' && (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Path</label>
              <input
                type="text"
                value={params.path || ''}
                onChange={(e) => handleUpdate('path', e.target.value)}
                className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="/data/output.txt"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Content</label>
              <textarea
                value={params.content || ''}
                onChange={(e) => handleUpdate('content', e.target.value)}
                rows={4}
                className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Text to write..."
              />
            </div>
          </>
        )}

        {toolName === 'http_request' && (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">URL</label>
              <input
                type="text"
                value={params.url || ''}
                onChange={(e) => handleUpdate('url', e.target.value)}
                className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="https://api.example.com/data"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Method</label>
              <select
                value={params.method || 'GET'}
                onChange={(e) => handleUpdate('method', e.target.value)}
                className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="GET">GET</option>
                <option value="POST">POST</option>
                <option value="PUT">PUT</option>
                <option value="DELETE">DELETE</option>
              </select>
            </div>
          </>
        )}

        {toolName === 'json_parse' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">JSON String</label>
            <textarea
              value={params.json_string || ''}
              onChange={(e) => handleUpdate('json_string', e.target.value)}
              rows={4}
              className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder='{"key": "value"}'
            />
          </div>
        )}
      </>
    );
  };

  return (
    <div className="w-80 bg-white border-l h-full flex flex-col">
      <div className="p-4 border-b flex justify-between items-center">
        <h2 className="font-semibold">Properties</h2>
        <button onClick={onClose} className="text-gray-500 hover:text-gray-700">
          <X size={20} />
        </button>
      </div>
      
      <div className="p-4 flex-1 overflow-y-auto">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Node Type</label>
            <div 
              className="px-3 py-2 rounded text-sm capitalize flex items-center gap-2"
              style={{ backgroundColor: config.color, color: 'white' }}
            >
              <span>{config.icon}</span>
              {config.label}
            </div>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Label</label>
            <input
              type="text"
              value={selectedNode.data.label}
              onChange={(e) => handleUpdate('label', e.target.value)}
              className="w-full px-3 py-2 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          {nodeType === 'agent' && renderAgentParams()}
          {nodeType === 'subagent' && renderSubAgentParams()}
          {nodeType === 'tool' && renderToolParams()}

          <div className="pt-4 border-t">
            <h3 className="font-medium text-gray-700 mb-2">Connections</h3>
            <div className="text-sm space-y-1">
              <div className="flex justify-between">
                <span className="text-gray-500">Incoming:</span>
                <span className={incomingEdges.length > 0 ? 'text-green-600' : 'text-red-600'}>
                  {incomingEdges.length > 0 ? 'Connected' : 'Not connected'}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Outgoing:</span>
                <span className={outgoingEdges.length > 0 ? 'text-green-600' : 'text-red-600'}>
                  {outgoingEdges.length > 0 ? 'Connected' : 'Not connected'}
                </span>
              </div>
            </div>
          </div>
          
          <div className="pt-4 border-t">
            <h3 className="font-medium text-gray-700 mb-2">Node ID</h3>
            <div className="text-xs text-gray-500 font-mono break-all">
              {selectedNode.id}
            </div>
          </div>
        </div>
      </div>
      
      <div className="p-4 border-t">
        <button
          onClick={() => {
            removeNode(selectedNode.id);
          }}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600"
        >
          <Trash2 size={18} />
          Delete Node
        </button>
      </div>
    </div>
  );
}
