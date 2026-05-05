"""
Groq LLM Client for CodeGuardian
FREE Tier: 30 requests/minute, unlimited usage
Get API key from: https://console.groq.com/keys
"""

import os
from typing import Optional
from groq import Groq
from llm.llm_interface import LLMInterface


class LLMError(Exception):
    """Raised when LLM generation fails."""
    pass


class GroqClient(LLMInterface):
    """Groq API client - FREE tier with excellent performance"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "openai/gpt-oss-120b"
    ):
        """
        Initialize Groq client

        Args:
            api_key: Groq API key (or set GROQ_API_KEY env var)
            model: Model to use (default: openai/gpt-oss-120b)
                   Options:
                   - openai/gpt-oss-120b (best quality, 500 T/s)
                   - llama-3.3-70b-versatile (alternative)
                   - llama-3.1-8b-instant (fastest, cheapest)
        """
        self.api_key = api_key or os.getenv('GROQ_API_KEY')
        self.model = os.getenv('LLM_MODEL', model)  # Use env var if set
        
        if not self.api_key:
            raise ValueError(
                "Groq API key not found. Set GROQ_API_KEY environment variable "
                "or pass api_key parameter.\n"
                "Get your free API key from: https://console.groq.com/keys"
            )
        
        self.client = Groq(api_key=self.api_key)
        self._last_token_usage: dict = {}
    
    def generate(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.3,
        purpose: str = "",
        **kwargs
    ) -> str:
        """
        Generate text using Groq API

        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0-2.0)
            purpose: Optional purpose/context label for audit logging

        Returns:
            Generated text
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert code security and quality analyst."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )

            try:
                self._last_token_usage = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                }
            except Exception:
                self._last_token_usage = {}
            return response.choices[0].message.content

        except Exception as e:
            raise LLMError(f"Groq API call failed: {e}") from e
    
    def is_available(self) -> bool:
        """Check if Groq API is available"""
        try:
            # Simple test call
            self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5
            )
            return True
        except Exception:
            return False
    
    def get_provider_name(self) -> str:
        """Get provider name"""
        return f"Groq ({self.model})"


# Convenience function
def create_groq_client() -> GroqClient:
    """Create Groq client with default settings"""
    return GroqClient()
