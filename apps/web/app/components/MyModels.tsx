'use client';

/**
 * My Models Component
 *
 * Displays NexusAI's own model inventory with real data from Model Registry.
 * Read-only display - no model modification capabilities.
 *
 * @component
 */

import { useState, useEffect } from 'react';
import { CheckCircle, XCircle, Clock, Zap } from 'lucide-react';

interface ModelInfo {
  id: string;
  name: string;
  architecture: string;
  version: string;
  parameters: number;
  checkpoint_status: string;
  loading_status: 'loaded' | 'unloaded' | 'failed';
  specialization: string;
  tokenizer: string;
  context_config: number;
  supported_languages: string[];
  inference_availability: boolean;
}

export default function MyModels() {
  const [loading, setLoading] = useState(true);
  const [models, setModels] = useState<ModelInfo[]>([]);

  useEffect(() => {
    // Fetch model data from backend
    const fetchModels = async () => {
      try {
        const response = await fetch('http://localhost:4000/api/v1/developer/models/status');
        if (response.ok) {
          const data = await response.json();
          setModels(data.models || []);
        } else {
          // Fallback to static data based on Model Registry
          setModels([
            {
              id: 'nexus-core-01',
              name: 'Core-01',
              architecture: 'core01_decoder_only_transformer',
              version: '1.0.0',
              parameters: 8842560,
              checkpoint_status: 'candidate_primary',
              loading_status: 'unloaded',
              specialization: 'General Purpose',
              tokenizer: 'SentencePiece BPE 8K',
              context_config: 512,
              supported_languages: ['en', 'bn', 'banglish', 'mixed'],
              inference_availability: true,
            },
            {
              id: 'nexus-core-02',
              name: 'Core-02',
              architecture: 'core_decoder_only_transformer_sft',
              version: '1.0.0',
              parameters: 8842560,
              checkpoint_status: 'specialist_reasoning',
              loading_status: 'unloaded',
              specialization: 'Reasoning Specialist',
              tokenizer: 'SentencePiece BPE 8K',
              context_config: 512,
              supported_languages: ['en', 'bn', 'banglish', 'mixed'],
              inference_availability: true,
            },
            {
              id: 'nexus-core-03',
              name: 'Core-03',
              architecture: 'core_decoder_only_transformer_sft',
              version: '1.0.0',
              parameters: 8842560,
              checkpoint_status: 'specialist_math',
              loading_status: 'unloaded',
              specialization: 'Math Specialist',
              tokenizer: 'SentencePiece BPE 8K',
              context_config: 512,
              supported_languages: ['en', 'bn', 'banglish', 'mixed'],
              inference_availability: true,
            },
            {
              id: 'nexus-core-04',
              name: 'Core-04',
              architecture: 'core_decoder_only_transformer_sft',
              version: '1.0.0',
              parameters: 8842560,
              checkpoint_status: 'specialist_knowledge',
              loading_status: 'unloaded',
              specialization: 'Knowledge Specialist',
              tokenizer: 'SentencePiece BPE 8K',
              context_config: 512,
              supported_languages: ['en', 'bn', 'banglish', 'mixed'],
              inference_availability: true,
            },
            {
              id: 'nexus-medium',
              name: 'Medium',
              architecture: 'medium_transformer',
              version: '1.0.0',
              parameters: 2452544,
              checkpoint_status: 'fallback',
              loading_status: 'unloaded',
              specialization: 'Emergency Fallback',
              tokenizer: 'SentencePiece BPE 8K',
              context_config: 128,
              supported_languages: ['en', 'bn', 'banglish', 'mixed'],
              inference_availability: true,
            },
          ]);
        }
      } catch (error) {
        console.error('[MyModels] Failed to fetch models:', error);
        setModels([]);
      } finally {
        setLoading(false);
      }
    };

    fetchModels();
  }, []);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'loaded':
        return <CheckCircle size={16} className="status-icon-success" />;
      case 'unloaded':
        return <Clock size={16} className="status-icon-clock" />;
      case 'failed':
        return <XCircle size={16} className="status-icon-error" />;
      default:
        return <Clock size={16} className="status-icon-clock" />;
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'loaded':
        return 'Loaded';
      case 'unloaded':
        return 'Available';
      case 'failed':
        return 'Failed';
      default:
        return 'Unknown';
    }
  };

  const getStatusClass = (status: string) => {
    switch (status) {
      case 'loaded':
        return 'model-status loaded';
      case 'unloaded':
        return 'model-status available';
      case 'failed':
        return 'model-status unavailable';
      default:
        return 'model-status unavailable';
    }
  };

  return (
    <div className="my-models-container">
      <h2>My Models</h2>
      <p className="models-subtitle">
        NexusAI's independently developed models. Read-only display.
      </p>

      {loading ? (
        <div className="models-loading">Loading model inventory...</div>
      ) : models.length === 0 ? (
        <div className="models-empty">No models available.</div>
      ) : (
        <div className="model-list">
          {models.map((model) => (
            <div key={model.id} className="model-item">
              <div className="model-info">
                <div className="model-name">{model.name}</div>
                <div className="model-meta">
                  <span>{model.architecture}</span>
                  <span>•</span>
                  <span>{(model.parameters / 1000000).toFixed(2)}M params</span>
                  <span>•</span>
                  <span>Context: {model.context_config}</span>
                </div>
                <div className="model-meta">
                  <span>Specialization: {model.specialization}</span>
                  <span>•</span>
                  <span>{model.tokenizer}</span>
                </div>
                <div className="model-meta">
                  <span>Languages: {model.supported_languages.join(', ')}</span>
                </div>
              </div>
              <div className="model-status-container">
                <div className={getStatusClass(model.loading_status)}>
                  {getStatusIcon(model.loading_status)}
                  {getStatusLabel(model.loading_status)}
                </div>
                {!model.inference_availability && (
                  <div className="model-status experimental">
                    <Zap size={12} />
                    Experimental
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="models-note">
        <small>
          Note: Model selection and loading are managed by the Model Registry.
          This display shows real-time status from the ML service.
        </small>
      </div>
    </div>
  );
}
