'use client';

/**
 * API Keys Management Component
 *
 * Allows developers to:
 * - Generate new API keys
 * - List existing API keys
 * - Revoke API keys
 * - View key metadata
 *
 * @component
 */

import { useState, useEffect } from 'react';
import { Plus, Trash2, Copy, Eye, EyeOff, Clock, CheckCircle, AlertCircle, Key } from 'lucide-react';

interface APIKey {
  key_id: string;
  key_prefix: string;
  name: string;
  scope: string[];
  status: string;
  created_at: string;
  expires_at: string | null;
  last_used_at: string | null;
}

interface NewKeyResponse {
  key_id: string;
  key: string;
  key_prefix: string;
  name: string;
  scope: string[];
  created_at: string;
}

export default function APIKeys() {
  const [keys, setKeys] = useState<APIKey[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newKeyName, setNewKeyName] = useState('');
  const [creating, setCreating] = useState(false);
  const [newKeySecret, setNewKeySecret] = useState<string | null>(null);
  const [showSecret, setShowSecret] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Fetch API keys on mount
  useEffect(() => {
    fetchKeys();
  }, []);

  const fetchKeys = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/v1/keys', {
        credentials: 'include'
      });

      if (!response.ok) {
        throw new Error('Failed to fetch API keys');
      }

      const data = await response.json();
      setKeys(data.keys || []);
    } catch (err) {
      console.error('[API Keys] Fetch error:', err);
      setError('Failed to load API keys');
    } finally {
      setLoading(false);
    }
  };

  const createKey = async () => {
    if (!newKeyName.trim()) {
      setError('Please enter a name for the API key');
      return;
    }

    try {
      setCreating(true);
      setError(null);

      const response = await fetch('/api/v1/keys', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify({
          name: newKeyName.trim(),
          scope: ['read', 'write']
        })
      });

      if (!response.ok) {
        throw new Error('Failed to create API key');
      }

      const data: NewKeyResponse = await response.json();
      setNewKeySecret(data.key);
      setShowCreateModal(false);
      setNewKeyName('');
      await fetchKeys();
    } catch (err) {
      console.error('[API Keys] Create error:', err);
      setError('Failed to create API key');
    } finally {
      setCreating(false);
    }
  };

  const revokeKey = async (keyId: string) => {
    if (!confirm('Are you sure you want to revoke this API key? This action cannot be undone.')) {
      return;
    }

    try {
      const response = await fetch(`/api/v1/keys/${keyId}`, {
        method: 'DELETE',
        credentials: 'include'
      });

      if (!response.ok) {
        throw new Error('Failed to revoke API key');
      }

      await fetchKeys();
    } catch (err) {
      console.error('[API Keys] Revoke error:', err);
      setError('Failed to revoke API key');
    }
  };

  const copyToClipboard = () => {
    if (newKeySecret) {
      navigator.clipboard.writeText(newKeySecret);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const dismissSecret = () => {
    setNewKeySecret(null);
    setShowSecret(false);
  };

  if (loading) {
    return (
      <div className="api-keys-loading">
        <div className="loading-spinner"></div>
        <p>Loading API keys...</p>
      </div>
    );
  }

  return (
    <div className="api-keys-container">
      {/* New Key Secret Display */}
      {newKeySecret && (
        <div className="api-key-secret-modal">
          <div className="secret-modal-content">
            <div className="secret-modal-header">
              <CheckCircle className="success-icon" size={24} />
              <h3>API Key Created Successfully</h3>
            </div>
            <div className="secret-modal-body">
              <p className="secret-warning">
                <AlertCircle size={16} />
                Copy this key now. You won't be able to see it again.
              </p>
              <div className="secret-display">
                <code className={showSecret ? 'revealed' : 'hidden'}>
                  {showSecret ? newKeySecret : '•'.repeat(40)}
                </code>
                <button
                  className="toggle-secret-btn"
                  onClick={() => setShowSecret(!showSecret)}
                  aria-label={showSecret ? 'Hide secret' : 'Show secret'}
                >
                  {showSecret ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              <button
                className="copy-secret-btn"
                onClick={copyToClipboard}
                disabled={copied}
              >
                {copied ? <CheckCircle size={16} /> : <Copy size={16} />}
                {copied ? 'Copied!' : 'Copy Key'}
              </button>
            </div>
            <button className="dismiss-secret-btn" onClick={dismissSecret}>
              I've saved the key
            </button>
          </div>
        </div>
      )}

      {/* Header */}
      <div className="api-keys-header">
        <div>
          <h2>API Keys</h2>
          <p>Manage your API keys for accessing NexusAI models</p>
        </div>
        <button
          className="create-key-btn"
          onClick={() => setShowCreateModal(true)}
        >
          <Plus size={18} />
          Create API Key
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="api-keys-error">
          <AlertCircle size={16} />
          <span>{error}</span>
          <button onClick={() => setError(null)}>×</button>
        </div>
      )}

      {/* Create Key Modal */}
      {showCreateModal && (
        <div className="create-key-modal">
          <div className="create-key-modal-content">
            <h3>Create New API Key</h3>
            <div className="create-key-form">
              <label htmlFor="key-name">Key Name</label>
              <input
                id="key-name"
                type="text"
                value={newKeyName}
                onChange={(e) => setNewKeyName(e.target.value)}
                placeholder="e.g., Production App, Development"
                maxLength={100}
              />
              <p className="form-hint">
                Choose a descriptive name to help you identify this key.
              </p>
            </div>
            <div className="create-key-actions">
              <button
                className="cancel-btn"
                onClick={() => {
                  setShowCreateModal(false);
                  setNewKeyName('');
                  setError(null);
                }}
              >
                Cancel
              </button>
              <button
                className="create-btn"
                onClick={createKey}
                disabled={creating || !newKeyName.trim()}
              >
                {creating ? 'Creating...' : 'Create Key'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* API Keys List */}
      {keys.length === 0 ? (
        <div className="api-keys-empty">
          <div className="empty-icon">
            <Key size={48} />
          </div>
          <h3>No API Keys Yet</h3>
          <p>Create your first API key to start using NexusAI models in your applications.</p>
          <button
            className="create-first-key-btn"
            onClick={() => setShowCreateModal(true)}
          >
            <Plus size={18} />
            Create Your First API Key
          </button>
        </div>
      ) : (
        <div className="api-keys-list">
          {keys.map((key) => (
            <div key={key.key_id} className="api-key-card">
              <div className="api-key-card-header">
                <div className="key-name-group">
                  <h3>{key.name}</h3>
                  <span className={`key-status ${key.status}`}>
                    {key.status === 'active' ? <CheckCircle size={12} /> : <AlertCircle size={12} />}
                    {key.status}
                  </span>
                </div>
                {key.status === 'active' && (
                  <button
                    className="revoke-btn"
                    onClick={() => revokeKey(key.key_id)}
                    title="Revoke API key"
                  >
                    <Trash2 size={16} />
                    Revoke
                  </button>
                )}
              </div>
              <div className="api-key-card-body">
                <div className="key-metadata">
                  <div className="metadata-item">
                    <Clock size={14} />
                    <span>Created: {new Date(key.created_at).toLocaleDateString()}</span>
                  </div>
                  {key.last_used_at && (
                    <div className="metadata-item">
                      <Clock size={14} />
                      <span>Last used: {new Date(key.last_used_at).toLocaleString()}</span>
                    </div>
                  )}
                  {key.expires_at && (
                    <div className="metadata-item">
                      <Clock size={14} />
                      <span>Expires: {new Date(key.expires_at).toLocaleDateString()}</span>
                    </div>
                  )}
                </div>
                <div className="key-details">
                  <div className="detail-item">
                    <span className="detail-label">Key Prefix:</span>
                    <code>{key.key_prefix}...</code>
                  </div>
                  <div className="detail-item">
                    <span className="detail-label">Scope:</span>
                    <span>{key.scope.join(', ')}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
