'use client';

/**
 * Professional Loading Skeleton Component
 *
 * ChatGPT-inspired professional loading experience.
 * Shows skeleton content within the app shell instead of full-screen overlay.
 * No branding, no logos, clean and minimal.
 *
 * @component
 */

export default function RestorationLoadingScreen() {
  return (
    <div className="restoration-skeleton-container">
      {/* Sidebar Skeleton */}
      <div className="skeleton-sidebar">
        <div className="skeleton-sidebar-header">
          <div className="skeleton-logo" />
        </div>
        <div className="skeleton-nav-items">
          <div className="skeleton-nav-item" />
          <div className="skeleton-nav-item" />
          <div className="skeleton-nav-item" />
          <div className="skeleton-nav-item" />
        </div>
        <div className="skeleton-profile-card" />
      </div>

      {/* Main Content Skeleton */}
      <div className="skeleton-main">
        <div className="skeleton-content">
          <div className="skeleton-greeting">
            <div className="skeleton-greeting-title" />
            <div className="skeleton-greeting-subtitle" />
          </div>
          <div className="skeleton-input">
            <div className="skeleton-input-field" />
            <div className="skeleton-input-actions" />
          </div>
        </div>
      </div>
    </div>
  );
}
