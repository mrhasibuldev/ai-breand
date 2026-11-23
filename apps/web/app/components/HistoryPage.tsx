'use client';

/**
 * History Page Component
 *
 * Displays user's conversation history from Supabase
 * Allows selecting and opening old conversations
 */

import { useState, useEffect } from 'react';
import {
  Clock,
  MessageSquare,
  Plus,
  MoreVertical,
  Share2,
  Pin,
  PinOff,
  Edit2,
  Trash2,
} from 'lucide-react';
import { useAuth } from './AuthContext';
import { useConversationContext } from './ConversationContext';
import Skeleton from './Skeleton';

export interface Conversation {
  id: string;
  title: string;
  messages: ConversationMessage[];
  createdAt: Date;
  updatedAt: Date;
  isPinned?: boolean;
  messageCount?: number;
  lastMessagePreview?: string | undefined;
}

export interface ConversationMessage {
  id: string;
  role: string;
  content: string;
  timestamp: Date;
}

export default function HistoryPage({ onNavChange }: { onNavChange: (nav: string) => void }) {
  const { isAuthenticated } = useAuth();
  const conversationManager = useConversationContext();
  const {
    conversations,
    activeConversationId,
    selectConversation,
    startNewChat,
    loading,
    loadError,
    loadConversationsFromBackend,
    setPinStatus,
    deleteConversation,
    updateConversationTitle,
    createShareToken,
  } = conversationManager;
  const [conversationsArray, setConversationsArray] = useState<Conversation[]>([]);
  const [displayCount, setDisplayCount] = useState(10); // Pagination: show 10 at a time
  const [openMenuId, setOpenMenuId] = useState<string | null>(null);
  const [renameDialogId, setRenameDialogId] = useState<string | null>(null);
  const [renameTitle, setRenameTitle] = useState('');
  const [deleteDialogId, setDeleteDialogId] = useState<string | null>(null);
  const [shareDialogId, setShareDialogId] = useState<string | null>(null);
  const [shareUrl, setShareUrl] = useState('');
  const [shareLoading, setShareLoading] = useState(false);
  const [pinLoadingId, setPinLoadingId] = useState<string | null>(null);

  // Convert Map to array and sort by recent activity
  useEffect(() => {
    const array = Array.from(conversations.values()).sort(
      (a, b) => b.updatedAt.getTime() - a.updatedAt.getTime(),
    );
    setConversationsArray(array);
  }, [conversations]);

  // Close menu when clicking outside the menu or its toggle button
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as HTMLElement | null;
      if (
        target &&
        !target.closest('.history-context-menu') &&
        !target.closest('.history-menu-button')
      ) {
        setOpenMenuId(null);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Get conversations to display (pagination)
  const displayedConversations = conversationsArray.slice(0, displayCount);
  const hasMore = conversationsArray.length > displayCount;

  // Loading skeleton for conversation list
  const renderSkeleton = () => (
    <div className="history-list">
      {[...Array(5)].map((_, i) => (
        <div key={i} className="history-item-skeleton">
          <div className="history-item-icon-skeleton" />
          <div className="history-item-content-skeleton">
            <div className="history-item-title-skeleton" />
            <div className="history-item-preview-skeleton" />
            <div className="history-item-meta-skeleton" />
          </div>
        </div>
      ))}
    </div>
  );

  // Retry loading conversations
  const handleRetry = async () => {
    try {
      await loadConversationsFromBackend();
    } catch {
      // loadError state is set by the manager
    }
  };

  // Show skeleton while loading (using the centralized renderSkeleton function)
  if (loading) {
    return (
      <div className="content-area history-mode">
        <div className="history-page">
          <div className="history-header">
            <div className="history-heading">
              <Skeleton className="h-8 w-48 mb-2" />
              <Skeleton className="h-4 w-32" />
            </div>
          </div>
          {renderSkeleton()}
        </div>
      </div>
    );
  }

  const handleSelectConversation = async (id: string) => {
    await selectConversation(id);
    onNavChange('chat');
  };

  const handleNewChat = () => {
    // Deferred creation: no backend conversation until the first message is sent
    startNewChat();
    onNavChange('chat');
  };

  const handleLoadMore = () => {
    setDisplayCount((prev) => prev + 10);
  };

  const handleMenuToggle = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setOpenMenuId(openMenuId === id ? null : id);
  };

  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const handleResume = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setOpenMenuId(null);
    handleSelectConversation(id);
  };

  const handlePin = async (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setOpenMenuId(null);
    const conv = conversations.get(id);
    const newPinStatus = !(conv?.isPinned ?? false);
    try {
      setPinLoadingId(id);
      await setPinStatus(id, newPinStatus);
    } catch (error) {
      console.error('[HistoryPage] Failed to toggle pin status:', error);
    } finally {
      setPinLoadingId(null);
    }
  };

  const handleRenameSave = async () => {
    if (!renameDialogId || !renameTitle.trim()) {
      setRenameDialogId(null);
      return;
    }
    try {
      await updateConversationTitle(renameDialogId, renameTitle.trim());
      setRenameDialogId(null);
    } catch (error) {
      console.error('[HistoryPage] Failed to rename conversation:', error);
    }
  };

  const handleShare = async (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setOpenMenuId(null);
    setShareDialogId(id);
    setShareUrl('');
  };

  const handleCreateShare = async () => {
    if (!shareDialogId) return;
    try {
      setShareLoading(true);
      const result = await createShareToken(shareDialogId, 24 * 7, 100); // 7 days, 100 max access
      setShareUrl(result.share_url);
    } catch (error) {
      console.error('[HistoryPage] Failed to create share link:', error);
    } finally {
      setShareLoading(false);
    }
  };

  const handleCopyShare = async () => {
    try {
      await navigator.clipboard.writeText(shareUrl);
    } catch (error) {
      console.error('[HistoryPage] Failed to copy to clipboard:', error);
    }
  };

  const handleRenameClick = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    const conv = conversations.get(id);
    if (conv) {
      setRenameTitle(conv.title || '');
      setRenameDialogId(id);
    }
    setOpenMenuId(null);
  };

  const handleDeleteClick = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setDeleteDialogId(id);
    setOpenMenuId(null);
  };

  const handleDeleteConfirm = async () => {
    if (!deleteDialogId) return;
    try {
      await deleteConversation(deleteDialogId);
      setDeleteDialogId(null);
    } catch (error) {
      console.error('[HistoryPage] Failed to delete conversation:', error);
    }
  };

  const formatDate = (date: Date) => {
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  if (!isAuthenticated) {
    return (
      <div className="content-area history-mode">
        <div className="empty-state">
          <Clock size={48} className="empty-icon" />
          <h2>Sign in to view history</h2>
          <p>Your conversation history will appear here after you sign in.</p>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="content-area history-mode">
        <div className="history-page">
          <div className="history-header">
            <div className="history-heading">
              <Skeleton className="h-8 w-48 mb-2" />
              <Skeleton className="h-4 w-32" />
            </div>
          </div>
          <div className="history-list">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="history-item skeleton-row">
                <Skeleton className="h-12 w-12 rounded-full" />
                <div className="history-item-content">
                  <Skeleton className="h-5 w-64 mb-2" />
                  <Skeleton className="h-4 w-48" />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="content-area history-mode">
        <div className="empty-state">
          <MessageSquare size={48} className="empty-icon" />
          <h2>Error loading conversations</h2>
          <p>{loadError}</p>
          <button onClick={handleRetry} className="primary-button">
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (conversationsArray.length === 0) {
    return (
      <div className="content-area history-mode">
        <div className="empty-state">
          <MessageSquare size={48} className="empty-icon" />
          <h2>No conversations yet</h2>
          <p>Start a new conversation to see it here.</p>
          <button onClick={handleNewChat} className="primary-button">
            <Plus size={20} />
            New Chat
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="content-area history-mode">
      <div className="history-page">
        <div className="history-header">
          <div className="history-heading">
            <h1>Conversation History</h1>
            <p className="history-subtitle">Pick up where you left off</p>
          </div>
          <button onClick={handleNewChat} className="primary-button">
            <Plus size={18} />
            New Chat
          </button>
        </div>

        <div className="history-list">
          {displayedConversations.map((conv) => {
            const messageCount = conv.messageCount ?? conv.messages.length;
            const isMenuOpen = openMenuId === conv.id;
            return (
              <div
                key={conv.id}
                className={`history-item ${conv.id === activeConversationId ? 'active' : ''}`}
                role="button"
                tabIndex={0}
                aria-label={`Open conversation: ${conv.title}`}
                onClick={() => handleSelectConversation(conv.id)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    handleSelectConversation(conv.id);
                  }
                }}
              >
                <div className="history-item-icon">
                  <MessageSquare size={20} />
                </div>
                <div className="history-item-content">
                  <div className="history-item-title">{conv.title || 'Untitled conversation'}</div>
                  {conv.lastMessagePreview && (
                    <div className="history-item-preview">{conv.lastMessagePreview}</div>
                  )}
                  <div className="history-item-meta">
                    <span className="history-item-date">{formatDate(conv.updatedAt)}</span>
                    <span className="history-item-meta-sep" aria-hidden="true">
                      ·
                    </span>
                    <span className="history-item-messages">
                      {messageCount} {messageCount === 1 ? 'message' : 'messages'}
                    </span>
                  </div>
                </div>
                <div className="history-item-actions">
                  <button
                    className="history-menu-button"
                    onClick={(e) => handleMenuToggle(e, conv.id)}
                    aria-label="Conversation options"
                    aria-expanded={isMenuOpen}
                    aria-haspopup="true"
                  >
                    <MoreVertical size={18} />
                  </button>
                  {isMenuOpen && (
                    <div className="history-context-menu">
                      <button
                        className="history-context-menu-item"
                        onClick={(e) => handleRenameClick(e, conv.id)}
                        aria-label="Rename conversation"
                      >
                        <Edit2 size={16} />
                        <span>Rename</span>
                      </button>
                      <button
                        className="history-context-menu-item"
                        onClick={(e) => handlePin(e, conv.id)}
                        aria-label={conv.isPinned ? 'Unpin conversation' : 'Pin conversation'}
                        disabled={pinLoadingId === conv.id}
                      >
                        {pinLoadingId === conv.id ? (
                          <span>Loading...</span>
                        ) : conv.isPinned ? (
                          <>
                            <PinOff size={16} />
                            <span>Unpin</span>
                          </>
                        ) : (
                          <>
                            <Pin size={16} />
                            <span>Pin</span>
                          </>
                        )}
                      </button>
                      <button
                        className="history-context-menu-item"
                        onClick={(e) => handleShare(e, conv.id)}
                        aria-label="Share conversation"
                      >
                        <Share2 size={16} />
                        <span>Share</span>
                      </button>
                      <button
                        className="history-context-menu-item danger"
                        onClick={(e) => handleDeleteClick(e, conv.id)}
                        aria-label="Delete conversation"
                      >
                        <Trash2 size={16} />
                        <span>Delete</span>
                      </button>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
          {hasMore && (
            <button onClick={handleLoadMore} className="load-more-button">
              Load More ({conversationsArray.length - displayCount} remaining)
            </button>
          )}
        </div>
      </div>

      {/* Rename Dialog */}
      {renameDialogId && (
        <div className="dialog-overlay" onClick={() => setRenameDialogId(null)}>
          <div className="dialog" onClick={(e) => e.stopPropagation()}>
            <h2>Rename Conversation</h2>
            <input
              type="text"
              value={renameTitle}
              onChange={(e) => setRenameTitle(e.target.value)}
              placeholder="Conversation title"
              maxLength={160}
              autoFocus
              onKeyDown={(e) => {
                if (e.key === 'Enter') handleRenameSave();
                if (e.key === 'Escape') setRenameDialogId(null);
              }}
            />
            <div className="dialog-actions">
              <button className="secondary-button" onClick={() => setRenameDialogId(null)}>
                Cancel
              </button>
              <button
                className="primary-button"
                onClick={handleRenameSave}
                disabled={!renameTitle.trim()}
              >
                Save
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Dialog */}
      {deleteDialogId && (
        <div className="dialog-overlay" onClick={() => setDeleteDialogId(null)}>
          <div className="dialog" onClick={(e) => e.stopPropagation()}>
            <h2>Delete Conversation</h2>
            <p>Are you sure you want to delete this conversation? This action cannot be undone.</p>
            <div className="dialog-actions">
              <button className="secondary-button" onClick={() => setDeleteDialogId(null)}>
                Cancel
              </button>
              <button className="danger-button" onClick={handleDeleteConfirm}>
                Delete
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Share Dialog */}
      {shareDialogId && (
        <div className="dialog-overlay" onClick={() => setShareDialogId(null)}>
          <div className="dialog" onClick={(e) => e.stopPropagation()}>
            <h2>Share Conversation</h2>
            <p>
              Generate a secure link to share this conversation. The link will expire in 7 days and
              can be accessed up to 100 times.
            </p>
            {!shareUrl ? (
              <button
                className="primary-button"
                onClick={handleCreateShare}
                disabled={shareLoading}
              >
                {shareLoading ? 'Generating...' : 'Generate Share Link'}
              </button>
            ) : (
              <div className="share-url-container">
                <input type="text" value={shareUrl} readOnly className="share-url-input" />
                <button className="primary-button" onClick={handleCopyShare}>
                  Copy Link
                </button>
              </div>
            )}
            <div className="dialog-actions">
              <button className="secondary-button" onClick={() => setShareDialogId(null)}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
