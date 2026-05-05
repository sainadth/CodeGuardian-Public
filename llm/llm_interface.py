"""
Abstract LLM Interface for CodeGuardian
Allows swapping between different LLM providers
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


class LLMInterface(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.3,
        purpose: str = "",
        **kwargs
    ) -> str:
        """
        Generate text from prompt

        Args:
            prompt: The input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0 = deterministic)
            purpose: Optional purpose/context label for audit logging
            **kwargs: Additional provider-specific parameters

        Returns:
            Generated text response
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if LLM provider is available and configured"""
        pass
    
    def get_provider_name(self) -> str:
        """Get the name of this LLM provider"""
        return self.__class__.__name__
