import httpx
import json
import logging
from typing import Dict, List, Optional, AsyncGenerator, Any
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

class DeepSeekService:
    """Service for interacting with DeepSeek API"""
    
    _instance = None
    _client = None
    
    @classmethod
    def initialize(cls):
        """Initialize singleton instance"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    @classmethod
    async def close(cls):
        """Close HTTP client"""
        if cls._instance and cls._instance._client:
            await cls._instance._client.aclose()
            cls._instance._client = None
            cls._instance = None
    
    def __init__(self):
        if DeepSeekService._instance is None:
            DeepSeekService._instance = self
            DeepSeekService._client = httpx.AsyncClient(
                base_url=settings.DEEPSEEK_BASE_URL,
                headers={
                    "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}",
                    "Content-Type": "application/json"
                },
                timeout=30.0
            )
            self._client = DeepSeekService._client
        else:
            self._client = DeepSeekService._client
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
        stream: bool = False
    ) -> str:
        """Generate completion from DeepSeek"""
        try:
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": settings.DEEPSEEK_MODEL,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": stream
            }
            
            if stream:
                return await self._stream_generation(payload)
            else:
                response = await self._client.post(
                    "/chat/completions",
                    json=payload
                )
                response.raise_for_status()
                
                data = response.json()
                return data["choices"][0]["message"]["content"]
                
        except httpx.HTTPError as e:
            logger.error(f"DeepSeek API error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Generation error: {str(e)}")
            raise
    
    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> AsyncGenerator[str, None]:
        """Stream generation from DeepSeek"""
        try:
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": settings.DEEPSEEK_MODEL,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": True
            }
            
            async with httpx.AsyncClient() as client:
                async with client.stream(
                    "POST",
                    f"{settings.DEEPSEEK_BASE_URL}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json=payload,
                    timeout=30.0
                ) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data = line[6:]
                            if data.strip() == "[DONE]":
                                break
                            
                            try:
                                chunk = json.loads(data)
                                if "choices" in chunk and chunk["choices"]:
                                    delta = chunk["choices"][0].get("delta", {})
                                    if "content" in delta:
                                        yield delta["content"]
                            except json.JSONDecodeError:
                                continue
                                
        except Exception as e:
            logger.error(f"Stream error: {str(e)}")
            yield f"\n[Error: {str(e)}]"
    
    async def _stream_generation(self, payload: Dict) -> AsyncGenerator[str, None]:
        """Handle streaming generation"""
        async for chunk in self.stream(
            prompt=payload["messages"][-1]["content"],
            system_prompt=(
                payload["messages"][0]["content"] 
                if payload["messages"][0]["role"] == "system" 
                else None
            ),
            temperature=payload.get("temperature", 0.7),
            max_tokens=payload.get("max_tokens", 1000)
        ):
            yield chunk
    
    async def health_check(self) -> Dict[str, Any]:
        """Check DeepSeek API health"""
        try:
            if not self._client:
                return {"status": "unhealthy", "error": "Client not initialized"}
            
            # Simple test request
            test_prompt = "Hello, please respond with 'OK'"
            response = await self.generate(
                prompt=test_prompt,
                temperature=0.1,
                max_tokens=10
            )
            
            return {
                "status": "healthy" if "OK" in response else "degraded",
                "response_time": "test_completed",
                "model": settings.DEEPSEEK_MODEL
            }
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "model": settings.DEEPSEEK_MODEL
            }

