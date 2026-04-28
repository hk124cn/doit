from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import aiohttp
import asyncio

class AIProvider(ABC):
    """Abstract base class for AI providers"""
    
    @abstractmethod
    async def chat(self, messages: list, model: str, **kwargs) -> str:
        """Call chat completion API"""
        pass
    
    @abstractmethod
    async def test_connection(self) -> Dict[str, Any]:
        """Test connection to the provider"""
        pass

class OpenAIProvider(AIProvider):
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
    
    async def chat(self, messages: list, model: str, **kwargs) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": kwargs.get("temperature", 0.3),
                    "max_tokens": kwargs.get("max_tokens", 2000)
                },
                timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                resp.raise_for_status()
                data = await resp.json()
                return data["choices"][0]["message"]["content"]
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            start = asyncio.get_event_loop().time()
            response = await self.chat(
                messages=[{"role": "user", "content": "test"}],
                model="gpt-3.5-turbo"
            )
            latency = int((asyncio.get_event_loop().time() - start) * 1000)
            return {
                "success": True,
                "message": "连接成功",
                "response_preview": response[:100],
                "latency_ms": latency
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"连接失败: {str(e)}",
                "latency_ms": None
            }

class ClaudeProvider(AIProvider):
    """Anthropic Claude API provider"""
    
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
    
    async def chat(self, messages: list, model: str, **kwargs) -> str:
        # Extract system message
        system_msg = ""
        user_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_msg = msg["content"]
            else:
                user_messages.append(msg)
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "system": system_msg,
                    "messages": user_messages,
                    "max_tokens": kwargs.get("max_tokens", 2000),
                    "temperature": kwargs.get("temperature", 0.3)
                },
                timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                resp.raise_for_status()
                data = await resp.json()
                return data["content"][0]["text"]
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            start = asyncio.get_event_loop().time()
            response = await self.chat(
                messages=[{"role": "user", "content": "test"}],
                model="claude-3-haiku-20240307"
            )
            latency = int((asyncio.get_event_loop().time() - start) * 1000)
            return {
                "success": True,
                "message": "连接成功",
                "response_preview": response[:100],
                "latency_ms": latency
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"连接失败: {str(e)}",
                "latency_ms": None
            }

class DeepSeekProvider(OpenAIProvider):
    """DeepSeek uses OpenAI-compatible API"""
    pass

class OllamaProvider(AIProvider):
    """Local Ollama provider (no API key needed)"""
    
    def __init__(self, base_url: str, api_key: str = None):
        self.base_url = base_url.rstrip('/')
    
    async def chat(self, messages: list, model: str, **kwargs) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": model,
                    "messages": messages,
                    "stream": False
                },
                timeout=aiohttp.ClientTimeout(total=60)
            ) as resp:
                resp.raise_for_status()
                data = await resp.json()
                return data["message"]["content"]
    
    async def test_connection(self) -> Dict[str, Any]:
        try:
            start = asyncio.get_event_loop().time()
            response = await self.chat(
                messages=[{"role": "user", "content": "test"}],
                model="llama2"
            )
            latency = int((asyncio.get_event_loop().time() - start) * 1000)
            return {
                "success": True,
                "message": "连接成功",
                "response_preview": response[:100],
                "latency_ms": latency
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"连接失败: {str(e)}",
                "latency_ms": None
            }

class CustomProvider(OpenAIProvider):
    """Custom OpenAI-compatible provider"""
    pass

# Provider factory
PROVIDER_CLASSES = {
    "openai": OpenAIProvider,
    "claude": ClaudeProvider,
    "deepseek": DeepSeekProvider,
    "ollama": OllamaProvider,
    "custom": CustomProvider,
}

def get_provider(provider_type: str, base_url: str, api_key: str):
    """Factory function to create provider instance"""
    provider_class = PROVIDER_CLASSES.get(provider_type)
    if not provider_class:
        raise ValueError(f"Unsupported provider: {provider_type}")
    
    if provider_type == "ollama":
        return provider_class(base_url, None)
    return provider_class(base_url, api_key)
