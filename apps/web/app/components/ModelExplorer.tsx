'use client';

/**
 * Model Explorer Component
 *
 * Displays available NexusAI models with:
 * - Model identifier and description
 * - Availability status
 * - Verified capabilities
 * - Supported languages
 * - Context limits
 * - Inference status
 *
 * @component
 */

import { useState, useEffect } from 'react';
import { Layers, CheckCircle, AlertCircle, Clock, Cpu, Globe, Zap } from 'lucide-react';

interface Model {
  id: string;
  name: string;
  description: string;
  capabilities: string[];
  status: string;
  context_limit?: number;
  languages?: string[];
  params?: string;
}

export default function ModelExplorer() {
  const [models, setModels] = useState<Model[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchModels();
  }, []);

  const fetchModels = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/v1/models', {
        credentials: 'include'
      });

      if (!response.ok) {
        throw new Error('Failed to fetch models');
      }

      const data = await response.json();
      setModels(data.data || []);
    } catch (err) {
      console.error('[Model Explorer] Fetch error:', err);
      setError('Failed to load models');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="model-explorer-loading">
        <div className="loading-spinner"></div>
        <p>Loading available models...</p>
      </div>
    );
  }

  return (
    <div className="model-explorer-container">
      {/* Header */}
      <div className="model-explorer-header">
        <div>
          <h2>Model Explorer</h2>
          <p>Available NexusAI models for public API access</p>
        </div>
        <button className="refresh-btn" onClick={fetchModels}>
          <Zap size={16} />
          Refresh
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="model-explorer-error">
          <AlertCircle size={16} />
          <span>{error}</span>
          <button onClick={() => setError(null)}>×</button>
        </div>
      )}

      {/* Models Grid */}
      {models.length === 0 ? (
        <div className="model-explorer-empty">
          <div className="empty-icon">
            <Layers size={48} />
          </div>
          <h3>No Models Available</h3>
          <p>Check back later for available models.</p>
        </div>
      ) : (
        <div className="models-grid">
          {models.map((model) => (
            <div key={model.id} className="model-card">
              <div className="model-card-header">
                <div className="model-title-group">
                  <h3>{model.name}</h3>
                  <code className="model-id">{model.id}</code>
                </div>
                <span className={`model-status ${model.status === 'available' ? 'available' : 'unavailable'}`}>
                  {model.status === 'available' ? <CheckCircle size={14} /> : <AlertCircle size={14} />}
                  {model.status}
                </span>
              </div>

              <div className="model-card-body">
                <p className="model-description">{model.description}</p>

                {/* Capabilities */}
                {model.capabilities && model.capabilities.length > 0 && (
                  <div className="model-section">
                    <h4>Capabilities</h4>
                    <div className="capabilities-list">
                      {model.capabilities.map((cap) => (
                        <span key={cap} className="capability-tag">
                          <CheckCircle size={12} />
                          {cap}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Languages */}
                {model.languages && model.languages.length > 0 && (
                  <div className="model-section">
                    <h4>Languages</h4>
                    <div className="languages-list">
                      {model.languages.map((lang) => (
                        <span key={lang} className="language-tag">
                          <Globe size={12} />
                          {lang}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Metadata */}
                <div className="model-metadata">
                  {model.params && (
                    <div className="metadata-item">
                      <Cpu size={14} />
                      <span>{model.params}</span>
                    </div>
                  )}
                  {model.context_limit && (
                    <div className="metadata-item">
                      <Clock size={14} />
                      <span>Context: {model.context_limit} tokens</span>
                    </div>
                  )}
                </div>
              </div>

              {/* Action Button */}
              <div className="model-card-footer">
                <button
                  className="use-model-btn"
                  disabled={model.status !== 'available'}
                  onClick={() => {
                    // Navigate to playground with this model selected
                    // This will be implemented when playground is ready
                    console.log('Select model:', model.id);
                  }}
                >
                  {model.status === 'available' ? 'Use in Playground' : 'Unavailable'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
