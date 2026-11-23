# NexusAI API Platform Architecture

**Date:** 2026-11-22
**Type:** Architecture Design Document
**Status:** DESIGN ONLY - NOT IMPLEMENTED
**Implementation Status:** NOT AUTHORIZED

---

## 1. Overview

This document describes the architecture for the future NexusAI Developer API Platform. This platform will allow external developers to access NexusAI's own AI models through an official, secure API.

**IMPORTANT:** This is design documentation only. No public API endpoints are currently exposed. No API keys are generated. No public authentication is implemented.

---

## 2. Architecture Principles

### 2.1 Independence

- NexusAI must remain an independent AI Brain
- No third-party AI models, APIs, or services
- All inference uses NexusAI's own models, weights, and architecture
- No external AI fallback or backup providers

### 2.2 Security

- Cryptographically secure API key generation
- Secure hash storage where practical
- One-time key display at creation
- Authorization enforcement
- Rate limiting and quotas
- No key exposure in logs
- No localStorage storage of keys
- No internal service credential exposure

### 2.3 Isolation

- Account-level data isolation
- Cross-account access prevention
- Resource quotas per developer
- Separate request tracking per account

---

## 3. Architecture Components

### 3.1 Developer Accounts

**Purpose:** Manage developer identity and access control

**Components:**
- Developer account creation
- Account verification
- Account suspension/deactivation
- Account profile management

**Storage:** Neon PostgreSQL (existing infrastructure)

**Implementation Phase:** Phase C (Future)

---

### 3.2 API Key Management

**Purpose:** Secure authentication for API requests

**Components:**
- Cryptographically secure key generation (using crypto.randomBytes)
- Key format: `nexus_<random_string>`
- Key hashing before storage (SHA-256)
- One-time display at creation
- Key revocation
- Key expiration (optional)
- Key activity logging

**Storage:** Neon PostgreSQL (new table: `api_keys`)

**Schema (Future):**
```sql
CREATE TABLE api_keys (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  developer_id UUID NOT NULL REFERENCES developers(id),
  key_hash VARCHAR(64) NOT NULL UNIQUE,
  key_prefix VARCHAR(16) NOT NULL,
  name VARCHAR(255),
  is_active BOOLEAN DEFAULT true,
  expires_at TIMESTAMP WITH TIME ZONE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  last_used_at TIMESTAMP WITH TIME ZONE,
  revoked_at TIMESTAMP WITH TIME ZONE,
  INDEX idx_developer_id (developer_id),
  INDEX idx_key_hash (key_hash)
);
```

**Implementation Phase:** Phase C (Future)

---

### 3.3 Authentication

**Purpose:** Validate API requests

**Components:**
- Bearer token authentication
- API key validation
- Account status check
- Rate limit enforcement
- Request signing (optional for future)

**Authentication Flow:**
```
1. Client sends request with Authorization: Bearer nexus_...
2. API extracts API key
3. API computes hash of key
4. API queries database for matching hash
5. API checks if key is active and not expired
6. API checks if developer account is active
7. API checks rate limits
8. Request proceeds if all checks pass
```

**Implementation Phase:** Phase C (Future)

---

### 3.4 Rate Limiting

**Purpose:** Prevent abuse and ensure fair usage

**Components:**
- Per-developer rate limits
- Per-key rate limits
- Per-endpoint rate limits
- Sliding window algorithm
- Redis or in-memory storage for counters

**Rate Limit Tiers (Future):**
- Free: 100 requests/day
- Basic: 1,000 requests/day
- Pro: 10,000 requests/day
- Enterprise: Custom

**Implementation Phase:** Phase D (Future)

---

### 3.5 Request Validation

**Purpose:** Ensure requests are valid and safe

**Components:**
- Input validation
- Schema validation
- Content length limits
- Malicious input detection
- SQL injection prevention
- XSS prevention

**Implementation Phase:** Phase B (Future)

---

### 3.6 Model Selection

**Purpose:** Allow developers to choose specific NexusAI models

**Components:**
- Model availability checking
- Model routing
- Model fallback logic
- Model metadata exposure

**Available Models:**
- nexus-core-01 (General Purpose)
- nexus-core-02 (Reasoning Specialist)
- nexus-core-03 (Math Specialist)
- nexus-core-04 (Knowledge Specialist)
- nexus-medium (Fallback)

