"""
Embedding客户端管理器模块

负责管理HuggingFace Embedding服务的连接和初始化，提供文本向量生成能力。
"""

from typing import Optional

from langchain_huggingface import HuggingFaceEndpointEmbeddings

from app.conf.app_config import EmbeddingConfig, app_config


class EmbeddingClientManager:
    """
    Embedding客户端管理器
    
    封装HuggingFace Embedding服务的初始化和访问逻辑，提供文本向量化能力。
    """
    
    def __init__(self, config: EmbeddingConfig):
        """
        初始化管理器
        
        Args:
            config: Embedding服务配置对象，包含地址、端口等信息
        """
        self.client: Optional[HuggingFaceEndpointEmbeddings] = None
        self.config = config

    def _get_url(self):
        """拼接Embedding服务的完整HTTP地址"""
        return f"http://{self.config.host}:{self.config.port}"

    def init(self):
        """初始化Embedding客户端实例"""
        self.client = HuggingFaceEndpointEmbeddings(model=self._get_url())


# 创建全局单例的Embedding管理器实例
embedding_client_manager = EmbeddingClientManager(app_config.embedding)