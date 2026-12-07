/**
 * HMAC Authentication for Public API
 * Provides request signing and verification for secure API access
 */

import crypto from 'crypto';
import { readDatabaseConfig, createDatabaseClient } from '@nexusai/database-core';

interface HMACSignature {
  timestamp: string;
  nonce: string;
  signature: string;
}

interface VerifiedRequest {
  valid: boolean;
  accountId?: string;
  error?: string;
}

const SHARED_SECRET = process.env.SHARED_SECRET || 'nexus-shared-secret-key-2024';
const TIMESTAMP_TOLERANCE_MS = 5 * 60 * 1000; // 5 minutes

/**
 * Generate HMAC signature for a request
 */
export function generateSignature(accountId: string, timestamp: string, nonce: string): string {
  const message = `${accountId}:${timestamp}:${nonce}`;
  return crypto
    .createHmac('sha256', SHARED_SECRET)
    .update(message)
    .digest('hex');
}

/**
 * Verify HMAC signature from request headers
 */
export async function verifySignature(
  accountId: string,
  timestamp: string,
  nonce: string,
  signature: string
): Promise<VerifiedRequest> {
  // Validate timestamp (prevent replay)
  const now = Date.now();
  const requestTime = parseInt(timestamp, 10);

  if (isNaN(requestTime)) {
    return { valid: false, error: 'Invalid timestamp format' };
  }

  if (Math.abs(now - requestTime * 1000) > TIMESTAMP_TOLERANCE_MS) {
    return { valid: false, error: 'Timestamp expired' };
  }

  // Verify nonce hasn't been used (replay protection)
  const nonceUsed = await checkNonce(nonce);
  if (nonceUsed) {
    return { valid: false, error: 'Replay detected - nonce already used' };
  }

  // Verify signature
  const expectedSignature = generateSignature(accountId, timestamp, nonce);

  // Use constant-time comparison to prevent timing attacks
  const signatureValid = crypto.timingSafeEqual(
    Buffer.from(signature, 'hex'),
    Buffer.from(expectedSignature, 'hex')
  );

  if (!signatureValid) {
    return { valid: false, error: 'Invalid signature' };
  }

  // Mark nonce as used
  await markNonceUsed(nonce);

  return { valid: true, accountId };
}

/**
 * In-memory nonce store (process-local)
 * For distributed deployment, this should be replaced with Redis or similar
 */
const nonceStore = new Set<string>();
const nonceCleanupInterval = setInterval(() => {
  // Clean up nonces older than timestamp tolerance
  const now = Date.now();
  for (const nonce of nonceStore) {
    const parts = nonce.split(':');
    const rawTimestamp = parts[1];
    if (rawTimestamp) {
      const timestamp = parseInt(rawTimestamp, 10);
      if (now - timestamp * 1000 > TIMESTAMP_TOLERANCE_MS) {
        nonceStore.delete(nonce);
      }
    }
  }
}, 60000); // Clean up every minute

/**
 * Check if nonce has been used
 */
async function checkNonce(nonce: string): Promise<boolean> {
  return nonceStore.has(nonce);
}

/**
 * Mark nonce as used
 */
async function markNonceUsed(nonce: string): Promise<void> {
  nonceStore.add(nonce);
}

/**
 * Extract and verify HMAC headers from request
 */
export function extractHMACHeaders(headers: any): HMACSignature | null {
  const timestamp = headers['x-timestamp'] || headers['X-Timestamp'];
  const nonce = headers['x-nonce'] || headers['X-Nonce'];
  const signature = headers['x-signature'] || headers['X-Signature'];

  if (!timestamp || !nonce || !signature) {
    return null;
  }

  return { timestamp, nonce, signature };
}

/**
 * Generate nonce for a request
 */
export function generateNonce(): string {
  return crypto.randomBytes(16).toString('hex');
}

/**
 * Get current timestamp in seconds
 */
export function getCurrentTimestamp(): string {
  return Math.floor(Date.now() / 1000).toString();
}
