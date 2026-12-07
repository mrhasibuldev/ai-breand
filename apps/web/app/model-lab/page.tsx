'use client';

/**
 * NexusAI Model Lab
 * 
 * Real-time testing interface for all NexusAI models.
 * Allows model selection, live conversation, and comparison.
 */

import { useState, useEffect } from 'react';
import { Send, Cpu, Activity, Zap, Loader2 } from 'lucide-react';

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

export default function ModelLab() {
  const [selectedModel, setSelectedModel] = useState<string>('nexus-core-01-34m');
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [modelStatus, setModelStatus] = useState<Record<string, string>>({});

  // Load model list from ML service
  useEffect(() => {
    const fetchModels = async () => {
      try {
        const response = await fetch('http://localhost:8000/model/list');
        if (response.ok) {
          const data = await response.json();
          console.log('[Model Lab] Models loaded:', data);
          
          // Transform registry data to ModelInfo format
          const modelList: ModelInfo[] = (data.models as RegistryModel[]).map((m) => ({
            id: m.id || m.name?.toLowerCase().replace(/\s+/g, '-') || m.name || 'unknown-model',
            name: m.name || 'unknown-model',
            params: m.expected_params || 0,
            status: String(data.status?.[m.name || '']?.runtime_status || 'unknown'),
            architecture: `${m.architecture || 'Transformer'} (${m.config?.d_model || '?'}/${m.config?.n_layers || '?'}/${m.config?.n_heads || '?'})`,
            checkpoint: m.checkpoint || 'unknown'
          }));
          
          setModels(modelList);
          
          // Set initial status
          const statusMap: Record<string, string> = {};
          modelList.forEach((m: ModelInfo) => {
            statusMap[m.id] = m.status === 'loaded' ? 'READY' : m.status.toUpperCase();
          });
          setModelStatus(statusMap);
        }
      } catch (error) {
        console.error('[Model Lab] Failed to fetch models:', error);
        // Fallback to static list
        setModels([
          {
            id: 'nexus-core-01-34m',
            name: 'NexusAI Core-01 34M',
            params: 34543424,
            status: 'ready',
            architecture: 'Transformer (384/16/12)',
            checkpoint: 'checkpoints_core01_34m/checkpoint_maxsteps_34M.pt'
          }
        ]);
      }
    };
    
    fetchModels();
  }, []);

  const handleSendMessage = async () => {
    if (!input.trim() || isLoading) return;
    
    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    setModelStatus(prev => ({ ...prev, [selectedModel]: 'GENERATING' }));
    
    try {
      const startTime = Date.now();
      const response = await fetch('http://localhost:4000/api/v1/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        body: JSON.stringify({
          message: input,
          modelId: selectedModel
        })
      });
      
      const latencyMs = Date.now() - startTime;
      const data = await response.json();
      
      const assistantMessage: Message = {
        role: 'assistant',
        content: data.response || 'No response',
        timestamp: new Date(),
        modelId: selectedModel,
        latencyMs
      };
      
      setMessages(prev => [...prev, assistantMessage]);
      setModelStatus(prev => ({ ...prev, [selectedModel]: 'READY' }));
    } catch (error) {
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Error: Failed to get response from model',
        timestamp: new Date(),
        modelId: selectedModel,
        error: String(error)
      };
      
      setMessages(prev => [...prev, errorMessage]);
      setModelStatus(prev => ({ ...prev, [selectedModel]: 'FAILED' }));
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

  return (
    <div className="model-lab-container" style={{ padding: '20px', maxWidth: '1400px', margin: '0 auto' }}>
      <div style={{ marginBottom: '24px' }}>
        <h1 style={{ fontSize: '28px', fontWeight: '600', marginBottom: '8px' }}>
          NexusAI Model Lab
        </h1>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '16px' }}>
          Real-time testing interface for all NexusAI models
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: '24px', alignItems: 'start' }}>
        {/* Model Selection Panel */}
        <div style={{
          background: 'var(--bg-secondary)',
          borderRadius: '12px',
          padding: '16px',
          border: '1px solid var(--border-color)'
        }}>
          <h2 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>
            Available Models
          </h2>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {models.map(model => (
              <div
                key={model.id}
                onClick={() => setSelectedModel(model.id)}
                style={{
                  padding: '12px',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  border: '2px solid',
                  borderColor: selectedModel === model.id ? 'var(--accent-primary)' : 'transparent',
                  background: selectedModel === model.id ? 'var(--accent-primary)' : 'transparent',
                  transition: 'all 0.2s'
                }}
              >
                <div style={{ fontWeight: '600', fontSize: '14px', marginBottom: '4px' }}>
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
                  {modelStatus[model.id] || 'READY'}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Chat Interface */}
        <div style={{
          background: 'var(--bg-secondary)',
          borderRadius: '12px',
          padding: '16px',
          border: '1px solid var(--border-color)',
          minHeight: '600px',
          display: 'flex',
          flexDirection: 'column'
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
              <h2 style={{ fontSize: '18px', fontWeight: '600', margin: 0 }}>
                Live Conversation
              </h2>
              <div style={{ fontSize: '13px', color: 'var(--text-secondary)', marginTop: '4px' }}>
                Active: {models.find(m => m.id === selectedModel)?.name}
              </div>
            </div>
            <button
              onClick={() => setMessages([])}
              style={{
                padding: '8px 16px',
                borderRadius: '6px',
                border: '1px solid var(--border-color)',
                background: 'var(--bg-primary)',
                cursor: 'pointer',
                fontSize: '13px'
              }}
            >
              Clear Chat
            </button>
          </div>

          {/* Messages */}
          <div style={{ 
            flex: 1, 
            overflowY: 'auto', 
            marginBottom: '12px',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            maxHeight: '400px'
          }}>
            {messages.length === 0 && (
              <div style={{ 
                textAlign: 'center', 
                color: 'var(--text-secondary)', 
                padding: '40px' 
              }}>
                Start a conversation to test the model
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
                    width: '32px', 
                    height: '32px', 
                    borderRadius: '50%',
                    background: 'var(--accent-primary)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0
                  }}>
                    <Zap size={16} style={{ color: 'white' }} />
                  </div>
                )}
                
                <div style={{
                  maxWidth: '70%',
                  padding: '12px',
                  borderRadius: '12px',
                  background: msg.role === 'user' ? 'var(--accent-primary)' : 'var(--bg-primary)',
                  color: msg.role === 'user' ? 'white' : 'var(--text-primary)',
                  border: msg.error ? '1px solid #ef4444' : 'none'
                }}>
                  <div style={{ fontSize: '14px', lineHeight: '1.5' }}>
                    {msg.content}
                  </div>
                  {msg.modelId && (
                    <div style={{ 
                      fontSize: '11px', 
                      color: 'var(--text-secondary)', 
                      marginTop: '8px',
                      display: 'flex',
                      gap: '12px',
                      alignItems: 'center'
                    }}>
                      <span>{models.find(m => m.id === msg.modelId)?.name}</span>
                      {msg.latencyMs && (
                        <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <Activity size={12} />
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
                <Loader2 size={24} className="animate-spin" style={{ color: 'var(--accent-primary)' }} />
              </div>
            )}
          </div>

          {/* Input */}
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
              placeholder="Type a message (Bengali, English, or Banglish)..."
              disabled={isLoading}
              style={{
                flex: 1,
                padding: '12px',
                borderRadius: '8px',
                border: '1px solid var(--border-color)',
                background: 'var(--bg-primary)',
                color: 'var(--text-primary)',
                fontSize: '14px'
              }}
            />
            <button
              onClick={handleSendMessage}
              disabled={isLoading || !input.trim()}
              style={{
                padding: '12px 20px',
                borderRadius: '8px',
                border: 'none',
                background: 'var(--accent-primary)',
                color: 'white',
                cursor: isLoading || !input.trim() ? 'not-allowed' : 'pointer',
                opacity: isLoading || !input.trim() ? 0.5 : 1,
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
              }}
            >
              {isLoading ? (
                <Loader2 size={16} className="animate-spin" />
              ) : (
                <Send size={16} />
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Performance Info */}
      <div style={{ 
        marginTop: '24px', 
        padding: '16px',
        background: 'var(--bg-secondary)',
        borderRadius: '12px',
        border: '1px solid var(--border-color)'
      }}>
        <h3 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '12px' }}>
          System Information
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', fontSize: '13px' }}>
          <div>
            <div style={{ color: 'var(--text-secondary)', marginBottom: '4px' }}>Device</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Cpu size={16} />
              CPU
            </div>
          </div>
          <div>
            <div style={{ color: 'var(--text-secondary)', marginBottom: '4px' }}>Available Models</div>
            <div>{models.length}</div>
          </div>
          <div>
            <div style={{ color: 'var(--text-secondary)', marginBottom: '4px' }}>Inference Backend</div>
            <div>Python ML Service (localhost:8000)</div>
          </div>
        </div>
      </div>
    </div>
  );
}
