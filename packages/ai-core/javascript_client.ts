/**
 * NexusAI JavaScript/TypeScript Client
 * Simple client for NexusAI Public API
 */

import crypto from 'crypto';

interface Message {
  role: string;
  content: string;
}

interface ChatCompletionRequest {
  model: string;
  messages: Message[];
  max_tokens?: number;
  temperature?: number;
}

interface ChatCompletionResponse {
  id: string;
  model: string;
  choices: Array<{
    index: number;
    message: { role: string; content: string };
    finish_reason: string;
  }>;
  usage: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

class NexusAIClient {
  private apiKey: string;
  private baseUrl: string;
  private sharedSecret: string;

  constructor(apiKey: string, baseUrl: string = 'http://localhost:4000') {
    this.apiKey = apiKey;
    this.baseUrl = baseUrl;
    this.sharedSecret = process.env.SHARED_SECRET || 'nexus-shared-secret-key-2024';
  }

  private generateHMACHeaders(accountId: string): Record<string, string> {
    const timestamp = Math.floor(Date.now() / 1000).toString();
    const nonce = crypto.randomBytes(16).toString('hex');

    const message = `${accountId}:${timestamp}:${nonce}`;
    const signature = crypto
      .createHmac('sha256', this.sharedSecret)
      .update(message)
      .digest('hex');

    return {
      'X-Timestamp': timestamp,
      'X-Nonce': nonce,
      'X-Signature': signature,
    };
  }

  async listModels(): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/models`, {
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
      },
    });

    return response.json();
  }

  async chatCompletion(
    request: ChatCompletionRequest,
    options: { useHMAC?: boolean; accountId?: string } = {}
  ): Promise<ChatCompletionResponse> {
    const headers: Record<string, string> = {
      'Authorization': `Bearer ${this.apiKey}`,
      'Content-Type': 'application/json',
    };

    if (options.useHMAC) {
      if (!options.accountId) {
        throw new Error('accountId required when useHMAC=true');
      }
      Object.assign(headers, this.generateHMACHeaders(options.accountId));
    }

    const response = await fetch(`${this.baseUrl}/api/v1/chat/completions`, {
      method: 'POST',
      headers,
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  async getUsage(): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/usage`, {
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
      },
    });

    return response.json();
  }
}

// Example usage
if (require.main === module) {
  const API_KEY = process.env.NEXUSAI_API_KEY || 'your-api-key-here';
  const ACCOUNT_ID = process.env.NEXUSAI_ACCOUNT_ID || 'your-account-id-here';

  const client = new NexusAIClient(API_KEY);

  // List models
  console.log('=== Available Models ===');
  client.listModels().then(models => console.log(JSON.stringify(models, null, 2)));

  // Chat completion without HMAC
  console.log('\n=== Chat Completion (Basic) ===');
  client.chatCompletion({
    model: 'nexus-core-01',
    messages: [{ role: 'user', content: 'Hello, how are you?' }],
  }).then(response => console.log(JSON.stringify(response, null, 2)));

  // Chat completion with HMAC
  console.log('\n=== Chat Completion (HMAC) ===');
  client.chatCompletion({
    model: 'nexus-core-01',
    messages: [{ role: 'user', content: 'What is 2 plus 2?' }],
  }, { useHMAC: true, accountId: ACCOUNT_ID })
    .then(response => console.log(JSON.stringify(response, null, 2)));

  // Get usage
  console.log('\n=== Usage Statistics ===');
  client.getUsage().then(usage => console.log(JSON.stringify(usage, null, 2)));
}

export { NexusAIClient, ChatCompletionRequest, ChatCompletionResponse };
