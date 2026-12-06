'use client';

/**
 * Developer Workspace Component
 *
 * Main developer platform interface with:
 * - Overview dashboard
 * - My Models inventory
 * - Model Playground
 * - API Platform (Coming Soon)
 *
 * @component
 */

import { useState } from 'react';
import { Code, LayoutDashboard, Layers, Settings, Book, Terminal, BarChart2, X } from 'lucide-react';
import DeveloperOverview from './DeveloperOverview';
import MyModels from './MyModels';
import ModelPlayground from './ModelPlayground';
import APIKeys from './APIKeys';
import ModelExplorer from './ModelExplorer';
import UsageAnalytics from './UsageAnalytics';
import APIPlayground from './APIPlayground';

type DeveloperSection = 'overview' | 'models' | 'playground' | 'api' | 'keys' | 'docs' | 'usage' | 'settings';

interface DeveloperWorkspaceProps {
  onClose?: () => void;
  isModal?: boolean; // Indicates if this is a modal overlay (vs navigation page)
}

export default function DeveloperWorkspace({ onClose, isModal = false }: DeveloperWorkspaceProps) {
  const [activeSection, setActiveSection] = useState<DeveloperSection>('overview');

  const sections = [
    { id: 'overview' as DeveloperSection, label: 'Overview', icon: LayoutDashboard },
    { id: 'models' as DeveloperSection, label: 'My Models', icon: Layers },
    { id: 'playground' as DeveloperSection, label: 'Model Playground', icon: Terminal },
    { id: 'api' as DeveloperSection, label: 'API Platform', icon: Code },
    { id: 'keys' as DeveloperSection, label: 'API Keys', icon: Settings },
    { id: 'docs' as DeveloperSection, label: 'Documentation', icon: Book },
    { id: 'usage' as DeveloperSection, label: 'Usage & Analytics', icon: BarChart2 },
    { id: 'settings' as DeveloperSection, label: 'Developer Settings', icon: Settings },
  ];

  const renderSection = () => {
    switch (activeSection) {
      case 'overview':
        return <DeveloperOverview />;
      case 'models':
        return <ModelExplorer />;
      case 'playground':
        return <APIPlayground />;
      case 'keys':
        return <APIKeys />;
      case 'usage':
        return <UsageAnalytics />;
      case 'api':
      case 'docs':
      case 'settings':
        return (
          <div className="developer-coming-soon">
            <div className="coming-soon-icon">
              <Code size={48} />
            </div>
            <h2>Coming Soon</h2>
            <p>This feature is under development.</p>
          </div>
        );
      default:
        return <DeveloperOverview />;
    }
  };

  return (
    <div className={`developer-workspace ${isModal ? 'modal-overlay' : ''}`}>
      <div className="developer-header">
        <div className="developer-header-content">
          <div className="developer-title-group">
            <h1>Developer Console</h1>
            <p className="developer-subtitle">
              Manage NexusAI models, test inference, and access developer tools.
            </p>
          </div>
          {onClose && (
            <button className="developer-close-button" onClick={onClose} aria-label="Close">
              <X size={20} />
            </button>
          )}
        </div>
      </div>

      <div className="developer-content">
        {/* Navigation Sidebar */}
        <div className="developer-nav">
          <div className="developer-nav-section">
            <h3 className="developer-nav-section-title">Platform</h3>
            {sections.slice(0, 3).map((section) => {
              const Icon = section.icon;
              return (
                <button
                  key={section.id}
                  className={`developer-nav-item ${activeSection === section.id ? 'active' : ''}`}
                  onClick={() => setActiveSection(section.id)}
                >
                  <Icon size={18} />
                  <span>{section.label}</span>
                </button>
              );
            })}
          </div>

          <div className="developer-nav-section">
            <h3 className="developer-nav-section-title">API</h3>
            {sections.slice(3, 6).map((section) => {
              const Icon = section.icon;
              const isImplemented = section.id === 'keys' || section.id === 'usage';
              return (
                <button
                  key={section.id}
                  className={`developer-nav-item ${activeSection === section.id ? 'active' : ''}`}
                  onClick={() => setActiveSection(section.id)}
                >
                  <Icon size={18} />
                  <span>{section.label}</span>
                  {!isImplemented && <span className="developer-nav-badge">Planned</span>}
                </button>
              );
            })}
          </div>

          <div className="developer-nav-section">
            <h3 className="developer-nav-section-title">Resources</h3>
            {sections.slice(6).map((section) => {
              const Icon = section.icon;
              return (
                <button
                  key={section.id}
                  className={`developer-nav-item ${activeSection === section.id ? 'active' : ''}`}
                  onClick={() => setActiveSection(section.id)}
                >
                  <Icon size={18} />
                  <span>{section.label}</span>
                  <span className="developer-nav-badge">Planned</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Content Area */}
        <div className="developer-main">
          {renderSection()}
        </div>
      </div>
    </div>
  );
}
