/**
 * Authentication Routes
 *
 * Handles signup, login, and logout using Neon PostgreSQL
 * Uses bcrypt for password hashing and HTTP-only cookies for sessions
 */

import type { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';
import { readDatabaseConfig, createDatabaseClient } from '@nexusai/database-core';
import {
  hashPassword,
  verifyPassword,
  generateSessionToken,
  hashSessionToken,
  verifySessionToken,
} from '../auth-utils.js';

interface SignupBody {
  email: string;
  password: string;
}

interface LoginBody {
  email: string;
  password: string;
}

export async function authRoutes(app: FastifyInstance) {
  const config = readDatabaseConfig();
  const db = createDatabaseClient(config);
  await db.connect();

  /**
   * POST /api/v1/auth/register
   * Create a new account with email and password
   */
  app.post('/api/v1/auth/register', async (request: FastifyRequest, reply: FastifyReply) => {
    const body = request.body as SignupBody;
    const { email, password } = body;

    // Validate input
    if (!email || !password) {
      return reply.status(400).send({ error: 'Email and password are required' });
    }

    if (password.length < 8) {
      return reply.status(400).send({ error: 'Password must be at least 8 characters' });
    }

    try {
      // Check if email already exists
      const existingAccounts = await db.query(
        `SELECT id FROM nexus.accounts WHERE email_normalized = $1 AND deleted_at IS NULL`,
        [email.toLowerCase()],
      );

      if (existingAccounts.rows.length > 0) {
        return reply.status(409).send({ error: 'Email already registered' });
      }

      // Hash password
      const passwordHash = await hashPassword(password);

      // Create account using SECURITY DEFINER function
      const accountResult = await db.query(
        `SELECT * FROM nexus.create_account($1, $2, $3, $4)`,
        ['self-managed', email, email.toLowerCase(), passwordHash],
      );

      const account = accountResult.rows[0] as { create_account: string };
      const accountId = account.create_account;

      console.log('[Auth] Account created:', accountId);

      // Create session
      const sessionToken = generateSessionToken();
      const sessionTokenHash = await hashSessionToken(sessionToken);
      const expiresAt = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000); // 7 days

      const sessionResult = await db.query(
        `INSERT INTO nexus.auth_sessions (account_id, session_token_hash, expires_at)
         VALUES ($1, $2, $3)
         RETURNING id`,
        [accountId, sessionTokenHash, expiresAt],
      );

      const created = sessionResult.rows[0] as { id?: string } | undefined;
      console.log('[Auth] Session created:', created?.id);

      // Set HTTP-only cookie with session token
      reply.setCookie('nexus_session', sessionToken, {
        httpOnly: true,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'lax',
        path: '/',
        maxAge: 7 * 24 * 60 * 60, // 7 days in seconds
      });

      // Also set session_id for efficient lookup (non-sensitive UUID)
      const sessionId = (sessionResult.rows[0] as { id: string }).id;
      reply.setCookie('nexus_session_id', sessionId, {
        httpOnly: true,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'lax',
        path: '/',
        maxAge: 7 * 24 * 60 * 60, // 7 days in seconds
      });

      return reply.status(201).send({
        account_id: accountId,
        email: email.toLowerCase(),
        authenticated: true,
      });
    } catch (error) {
      console.error('[Auth] Registration error:', error);
      const err = error as any;
      console.error('[Auth] Error details:', err.message, err.code, err.detail);
      return reply.status(500).send({ error: 'Registration failed', details: err.message });
    }
  });

  /**
   * POST /api/v1/auth/login
   * Authenticate with email and password
   */
  app.post('/api/v1/auth/login', async (request: FastifyRequest, reply: FastifyReply) => {
    const body = request.body as LoginBody;
    const { email, password } = body;

    // Validate input
    if (!email || !password) {
      return reply.status(400).send({ error: 'Email and password are required' });
    }

    try {
      // Find account by email using SECURITY DEFINER function
      const accountResult = await db.query(
        `SELECT * FROM nexus.get_account_for_login($1)`,
        [email.toLowerCase()],
      );

      console.log('[Auth] Login attempt for:', email.toLowerCase());
      console.log('[Auth] Account found:', accountResult.rows.length > 0);

      if (accountResult.rows.length === 0) {
        return reply.status(401).send({ error: 'Invalid email or password' });
      }

      const account = accountResult.rows[0] as {
        id: string;
        email_normalized: string;
        password_hash: string | null;
        status: string;
      };

      console.log('[Auth] Account status:', account.status);
      console.log('[Auth] Password hash present:', !!account.password_hash);

      // Check account status
      if (account.status !== 'active') {
        return reply.status(403).send({ error: 'Account is not active' });
      }

      // Verify password
      if (!account.password_hash) {
        return reply
          .status(401)
          .send({ error: 'Account uses Supabase Auth, not self-managed auth' });
      }

      console.log('[Auth] Attempting password verification');
      const passwordValid = await verifyPassword(password, account.password_hash);
      console.log('[Auth] Password valid:', passwordValid);
      
      if (!passwordValid) {
        return reply.status(401).send({ error: 'Invalid email or password' });
      }

      // Create session
      const sessionToken = generateSessionToken();
      const sessionTokenHash = await hashSessionToken(sessionToken);
      const expiresAt = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000); // 7 days

      const sessionResult = await db.query(
        `INSERT INTO nexus.auth_sessions (account_id, session_token_hash, expires_at)
         VALUES ($1, $2, $3)
         RETURNING id`,
        [account.id, sessionTokenHash, expiresAt],
      );

      // Set HTTP-only cookie with session token
      reply.setCookie('nexus_session', sessionToken, {
        httpOnly: true,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'lax',
        path: '/',
        maxAge: 7 * 24 * 60 * 60, // 7 days in seconds
      });

      // Also set session_id for efficient lookup (non-sensitive UUID)
      const sessionId = (sessionResult.rows[0] as { id: string }).id;
      reply.setCookie('nexus_session_id', sessionId, {
        httpOnly: true,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'lax',
        path: '/',
        maxAge: 7 * 24 * 60 * 60, // 7 days in seconds
      });

      return reply.send({
        account_id: account.id,
        email: account.email_normalized,
        authenticated: true,
      });
    } catch (error) {
      console.error('[Auth] Login error:', error);
      return reply.status(500).send({ error: 'Login failed' });
    }
  });

  /**
   * POST /api/v1/auth/logout
   * Invalidate the current session
   */
  app.post('/api/v1/auth/logout', async (request: FastifyRequest, reply: FastifyReply) => {
    const sessionToken = request.cookies.nexus_session;
    const sessionId = request.cookies.nexus_session_id;

    if (!sessionToken) {
      return reply.send({ logged_out: true });
    }

    try {
      // Efficient lookup: use session_id if available
      let sessionToDelete = null;

      if (sessionId) {
        const sessionResult = await db.query(
          `SELECT s.id, s.session_token_hash
           FROM nexus.auth_sessions s
           WHERE s.id = $1
           AND s.revoked_at IS NULL
           AND s.expires_at > NOW()`,
          [sessionId],
        );

        if (sessionResult.rows.length > 0) {
          const sessionRow = sessionResult.rows[0] as { id: string; session_token_hash: string };
          const isValid = await verifySessionToken(sessionToken, sessionRow.session_token_hash);
          if (isValid) {
            sessionToDelete = sessionRow.id;
          }
        }
      }

      // Fallback: scan all sessions (backward compatibility)
      if (!sessionToDelete) {
        const sessionsResult = await db.query(
          `SELECT s.id, s.session_token_hash
           FROM nexus.auth_sessions s
           WHERE s.revoked_at IS NULL
           AND s.expires_at > NOW()
           ORDER BY s.created_at DESC
           LIMIT 100`,
        );

        for (const session of sessionsResult.rows) {
          const sessionRow = session as { id: string; session_token_hash: string };
          const isValid = await verifySessionToken(sessionToken, sessionRow.session_token_hash);
          if (isValid) {
            sessionToDelete = sessionRow.id;
            break;
          }
        }
      }

      if (sessionToDelete) {
        // Mark session as revoked
        await db.query(
          `UPDATE nexus.auth_sessions
           SET revoked_at = NOW()
           WHERE id = $1`,
          [sessionToDelete],
        );
      }

      // Clear cookies
      reply.clearCookie('nexus_session', {
        path: '/',
      });
      reply.clearCookie('nexus_session_id', {
        path: '/',
      });

      return reply.send({ logged_out: true });
    } catch (error) {
      console.error('[Auth] Logout error:', error);
      // Still clear cookies even if database error
      reply.clearCookie('nexus_session', { path: '/' });
      reply.clearCookie('nexus_session_id', { path: '/' });
      return reply.send({ logged_out: true });
    }
  });

  /**
   * GET /api/v1/auth/session
   * Validate current session
   */
  app.get('/api/v1/auth/session', async (request: FastifyRequest, reply: FastifyReply) => {
    const sessionToken = request.cookies.nexus_session;
    const sessionId = request.cookies.nexus_session_id;

    console.log(
      '[Auth] Session validation - token present:',
      !!sessionToken,
      'session_id present:',
      !!sessionId,
    );

    if (!sessionToken) {
      return reply.status(401).send({ authenticated: false });
    }

    try {
      // Use SECURITY DEFINER function to bypass RLS for session lookup
      let matchedSession = null;

      if (sessionId) {
        const sessionResult = await db.query(
          `SELECT * FROM nexus.get_session_for_auth($1)`,
          [sessionId],
        );

        console.log('[Auth] Session query result:', sessionResult.rows.length);

        if (sessionResult.rows.length > 0) {
          const sessionRow = sessionResult.rows[0] as {
            id: string;
            account_id: string;
            session_token_hash: string;
            expires_at: Date;
            revoked_at: Date | null;
            email_normalized: string;
            status: string;
          };
          const isValid = await verifySessionToken(sessionToken, sessionRow.session_token_hash);
          console.log('[Auth] Session valid:', isValid);
          if (isValid) {
            matchedSession = sessionRow;
          }
        }
      }

      // Fallback: scan all sessions (backward compatibility)
      if (!matchedSession) {
        const sessionsResult = await db.query(
          `SELECT s.id, s.account_id, s.session_token_hash, s.expires_at, s.revoked_at, a.email_normalized, a.status
           FROM nexus.auth_sessions s
           JOIN nexus.accounts a ON s.account_id = a.id
           WHERE s.revoked_at IS NULL
           AND s.expires_at > NOW()
           ORDER BY s.created_at DESC
           LIMIT 100`,
        );

        for (const session of sessionsResult.rows) {
          const sessionRow = session as {
            id: string;
            account_id: string;
            session_token_hash: string;
            expires_at: Date;
            revoked_at: Date | null;
            email_normalized: string;
            status: string;
          };
          const isValid = await verifySessionToken(sessionToken, sessionRow.session_token_hash);
          if (isValid) {
            matchedSession = sessionRow;
            break;
          }
        }
      }

      console.log('[Auth] Session validation - matched session:', !!matchedSession);

      if (!matchedSession) {
        return reply.status(401).send({ authenticated: false });
      }

      const session = matchedSession as {
        account_id: string;
        email_normalized: string;
        status: string;
        id: string;
      };

      // Check account status
      if (session.status !== 'active') {
        return reply.status(403).send({ authenticated: false, reason: 'Account not active' });
      }

      // Update last_seen_at
      await db.query(
        `UPDATE nexus.auth_sessions
         SET last_seen_at = NOW()
         WHERE id = $1`,
        [session.id],
      );

      return reply.send({
        authenticated: true,
        account_id: session.account_id,
        email: session.email_normalized,
      });
    } catch (error) {
      console.error('[Auth] Session validation error:', error);
      return reply.status(500).send({ error: 'Session validation failed' });
    }
  });
}
