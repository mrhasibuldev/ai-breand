/**
 * Rate Limiting for Public API
 * Implements per-key and per-user rate limits
 */

import crypto from 'crypto';

interface RateLimitEntry {
  count: number;
  resetTime: number;
}

class RateLimiter {
  private storage: Map<string, RateLimitEntry> = new Map();
  private cleanupInterval: NodeJS.Timeout;

  constructor() {
    // Clean up expired entries every minute
    this.cleanupInterval = setInterval(() => this.cleanup(), 60000);
  }

  /**
   * Check if request is within rate limits
   * Returns true if allowed, false if rate limited
   */
  checkLimit(identifier: string, maxRequests: number, windowMs: number): { allowed: boolean; remaining: number; resetTime: number } {
    const now = Date.now();
    const entry = this.storage.get(identifier);

    if (!entry || now >= entry.resetTime) {
      // New window or expired window
      const newEntry: RateLimitEntry = {
        count: 1,
        resetTime: now + windowMs
      };
      this.storage.set(identifier, newEntry);
      return { allowed: true, remaining: maxRequests - 1, resetTime: newEntry.resetTime };
    }

    // Check if limit exceeded
    if (entry.count >= maxRequests) {
      return { allowed: false, remaining: 0, resetTime: entry.resetTime };
    }

    // Increment counter
    entry.count++;
    this.storage.set(identifier, entry);
    return { allowed: true, remaining: maxRequests - entry.count, resetTime: entry.resetTime };
  }

  /**
   * Clean up expired entries
   */
  private cleanup(): void {
    const now = Date.now();
    for (const [key, entry] of this.storage.entries()) {
      if (now >= entry.resetTime) {
        this.storage.delete(key);
      }
    }
  }

  /**
   * Reset limit for a specific identifier (for testing or admin)
   */
  resetLimit(identifier: string): void {
    this.storage.delete(identifier);
  }

  /**
   * Get current count for an identifier
   */
  getCount(identifier: string): number {
    const entry = this.storage.get(identifier);
    if (!entry) return 0;
    return entry.count;
  }

  /**
   * Cleanup on shutdown
   */
  destroy(): void {
    clearInterval(this.cleanupInterval);
    this.storage.clear();
  }
}

// Global rate limiter instance
const rateLimiter = new RateLimiter();

// Rate limit configuration
const RATE_LIMITS = {
  perKey: {
    maxRequests: 60,  // 60 requests per minute
    windowMs: 60000   // 1 minute
  },
  perUser: {
    maxRequests: 1000,  // 1000 requests per day
    windowMs: 86400000  // 24 hours
  }
};

/**
 * Rate limit middleware for API key
 */
export function rateLimitApiKey(apiKeyId: string) {
  const result = rateLimiter.checkLimit(
    `apikey:${apiKeyId}`,
    RATE_LIMITS.perKey.maxRequests,
    RATE_LIMITS.perKey.windowMs
  );

  return result;
}

/**
 * Rate limit middleware for user
 */
export function rateLimitUser(accountId: string) {
  const result = rateLimiter.checkLimit(
    `user:${accountId}`,
    RATE_LIMITS.perUser.maxRequests,
    RATE_LIMITS.perUser.windowMs
  );

  return result;
}

/**
 * Get rate limiter instance (for testing)
 */
export function getRateLimiter(): RateLimiter {
  return rateLimiter;
}

export { RateLimiter, RATE_LIMITS };