**Implementation Phase:** Phase B (Future, requires ML service enhancement)

---

### 3.7 Usage Tracking

**Purpose:** Monitor API usage for billing and analytics

**Components:**
- Request logging
- Token counting
- Latency tracking
- Error tracking
- Per-developer usage aggregation

**Storage:** Neon PostgreSQL (new table: `api_usage_logs`)

**Schema (Future):**
```sql
CREATE TABLE api_usage_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  developer_id UUID NOT NULL REFERENCES developers(id),
  api_key_id UUID REFERENCES api_keys(id),
  endpoint VARCHAR(255) NOT NULL,
  model_used VARCHAR(100),
  input_tokens INTEGER,
  output_tokens INTEGER,
  latency_ms INTEGER,
  status_code INTEGER,
  error_message TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  INDEX idx_developer_id (developer_id),
  INDEX idx_created_at (created_at)
);
```

**Implementation Phase:** Phase D (Future)

---

### 3.8 Error Handling

**Purpose:** Provide clear, actionable error messages

**Error Codes:**
- `401 Unauthorized` - Invalid or missing API key
- `403 Forbidden` - Account suspended or quota exceeded
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error
- `503 Service Unavailable` - ML service down

**Error Response Format:**
```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Rate limit exceeded. Limit: 1000 requests/day.",
    "details": {
      "limit": 1000,
      "remaining": 0,
      "reset_at": "2026-11-23T00:00:00Z"
    }
  }
}
```

**Implementation Phase:** Phase B (Future)

---

### 3.9 API Versioning

**Purpose:** Allow API evolution without breaking changes

**Strategy:** URL-based versioning

**Versions:**
- `/v1/` - Current stable version
- `/v2/` - Future versions

**Deprecation Policy:**
- Minimum 6 months notice before deprecation
- Deprecation headers in responses
- Migration guides

**Implementation Phase:** Phase D (Future)

---

## 4. Proposed Endpoints

### 4.1 Chat Completions

**Endpoint:** `POST /v1/chat/completions`

**Purpose:** Generate chat completions using NexusAI models

**Request:**
```json
{
  "model": "nexus-core-01",
  "messages": [
    { "role": "user", "content": "Hello, NexusAI!" }
  ],
  "max_tokens": 512,
  "temperature": 0.7
}
```

**Response:**
```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1699000000,
  "model": "nexus-core-01",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you today?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 8,
    "total_tokens": 18
  }
}
```

**Implementation Phase:** Phase D (Future)

---

### 4.2 Models List

**Endpoint:** `GET /v1/models`

**Purpose:** List available NexusAI models

**Response:**
```json
{
  "object": "list",
  "data": [
    {
      "id": "nexus-core-01",
      "object": "model",
      "created": 1699000000,
      "owned_by": "nexusai"
    }
  ]
}
```

**Implementation Phase:** Phase D (Future)

---

### 4.3 Usage Statistics

**Endpoint:** `GET /v1/usage`

**Purpose:** Get developer usage statistics

**Response:**
```json
{
  "period_start": "2026-11-01T00:00:00Z",
  "period_end": "2026-11-30T23:59:59Z",
  "total_requests": 1000,
  "total_tokens": 50000,
  "rate_limit": {
    "limit": 1000,
    "remaining": 500,
    "reset_at": "2026-11-23T00:00:00Z"
  }
}
```

**Implementation Phase:** Phase D (Future)

---

### 4.4 Simple Chat

**Endpoint:** `POST /v1/chat`

**Purpose:** Simple chat interface (simplified)

**Request:**
```json
{
  "message": "Hello, NexusAI!",
  "model": "nexus-core-01"
}
```

**Response:**
```json
{
  "response": "Hello! How can I help you today?",
  "model": "nexus-core-01",
  "tokens_used": 18
}
```

**Implementation Phase:** Phase D (Future)

---

## 5. Security Design

### 5.1 API Key Generation

**Algorithm:**
```typescript
import crypto from 'crypto';

function generateApiKey(): string {
  const randomBytes = crypto.randomBytes(32);
  const key = `nexus_${randomBytes.toString('base64').replace(/[^a-zA-Z0-9]/g, '').substring(0, 32)}`;
  return key;
}

function hashApiKey(key: string): string {
  return crypto.createHash('sha256').update(key).digest('hex');
}
```

