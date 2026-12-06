'use client';

/**
 * API Playground Component
 *
 * Allows developers to test the Public API with:
 * - Model selection
 * - Message input
 * - Parameter configuration
 * - Real API requests
 * - Response display
 * - Request metadata
 *
 * @component
 */

import { useState } from 'react';
import { Send, Play, Copy, CheckCircle, AlertCircle, Clock, Cpu, Code } from 'lucide-react';

interface Model {
  id: string;
  name: string;
  description: string;
  capabilities: string[];
}

interface ChatResponse {
  id: string;
  model: string;
  choices: Array<{
    index: number;
    message: { role: string; content: string };
    finish_reason: string;
  }>;
  usage: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

export default function APIPlayground() {
  const [models, setModels] = useState<Model[]>([]);
  const [selectedModel, setSelectedModel] = useState('nexus-core-01');
  const [message, setMessage] = useState('');
  const [maxTokens, setMaxTokens] = useState(128);
  const [temperature, setTemperature] = useState(0.7);
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<ChatResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [latency, setLatency] = useState<number | null>(null);
  const [copiedRequest, setCopiedRequest] = useState(false);
  const [copiedResponse, setCopiedResponse] = useState(false);

  const fetchModels = async () => {
    try {
      const res = await fetch('/api/v1/models', { credentials: 'include' });
      const data = await res.json();
      setModels(data.data || []);
    } catch (err) {
      console.error('[Playground] Failed to fetch models:', err);
    }
  };

  useState(() => {
    fetchModels();
  });

  const sendRequest = async () => {
    if (!message.trim()) {
      setError('Please enter a message');
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);
    setLatency(null);

    const startTime = Date.now();

    try {
      const res = await fetch('/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer YOUR_API_KEY' // User would use their actual key
        },
        credentials: 'include',
        body: JSON.stringify({
          model: selectedModel,
          messages: [{ role: 'user', content: message }],
          max_tokens: maxTokens,
          temperature
        })
      });

      const endTime = Date.now();
      setLatency(endTime - startTime);

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.error || `HTTP ${res.status}`);
      }

      const data: ChatResponse = await res.json();
      setResponse(data);
    } catch (err) {
      console.error('[Playground] Request error:', err);
      setError(err instanceof Error ? err.message : 'Request failed');
    } finally {
      setLoading(false);
    }
  };

  const copyRequest = () => {
    const requestObj = {
      model: selectedModel,
      messages: [{ role: 'user', content: message }],
      max_tokens: maxTokens,
      temperature
    };
    navigator.clipboard.writeText(JSON.stringify(requestObj, null, 2));
    setCopiedRequest(true);
    setTimeout(() => setCopiedRequest(false), 2000);
  };

  const copyResponse = () => {
    if (response) {
      navigator.clipboard.writeText(JSON.stringify(response, null, 2));
      setCopiedResponse(true);
      setTimeout(() => setCopiedResponse(false), 2000);
    }
  };

  return (
    <div className="api-playground-container">
      {/* Header */}
      <div className="api-playground-header">
        <div>
          <h2>API Playground</h2>
          <p>Test the NexusAI Public API with real requests</p>
        </div>
      </div>

      {/* Configuration Panel */}
      <div className="playground-config">
        <div className="config-section">
          <label htmlFor="model-select">Model</label>
          <select
            id="model-select"
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
          >
            {models.map((model) => (
              <option key={model.id} value={model.id}>
                {model.name} ({model.id})
              </option>
            ))}
          </select>
        </div>

        <div className="config-section">
          <label htmlFor="max-tokens">Max Tokens</label>
          <input
            id="max-tokens"
            type="number"
            value={maxTokens}
            onChange={(e) => setMaxTokens(parseInt(e.target.value) || 128)}
            min={1}
            max={512}
          />
        </div>

        <div className="config-section">
          <label htmlFor="temperature">Temperature</label>
          <input
            id="temperature"
            type="number"
            value={temperature}
            onChange={(e) => setTemperature(parseFloat(e.target.value) || 0.7)}
            min={0}
            max={1}
            step={0.1}
          />
        </div>
      </div>

      {/* Message Input */}
      <div className="playground-input">
        <label htmlFor="message-input">Message</label>
        <textarea
          id="message-input"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Enter your message here..."
          rows={4}
        />
        <button
          className="send-btn"
          onClick={sendRequest}
          disabled={loading || !message.trim()}
        >
          {loading ? (
            <>
              <div className="spinner-small"></div>
              Sending...
            </>
          ) : (
            <>
              <Send size={16} />
              Send Request
            </>
          )}
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="playground-error">
          <AlertCircle size={16} />
          <span>{error}</span>
          <button onClick={() => setError(null)}>×</button>
        </div>
      )}

      {/* Response Display */}
      {response && (
        <div className="playground-response">
          <div className="response-header">
            <h3>Response</h3>
            <div className="response-actions">
              <button onClick={copyRequest} className="copy-btn" title="Copy request">
                {copiedRequest ? <CheckCircle size={14} /> : <Copy size={14} />}
                {copiedRequest ? 'Copied!' : 'Copy Request'}
              </button>
              <button onClick={copyResponse} className="copy-btn" title="Copy response">
                {copiedResponse ? <CheckCircle size={14} /> : <Copy size={14} />}
                {copiedResponse ? 'Copied!' : 'Copy Response'}
              </button>
            </div>
          </div>

          {/* Metadata */}
          <div className="response-metadata">
            <div className="metadata-item">
              <Cpu size={14} />
              <span>Model: {response.model}</span>
            </div>
            {latency && (
              <div className="metadata-item">
                <Clock size={14} />
                <span>Latency: {latency}ms</span>
              </div>
            )}
            <div className="metadata-item">
              <span>Finish: {response.choices[0].finish_reason}</span>
            </div>
          </div>

          {/* Generated Content */}
          <div className="response-content">
            <div className="message user">
              <span className="message-label">User:</span>
              <p>{message}</p>
            </div>
            <div className="message assistant">
              <span className="message-label">Assistant:</span>
              <p>{response.choices[0].message.content}</p>
            </div>
          </div>

          {/* Usage */}
          <div className="response-usage">
            <h4>Usage</h4>
            <div className="usage-details">
              <div className="usage-item">
                <span>Prompt Tokens:</span>
                <code>{response.usage.prompt_tokens}</code>
              </div>
              <div className="usage-item">
                <span>Completion Tokens:</span>
                <code>{response.usage.completion_tokens}</code>
              </div>
              <div className="usage-item">
                <span>Total Tokens:</span>
                <code>{response.usage.total_tokens}</code>
              </div>
            </div>
            <p className="usage-note">Character-based estimate</p>
          </div>

          {/* Request ID */}
          <div className="response-request-id">
            <Code size={14} />
            <span>Request ID: {response.id}</span>
          </div>
        </div>
      )}

      {/* Note */}
      <div className="playground-note">
        <AlertCircle size={16} />
        <p>
          <strong>Note:</strong> This playground uses your session authentication. For external API access, generate an API key from the API Keys section and use it with the Authorization header.
        </p>
      </div>
    </div>
  );
}
