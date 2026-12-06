"""
NexusAI Python Client
Simple client for NexusAI Public API
"""

import os
import json
import hmac
import hashlib
import time
import requests
from typing import Optional, Dict, Any

class NexusAIClient:
    """NexusAI Public API Client"""

    def __init__(self, api_key: str, base_url: str = "http://localhost:4000"):
        self.api_key = api_key
        self.base_url = base_url
        self.shared_secret = os.getenv("SHARED_SECRET", "nexus-shared-secret-key-2024")

    def _generate_hmac_headers(self, account_id: str) -> Dict[str, str]:
        """Generate HMAC headers for request signing"""
        timestamp = str(int(time.time()))
        nonce = os.urandom(16).hex()

        message = f"{account_id}:{timestamp}:{nonce}"
        signature = hmac.new(
            self.shared_secret.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()

        return {
            "X-Timestamp": timestamp,
            "X-Nonce": nonce,
            "X-Signature": signature
        }

    def list_models(self) -> Dict[str, Any]:
        """List available models"""
        response = requests.get(
            f"{self.base_url}/api/v1/models",
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return response.json()

    def chat_completion(
        self,
        model: str,
        messages: list,
        max_tokens: int = 64,
        temperature: float = 0.7,
        use_hmac: bool = False,
        account_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send chat completion request

        Args:
            model: Model ID
            messages: Array of message objects with role and content
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            use_hmac: Whether to use HMAC authentication
            account_id: Account ID for HMAC (required if use_hmac=True)
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        if use_hmac:
            if not account_id:
                raise ValueError("account_id required when use_hmac=True")
            headers.update(self._generate_hmac_headers(account_id))

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }

        response = requests.post(
            f"{self.base_url}/api/v1/chat/completions",
            headers=headers,
            json=payload
        )

        return response.json()

    def get_usage(self) -> Dict[str, Any]:
        """Get API usage statistics"""
        response = requests.get(
            f"{self.base_url}/api/v1/usage",
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return response.json()


if __name__ == "__main__":
    # Example usage
    API_KEY = os.getenv("NEXUSAI_API_KEY", "your-api-key-here")
    ACCOUNT_ID = os.getenv("NEXUSAI_ACCOUNT_ID", "your-account-id-here")

    client = NexusAIClient(API_KEY)

    # List models
    print("=== Available Models ===")
    models = client.list_models()
    print(json.dumps(models, indent=2))

    # Chat completion without HMAC
    print("\n=== Chat Completion (Basic) ===")
    response = client.chat_completion(
        model="nexus-core-01",
        messages=[{"role": "user", "content": "Hello, how are you?"}]
    )
    print(json.dumps(response, indent=2))

    # Chat completion with HMAC
    print("\n=== Chat Completion (HMAC) ===")
    response = client.chat_completion(
        model="nexus-core-01",
        messages=[{"role": "user", "content": "What is 2 plus 2?"}],
        use_hmac=True,
        account_id=ACCOUNT_ID
    )
    print(json.dumps(response, indent=2))

    # Get usage
    print("\n=== Usage Statistics ===")
    usage = client.get_usage()
    print(json.dumps(usage, indent=2))