**Security Properties:**
- 256-bit random data
- Base64 encoding (URL-safe)
- SHA-256 hash for storage
- Keys are never stored in plaintext

---

### 5.2 Key Display Policy

**One-Time Display:**
- Full key shown only once at creation
- Subsequent views show only prefix (first 8 characters)
- Cannot retrieve full key after creation
- Must generate new key if lost

**UI Flow:**
1. User generates new key
2. System displays: "Your API Key: nexus_abc123... (Click to copy)"
3. User confirms: "I have saved this key"
4. System hides full key
5. Future views show: "nexus_abc123..."

---

### 5.3 Rate Limiting Algorithm

**Sliding Window:**
```typescript
class RateLimiter {
  private requests: Map<string, number[]> = new Map();
  private windowMs: number = 24 * 60 * 60 * 1000; // 24 hours
  private maxRequests: number = 1000;

  async checkLimit(developerId: string): Promise<boolean> {
    const now = Date.now();
    const cutoff = now - this.windowMs;
    
    let timestamps = this.requests.get(developerId) || [];
    timestamps = timestamps.filter(t => t > cutoff);
    
    if (timestamps.length >= this.maxRequests) {
      return false;
    }
    
    timestamps.push(now);
    this.requests.set(developerId, timestamps);
    return true;
  }
}
```

---

### 5.4 Authorization Enforcement

**Middleware:**
```typescript
async function requireApiKey(request: Request, reply: Reply) {
  const authHeader = request.headers.authorization;
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return reply.status(401).send({ error: 'Missing API key' });
  }

  const apiKey = authHeader.substring(7);
  const keyHash = hashApiKey(apiKey);

  const keyRecord = await db.apiKeys.findOne({ key_hash: keyHash });
  if (!keyRecord || !keyRecord.is_active) {
    return reply.status(401).send({ error: 'Invalid API key' });
  }

  if (keyRecord.expires_at && keyRecord.expires_at < new Date()) {
    return reply.status(401).send({ error: 'API key expired' });
  }

  const developer = await db.developers.findOne({ id: keyRecord.developer_id });
  if (!developer || !developer.is_active) {
    return reply.status(403).send({ error: 'Account suspended' });
  }

  request.developerId = developer.id;
  request.apiKeyId = keyRecord.id;
}
```

---

## 6. Implementation Phases

### Phase A: Developer UI Foundation (CURRENT)

**Status:** COMPLETED
**Scope:**
- Developer navigation in Sidebar
- Developer Workspace component
- Developer Overview dashboard
- My Models inventory display
- Model Playground foundation

**Deliverables:**
- Developer navigation item
- DeveloperWorkspace.tsx
- DeveloperOverview.tsx
- MyModels.tsx
- ModelPlayground.tsx
- API endpoint for model status (read-only)

**Security:** No public API exposure

---

### Phase B: Internal API Foundation (FUTURE)

**Status:** NOT IMPLEMENTED
**Scope:**
- Internal API contracts
- Authentication design
- Model access abstraction
- Error handling
- Request validation

**Deliverables:**
- API contract interfaces
- Authentication middleware
- Validation schemas
- Error response formats

**Security:** Internal use only, no public exposure

---

### Phase C: Developer Authentication and API Keys (FUTURE)

**Status:** NOT IMPLEMENTED
**Scope:**
- Developer access control
- API key creation
- API key revocation
- Secure storage
- Usage tracking foundation

**Deliverables:**
- Developer account management
- API key generation UI
- API key storage
- Database migrations

**Security:** Requires database schema changes (requires approval)

---

### Phase D: Public Developer API (FUTURE)

**Status:** NOT IMPLEMENTED
**Scope:**
- Versioned endpoints
- Rate limiting
- Quotas
- Documentation
- Monitoring
- Security testing

**Deliverables:**
- Public API endpoints
- Rate limiting implementation
- Usage tracking
- API documentation
- Security audit

**Security:** Requires full security review before public exposure

---

## 7. Database Schema Changes (FUTURE)

**IMPORTANT:** These schema changes are NOT IMPLEMENTED and require separate approval.

