'use client';

import { useState, useEffect } from 'react';
import { Send, Activity, Zap, Loader2 } from 'lucide-react';

interface RegistryModel {
  id?: string;
  name?: string;
  expected_params?: number;
  architecture?: string;
  checkpoint?: string;
  config?: { d_model?: number; n_layers?: number; n_heads?: number };
}

interface ModelInfo {
  id: string;
  name: string;
  params: number;
  status: string;
  architecture: string;
  checkpoint: string;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  modelId?: string;
  latencyMs?: number;
  error?: string;
}

interface ModelTestingCenterProps {
  onClose?: () => void;
}

export default function ModelTestingCenter({ onClose }: ModelTestingCenterProps) {
  const [selectedModel, setSelectedModel] = useState<string>('nexus-core-01-34m');
  const [comparisonMode, setComparisonMode] = useState(false);
  const [selectedModels, setSelectedModels] = useState<string[]>([]);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [modelStatus, setModelStatus] = useState<Record<string, string>>({});

  useEffect(() => {
    const fetchModels = async () => {
      try {
        const response = await fetch('http://localhost:8000/model/list');
        if (response.ok) {
          const data = await response.json();
          
          const modelList: ModelInfo[] = (data.models as RegistryModel[]).map((m) => ({
            id: m.id || m.name?.toLowerCase().replace(/\s+/g, '-') || m.name || 'unknown-model',
            name: m.name || 'unknown-model',
            params: m.expected_params || 0,
            status: String(data.status?.[m.name || '']?.runtime_status || 'unknown'),
            architecture: `${m.architecture || 'Transformer'} (${m.config?.d_model || '?'}/${m.config?.n_layers || '?'}/${m.config?.n_heads || '?'})`,
            checkpoint: m.checkpoint || 'unknown'
          }));
          
          setModels(modelList);
          
          const statusMap: Record<string, string> = {};
          modelList.forEach((m: ModelInfo) => {
            statusMap[m.id] = m.status === 'loaded' ? 'READY' : m.status.toUpperCase();
          });
          setModelStatus(statusMap);
        }
      } catch (error) {
        console.error('[Model Testing Center] Failed to fetch models:', error);
      }
    };
    
    fetchModels();
  }, []);

  const handleSendMessage = async (specificModelId?: string) => {
    if (!input.trim() || isLoading) return;
    
    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMessage]);
    const inputText = input;
    setInput('');
    
    if (comparisonMode && selectedModels.length > 0) {
      const promises = selectedModels.map(modelId => 
        sendToModel(modelId, inputText)
      );
      const results = await Promise.all(promises);
      setMessages(prev => [...prev, ...results.filter(r => r !== null)]);
    } else {
      const result = await sendToModel(specificModelId || selectedModel, inputText);
      if (result) setMessages(prev => [...prev, result]);
    }
  };

  const sendToModel = async (modelId: string, prompt: string): Promise<Message | null> => {
    setIsLoading(true);
    setModelStatus(prev => ({ ...prev, [modelId]: 'GENERATING' }));
    
    try {
      const startTime = Date.now();
      const response = await fetch('http://localhost:4000/api/v1/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        body: JSON.stringify({
          message: prompt,
          modelId: modelId
        })
      });
      
      const latencyMs = Date.now() - startTime;
      const data = await response.json();
      
      const assistantMessage: Message = {
        role: 'assistant',
        content: data.response || 'No response',
        timestamp: new Date(),
        modelId,
        latencyMs
      };
      
      setModelStatus(prev => ({ ...prev, [modelId]: 'READY' }));
      return assistantMessage;
    } catch (error) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `Error: ${String(error)}`,
        timestamp: new Date(),
        modelId,
        error: String(error)
      };
      
      setModelStatus(prev => ({ ...prev, [modelId]: 'FAILED' }));
      return errorMessage;
    } finally {
      setIsLoading(false);
    }
  };

  const formatParams = (params: number) => {
    if (params >= 1e9) return `${(params / 1e9).toFixed(1)}B`;
    if (params >= 1e6) return `${(params / 1e6).toFixed(1)}M`;
    if (params >= 1e3) return `${(params / 1e3).toFixed(1)}K`;
    return params.toString();
  };

  const toggleComparisonMode = () => {
    setComparisonMode(!comparisonMode);
    if (!comparisonMode) {
      setSelectedModels([selectedModel]);
    }
  };

  const toggleModelSelection = (modelId: string) => {
    if (selectedModels.includes(modelId)) {
      setSelectedModels(prev => prev.filter(id => id !== modelId));
    } else {
      setSelectedModels(prev => [...prev, modelId]);
    }
  };

  return (
    <div style={{ padding: '20px', height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div style={{ marginBottom: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2 style={{ fontSize: '20px', fontWeight: '600', margin: 0 }}>Model Testing Center</h2>
          <p style={{ color: 'var(--text-secondary)', margin: '4px 0 0 0' }}>
            Test and compare all NexusAI models
          </p>
        </div>
        <button
          onClick={onClose}
          style={{
            padding: '8px 16px',
            borderRadius: '6px',
            border: '1px solid var(--border-color)',
            background: 'var(--bg-primary)',
            cursor: 'pointer'
          }}
        >
          Close
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '280px 1fr', gap: '20px', flex: 1, minHeight: 0 }}>
        <div style={{
          background: 'var(--bg-secondary)',
          borderRadius: '12px',
          padding: '16px',
          border: '1px solid var(--border-color)',
          overflowY: 'auto'
        }}>
          <div style={{ marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <input
              type="checkbox"
              id="comparison-mode"
              checked={comparisonMode}
              onChange={toggleComparisonMode}
              style={{ cursor: 'pointer' }}
            />
            <label htmlFor="comparison-mode" style={{ fontSize: '14px', fontWeight: '500', cursor: 'pointer' }}>
              Comparison Mode
            </label>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {models.map(model => (
              <div
                key={model.id}
                onClick={() => comparisonMode ? toggleModelSelection(model.id) : setSelectedModel(model.id)}
                style={{
                  padding: '12px',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  border: comparisonMode 
                    ? '2px solid var(--border-color)' 
                    : '2px solid transparent',
                  background: 
                    comparisonMode 
                      ? (selectedModels.includes(model.id) ? 'var(--accent-primary)' : 'transparent')
                      : (selectedModel === model.id ? 'var(--accent-primary)' : 'transparent'),
                  transition: 'all 0.2s'
                }}
              >
                <div style={{ fontWeight: '600', fontSize: '13px', marginBottom: '4px' }}>
                  {model.name}
                </div>
                <div style={{ fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '4px' }}>
                  {formatParams(model.params)} params
                </div>
                <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
                  {model.architecture}
                </div>
                <div style={{ 
                  marginTop: '8px', 
                  fontSize: '11px', 
                  fontWeight: '500',
                  color: modelStatus[model.id] === 'READY' ? '#10b981' : 
                         modelStatus[model.id] === 'GENERATING' ? '#f59e0b' : '#ef4444'
                }}>
                  {modelStatus[model.id] || 'AVAILABLE'}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div style={{
          background: 'var(--bg-secondary)',
          borderRadius: '12px',
          padding: '16px',
          border: '1px solid var(--border-color)',
          display: 'flex',
          flexDirection: 'column',
          minHeight: 0
        }}>
          <div style={{ 
            borderBottom: '1px solid var(--border-color)', 
            paddingBottom: '12px', 
            marginBottom: '12px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
          }}>
            <div>
              <h3 style={{ fontSize: '16px', fontWeight: '600', margin: 0 }}>
                {comparisonMode ? `Comparing ${selectedModels.length} models` : models.find(m => m.id === selectedModel)?.name}
              </h3>
              <div style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px' }}>
                {comparisonMode ? 'Comparison mode' : 'Single model mode'}
              </div>
            </div>
            <button
              onClick={() => setMessages([])}
              style={{
                padding: '6px 12px',
                borderRadius: '6px',
                border: '1px solid var(--border-color)',
                background: 'var(--bg-primary)',
                cursor: 'pointer',
                fontSize: '12px'
              }}
            >
              Clear
            </button>
          </div>

          <div style={{ 
            flex: 1, 
            overflowY: 'auto', 
            marginBottom: '12px',
            display: 'flex',
            flexDirection: 'column',
            gap: '8px',
            maxHeight: '400px'
          }}>
            {messages.length === 0 && (
              <div style={{ 
                textAlign: 'center', 
                color: 'var(--text-secondary)', 
                padding: '40px' 
              }}>
                Select a model and start testing
              </div>
            )}
            
            {messages.map((msg, idx) => (
              <div
                key={idx}
                style={{
                  display: 'flex',
                  justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                  gap: '8px'
                }}
              >
                {msg.role === 'assistant' && (
                  <div style={{ 
                    width: '28px', 
                    height: '28px', 
                    borderRadius: '50%',
                    background: 'var(--accent-primary)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0
                  }}>
                    <Zap size={14} style={{ color: 'white' }} />
                  </div>
                )}
                
                <div style={{
                  maxWidth: '70%',
                  padding: '10px',
                  borderRadius: '10px',
                  background: msg.role === 'user' ? 'var(--accent-primary)' : 'var(--bg-primary)',
                  color: msg.role === 'user' ? 'white' : 'var(--text-primary)',
                  border: msg.error ? '1px solid #ef4444' : 'none',
                  fontSize: '13px'
                }}>
                  <div style={{ lineHeight: '1.4' }}>
                    {msg.content}
                  </div>
                  {msg.modelId && (
                    <div style={{ 
                      fontSize: '11px', 
                      color: 'var(--text-secondary)', 
                      marginTop: '6px',
                      display: 'flex',
                      gap: '10px',
                      alignItems: 'center'
                    }}>
                      <span>{models.find(m => m.id === msg.modelId)?.name}</span>
                      {msg.latencyMs && (
                        <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <Activity size={11} />
                          {msg.latencyMs}ms
                        </span>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div style={{ display: 'flex', justifyContent: 'center', padding: '20px' }}>
                <Loader2 size={20} className="animate-spin" style={{ color: 'var(--accent-primary)' }} />
              </div>
            )}
          </div>

          <div style={{ display: 'flex', gap: '8px' }}>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSendMessage();
                }
              }}
              placeholder="Test prompt (Bengali, English, Banglish, math, reasoning)..."
              disabled={isLoading}
              style={{
                flex: 1,
                padding: '10px',
                borderRadius: '8px',
                border: '1px solid var(--border-color)',
                background: 'var(--bg-primary)',
                color: 'var(--text-primary)',
                fontSize: '13px'
              }}
            />
            <button
              onClick={() => handleSendMessage()}
              disabled={isLoading || !input.trim()}
              style={{
                padding: '10px 16px',
                borderRadius: '8px',
                border: 'none',
                background: 'var(--accent-primary)',
                color: 'white',
                cursor: isLoading || !input.trim() ? 'not-allowed' : 'pointer',
                opacity: isLoading || !input.trim() ? 0.5 : 1,
                display: 'flex',
                alignItems: 'center',
                gap: '6px'
              }}
            >
              {isLoading ? (
                <Loader2 size={14} className="animate-spin" />
              ) : (
                <Send size={14} />
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
