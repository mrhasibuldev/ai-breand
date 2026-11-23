'use client';

/**
 * Model Playground Component
 *
 * Foundation for testing NexusAI models.
 * Uses existing chat endpoint for inference.
 *
 * NOTE: Model selection is not yet supported by backend.
 * This component tests with the default model routing.
 *
 * @component
 */

import { useState } from 'react';
import { Send, Zap, XCircle } from 'lucide-react';

export default function ModelPlayground() {
  const [prompt, setPrompt] = useState('');
  const [response, setResponse] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [modelUsed, setModelUsed] = useState<string>('');
  const [responseSource, setResponseSource] = useState<string>('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setLoading(true);
    setError('');
    setResponse('');
    setModelUsed('');
    setResponseSource('');

    try {
      const res = await fetch('http://localhost:4000/api/v1/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        credentials: 'include',
        body: JSON.stringify({
          message: prompt,
          conversationId: 'playground',
          context: [],
        }),
      });

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({ error: 'Unknown error' }));
        throw new Error(errorData.error || 'AI service error');
      }

      const data = await res.json();
      setResponse(data.response);
      setModelUsed(data.modelUsed || data.model_used || 'Unknown');
      setResponseSource(data.responseSource || data.response_source || 'Unknown');
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="model-playground-container">
      <h2>Model Playground</h2>
      <p className="playground-subtitle">
        Test NexusAI models with custom prompts.
      </p>

      <div className="playground-content">
        {/* Input Section */}
        <div className="playground-input-section">
          <form onSubmit={handleSubmit}>
            <div className="playground-input-wrapper">
              <div className="playground-input-icon">
                <Zap size={24} />
              </div>
              <textarea
                className="playground-input"
                placeholder="Enter a test prompt..."
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                rows={4}
                disabled={loading}
              />
            </div>
            <button
              type="submit"
              className="playground-submit-button"
              disabled={!prompt.trim() || loading}
            >
              {loading ? 'Processing...' : 'Test Prompt'}
              <Send size={18} />
            </button>
          </form>
        </div>

        {/* Response Section */}
        {response && (
          <div className="playground-response-section">
            <div className="playground-response-header">
              <h3>Response</h3>
              <div className="playground-response-meta">
                <span className="playground-meta-item">
                  Model: {modelUsed}
                </span>
                <span className="playground-meta-item">
                  Source: {responseSource}
                </span>
              </div>
            </div>
            <div className="playground-response-content">
              {response}
            </div>
          </div>
        )}

        {/* Error Section */}
        {error && (
          <div className="playground-error-section">
            <div className="playground-error-header">
              <XCircle size={20} />
              <h3>Error</h3>
            </div>
            <div className="playground-error-content">
              {error}
            </div>
          </div>
        )}

        {/* Note */}
        <div className="playground-note">
          <small>
            Note: Model selection is not yet supported. This uses the default model routing.
            Bengali and Banglish are supported to the extent the model permits.
          </small>
        </div>
      </div>
    </div>
  );
}
