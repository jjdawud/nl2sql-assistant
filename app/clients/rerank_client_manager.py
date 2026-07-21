"""
Rerank客户端管理器模块

负责管理Cross-Encoder重排序模型的加载和调用，提供文本对相关性打分能力。

使用sentence-transformers库加载预训练的Cross-Encoder模型，用于对召回结果进行重排序。
推荐模型：bge-reranker-v2-m3（中文效果好，性能适中）
"""

from typing import Optional

from sentence_transformers import CrossEncoder

from app.conf.app_config import RerankConfig, app_config


class RerankClientManager:
    """
    Rerank客户端管理器
    
    封装Cross-Encoder模型的加载和调用逻辑，提供文本对相关性打分能力。
    """
    
    def __init__(self, config: RerankConfig):
        """
        初始化管理器
        
        Args:
            config: Rerank服务配置对象，包含模型路径等信息
        """
        self.client: Optional[CrossEncoder] = None
        self.config = config

    def init(self):
        """初始化Cross-Encoder模型"""
        self.client = CrossEncoder(
            self.config.model_name,
            max_length=self.config.max_length
        )

    def rerank(self, query: str, documents: list[str], top_k: int = 10) -> list[tuple[int, float]]:
        """
        对文档列表进行重排序
        
        Args:
            query: 查询文本
            documents: 待排序的文档列表
            top_k: 返回前k个最相关的结果
        
        Returns:
            元组列表，每个元组包含(原始索引, 相关性分数)，按分数降序排列
        """
        if self.client is None:
            raise ValueError("Rerank客户端未初始化，请先调用init()方法")
        
        if not documents:
            return []
        
        # 构建(query, document)对
        pairs = [(query, doc) for doc in documents]
        
        # 使用Cross-Encoder计算相关性分数
        scores = self.client.predict(pairs)
        
        # 按分数降序排序，返回(原始索引, 分数)对
        scored_docs = [(idx, float(score)) for idx, score in enumerate(scores)]
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        
        # 返回前top_k个结果
        return scored_docs[:top_k]


# 创建全局单例的Rerank管理器实例
rerank_client_manager = RerankClientManager(app_config.rerank)