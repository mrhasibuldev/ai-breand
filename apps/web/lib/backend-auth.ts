/**
 * Backend Authentication Service
 *
 * Handles authentication using the backend API
 * Uses HTTP-only cookies for session management
 */

const API_BASE = process.env.NEXT_PUBLIC_API_ORIGIN || 'http://localhost:4000';
const REQUEST_TIMEOUT = 15000; // 15 seconds

export interface User {
  id: string;
  email: string;
}

export interface AuthResponse {
  account_id: string;
  email: string;
  authenticated: boolean;
}

export interface SessionResponse {
  authenticated: boolean;
  account_id?: string;
  email?: string;
}

/**
 * Fetch with timeout
 */
async function fetchWithTimeout(
  url: string,
  options: RequestInit = {},
  timeout = REQUEST_TIMEOUT,
): Promise<Response> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
    });
    clearTimeout(timeoutId);
    return response;
  } catch (error) {
    clearTimeout(timeoutId);
    if (error instanceof Error && error.name === 'AbortError') {
      throw new Error('Request timeout');
    }
    throw error;
  }
}

/**
 * Register a new user
 */
export async function signUp(email: string, password: string): Promise<AuthResponse> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/auth/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Registration failed';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Sign in a user
 */
export async function signIn(email: string, password: string): Promise<AuthResponse> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Login failed';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Sign out the current user
 */
export async function signOut(): Promise<void> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/auth/logout`, {
    method: 'POST',
    credentials: 'include',
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Logout failed';
    throw new Error(errorMessage);
  }
}

/**
 * Get current session
 */
export async function getSession(): Promise<SessionResponse> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/auth/session`, {
    method: 'GET',
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Only a definitive 401 means "not authenticated". Any other failure
  // (5xx, DB cold start, proxy error) is transient — throw so callers
  // preserve the existing session instead of forcing Guest Mode.
  if (response.status === 401 || response.status === 403) {
    return { authenticated: false };
  }

  if (!response.ok) {
    throw new Error(`Session check failed: HTTP ${response.status}`);
  }

  return response.json();
}

/**
 * Check if backend is configured
 */
export function isBackendConfigured(): boolean {
  return !!API_BASE;
}
