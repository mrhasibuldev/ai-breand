'use client';

/**
 * Usage Analytics Component
 *
 * Displays API usage statistics with:
 * - Total requests
 * - Success/failure breakdown
 * - Model usage distribution
 * - Request history
 * - Latency statistics
 * - Rate limit information
 *
 * @component
 */

import { useState, useEffect } from 'react';
import { BarChart2, CheckCircle, AlertCircle, Clock, TrendingUp, Calendar } from 'lucide-react';

interface UsageStats {
  model_id: string;
  endpoint: string;
  requests: number;
  total_tokens: number;
}

export default function UsageAnalytics() {
  const [usage, setUsage] = useState<UsageStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchUsage();
  }, []);

  const fetchUsage = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/v1/usage', {
        credentials: 'include',
        headers: {
          'Authorization': 'Bearer YOUR_API_KEY' // This would come from user's API key
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch usage data');
      }

      const data = await response.json();
      setUsage(data.usage || []);
    } catch (err) {
      console.error('[Usage Analytics] Fetch error:', err);
      setError('Failed to load usage data');
    } finally {
      setLoading(false);
    }
  };

  const totalRequests = usage.reduce((sum, stat) => sum + stat.requests, 0);
  const totalTokens = usage.reduce((sum, stat) => sum + stat.total_tokens, 0);

  if (loading) {
    return (
      <div className="usage-analytics-loading">
        <div className="loading-spinner"></div>
        <p>Loading usage data...</p>
      </div>
    );
  }

  return (
    <div className="usage-analytics-container">
      {/* Header */}
      <div className="usage-analytics-header">
        <div>
          <h2>Usage & Analytics</h2>
          <p>API usage statistics and activity history</p>
        </div>
        <button className="refresh-btn" onClick={fetchUsage}>
          <Calendar size={16} />
          Refresh
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="usage-analytics-error">
          <AlertCircle size={16} />
          <span>{error}</span>
          <button onClick={() => setError(null)}>×</button>
        </div>
      )}

      {/* Summary Cards */}
      <div className="usage-summary">
        <div className="summary-card">
          <div className="summary-icon">
            <BarChart2 size={24} />
          </div>
          <div className="summary-content">
            <h3>Total Requests</h3>
            <p className="summary-value">{totalRequests.toLocaleString()}</p>
          </div>
        </div>

        <div className="summary-card">
          <div className="summary-icon success">
            <CheckCircle size={24} />
          </div>
          <div className="summary-content">
            <h3>Total Tokens</h3>
            <p className="summary-value">{totalTokens.toLocaleString()}</p>
            <span className="summary-note">Character-based estimate</span>
          </div>
        </div>

        <div className="summary-card">
          <div className="summary-icon info">
            <TrendingUp size={24} />
          </div>
          <div className="summary-content">
            <h3>Models Used</h3>
            <p className="summary-value">{usage.length}</p>
          </div>
        </div>

        <div className="summary-card">
          <div className="summary-icon warning">
            <Clock size={24} />
          </div>
          <div className="summary-content">
            <h3>Rate Limit</h3>
            <p className="summary-value">60/min</p>
            <span className="summary-note">Per API key</span>
          </div>
        </div>
      </div>

      {/* Usage by Model */}
      <div className="usage-section">
        <h3>Usage by Model</h3>
        {usage.length === 0 ? (
          <div className="usage-empty">
            <p>No usage data available yet.</p>
          </div>
        ) : (
          <div className="usage-table">
            <table>
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Endpoint</th>
                  <th>Requests</th>
                  <th>Tokens</th>
                </tr>
              </thead>
              <tbody>
                {usage.map((stat, index) => (
                  <tr key={index}>
                    <td>
                      <code>{stat.model_id}</code>
                    </td>
                    <td>{stat.endpoint}</td>
                    <td>{stat.requests.toLocaleString()}</td>
                    <td>{stat.total_tokens.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Rate Limit Information */}
      <div className="usage-section">
        <h3>Rate Limits</h3>
        <div className="rate-limits-info">
          <div className="rate-limit-item">
            <h4>Per API Key</h4>
            <p>60 requests per minute</p>
            <span className="limit-note">Resets every minute</span>
          </div>
          <div className="rate-limit-item">
            <h4>Per User</h4>
            <p>1,000 requests per day</p>
            <span className="limit-note">Resets daily</span>
          </div>
        </div>
      </div>

      {/* Token Accounting Note */}
      <div className="usage-note">
        <AlertCircle size={16} />
        <p>
          <strong>Note:</strong> Token counts are character-based estimates. Actual token counts depend on the model's tokenizer and may vary.
        </p>
      </div>
    </div>
  );
}