### 7.1 Developers Table

```sql
CREATE TABLE developers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  display_name VARCHAR(255),
  email VARCHAR(255) UNIQUE,
  is_active BOOLEAN DEFAULT true,
  tier VARCHAR(50) DEFAULT 'free',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  INDEX idx_user_id (user_id),
  INDEX idx_email (email)
);
```

### 7.2 API Keys Table

```sql
CREATE TABLE api_keys (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  developer_id UUID NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
  key_hash VARCHAR(64) NOT NULL UNIQUE,
  key_prefix VARCHAR(16) NOT NULL,
  name VARCHAR(255),
  is_active BOOLEAN DEFAULT true,
  expires_at TIMESTAMP WITH TIME ZONE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  last_used_at TIMESTAMP WITH TIME ZONE,
  revoked_at TIMESTAMP WITH TIME ZONE,
  INDEX idx_developer_id (developer_id),
  INDEX idx_key_hash (key_hash)
);
```

### 7.3 API Usage Logs Table

```sql
CREATE TABLE api_usage_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  developer_id UUID NOT NULL REFERENCES developers(id) ON DELETE CASCADE,
  api_key_id UUID REFERENCES api_keys(id) ON DELETE SET NULL,
  endpoint VARCHAR(255) NOT NULL,
  model_used VARCHAR(100),
  input_tokens INTEGER,
  output_tokens INTEGER,
  latency_ms INTEGER,
  status_code INTEGER,
  error_message TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  INDEX idx_developer_id (developer_id),
  INDEX idx_created_at (created_at)
);
```

---

## 8. Documentation Structure

### 8.1 API Documentation

**Sections:**
- Introduction
- Authentication
- Rate Limits
- Models
- Endpoints
- Error Codes
- Best Practices
- SDK Reference (Future)

### 8.2 Quick Start

**Steps:**
1. Create developer account
2. Generate API key
3. Install SDK (Future)
4. Make first request
5. Review response

### 8.3 Examples

**Languages:**
- JavaScript/TypeScript
- Python
- cURL
- Node.js

---

## 9. Monitoring and Observability

### 9.1 Metrics

**Metrics to Track:**
- Request rate per developer
- Error rate per endpoint
- Latency percentiles
- Token usage
- Model usage distribution

### 9.2 Logging

**Log Events:**
- API key usage
- Authentication failures
- Rate limit violations
- Model errors
- System errors

### 9.3 Alerts

**Alert Conditions:**
- High error rate (> 5%)
- High latency (> 2s p95)
- Rate limit abuse
- Service degradation

---

## 10. Compliance and Legal

### 10.1 Data Privacy

- No user data stored from API requests
- No request content logged beyond metadata
- GDPR compliance (for EU users)
- Data retention policy

### 10.2 Terms of Service

- Acceptable use policy
- Prohibited use cases
- Rate limit terms
- Service availability terms

### 10.3 SLA

- Uptime target: 99.5%
- Response time target: < 2s p95
- Support response time: < 24 hours

---

## 11. Production Readiness Checklist

**Before Public Launch:**
- [ ] Security audit completed
- [ ] Penetration testing completed
- [ ] Rate limiting tested
- [ ] Authentication tested
- [ ] Error handling tested
- [ ] Monitoring configured
- [ ] Logging configured
- [ ] Backup and recovery tested
- [ ] Disaster recovery plan in place
- [ ] Documentation complete
- [ ] Terms of service published
- [ ] Privacy policy published
- [ ] Support channels established

---

## 12. Conclusion

This architecture document outlines the design for the NexusAI Developer API Platform. The implementation is divided into phases, with Phase A (Developer UI Foundation) currently completed.

**Current Status:**
- Phase A: COMPLETED (UI Foundation)
- Phase B: NOT IMPLEMENTED (Internal API Foundation)
- Phase C: NOT IMPLEMENTED (Authentication and API Keys)
- Phase D: NOT IMPLEMENTED (Public Developer API)

**No public API is currently exposed.**
**No API keys are currently generated.**
**No public authentication is currently implemented.**

All future phases require separate approval before implementation.

---

**Document Status:** DESIGN ONLY
**Implementation Status:** NOT AUTHORIZED
