"""
LLM客户端工厂
统一管理多个LLM客户端
"""

from typing import Optional, Dict, Type
from .base import LLMClient
from .tongyi import TongyiClient
from .deepseek import DeepSeekClient
from .ollama import OllamaClient
from .openclaw import OpenClawClient


class LLMFactory:
    """LLM客户端工厂"""
    
    _clients: Dict[str, LLMClient] = {}
    _current_provider: str = "ollama"
    
    # 支持的客户端类型
    CLIENTS: Dict[str, Type[LLMClient]] = {
        "tongyi": TongyiClient,
        "deepseek": DeepSeekClient,
        "ollama": OllamaClient,
        "openclaw": OpenClawClient,
    }
    
    @classmethod
    def create_client(cls, provider: str, **kwargs) -> Optional[LLMClient]:
        """创建客户端"""
        if provider not in cls.CLIENTS:
            return None
        
        client_class = cls.CLIENTS[provider]
        client = client_class(**kwargs)
        cls._clients[provider] = client
        cls._current_provider = provider
        return client
    
    @classmethod
    def get_client(cls, provider: Optional[str] = None) -> Optional[LLMClient]:
        """获取客户端"""
        provider = provider or cls._current_provider
        
        if provider in cls._clients:
            return cls._clients[provider]
        
        # 自动创建默认客户端
        return cls.create_client(provider)
    
    @classmethod
    def get_current_provider(cls) -> str:
        """获取当前使用的提供商"""
        return cls._current_provider
    
    @classmethod
    def switch_provider(cls, provider: str, **kwargs) -> bool:
        """切换提供商"""
        client = cls.create_client(provider, **kwargs)
        return client is not None
    
    @classmethod
    def list_providers(cls) -> list:
        """列出所有支持的提供商"""
        return list(cls.CLIENTS.keys())
    
    @classmethod
    def test_connection(cls, provider: str, **kwargs) -> bool:
        """测试连接"""
        client = cls.create_client(provider, **kwargs)
        if not client:
            return False
        
        try:
            response = client.generate("你好", max_tokens=10)
            return response.is_success
        except:
            return False
