"""
指标信息 Qdrant 仓库模块

负责管理指标信息在 Qdrant 向量数据库中的存储和检索，支持基于向量相似度的指标信息查询。
"""

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from app.entities.metric_info import MetricInfo


class MetricQdrantRepository:
    """
    指标信息 Qdrant 仓库类
    
    提供指标信息的向量存储、检索和删除操作，用于支持基于语义相似性的指标信息召回。
    """
    
    def __init__(self, client: AsyncQdrantClient, collection_name: str = "metric_collection"):
        """
        初始化指标信息仓库
        
        Args:
            client: Qdrant 异步客户端实例
            collection_name: 集合名称，默认为 "metric_collection"
        """
        self.client = client
        self.collection_name = collection_name

    async def init_collection(self, vector_size: int = 768) -> None:
        """
        初始化指标信息集合，如果不存在则创建
        
        Args:
            vector_size: 向量维度，默认为768
        """
        await self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

    async def upsert_metric(self, metric_info: MetricInfo, vector: list[float]) -> None:
        """
        插入或更新单个指标信息及其向量
        
        Args:
            metric_info: 指标信息实体
            vector: 指标信息的向量表示
        """
        payload = {
            "metric_id": metric_info.id,
            "metric_name": metric_info.name,
            "description": metric_info.description,
            "relevant_columns": metric_info.relevant_columns,
            "alias": metric_info.alias
        }
        await self.client.upsert(
            collection_name=self.collection_name,
            points=[PointStruct(id=metric_info.id, vector=vector, payload=payload)],
            wait=True
        )

    async def upsert_metrics(self, metrics: list[tuple[MetricInfo, list[float]]]) -> None:
        """
        批量插入或更新指标信息及其向量
        
        Args:
            metrics: 指标信息实体与向量的元组列表
        """
        points = []
        for idx, (metric_info, vector) in enumerate(metrics):
            payload = {
                "metric_id": metric_info.id,
                "metric_name": metric_info.name,
                "description": metric_info.description,
                "relevant_columns": metric_info.relevant_columns,
                "alias": metric_info.alias
            }
            points.append(PointStruct(id=idx, vector=vector, payload=payload))
        
        await self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True
        )

    async def search(self, query_vector: list[float], limit: int = 10) -> list[MetricInfo]:
        """
        根据向量相似度搜索指标信息
        
        Args:
            query_vector: 查询向量
            limit: 返回结果数量限制，默认为10
        
        Returns:
            匹配的指标信息实体列表
        """
        result = await self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit,
            with_payload=True
        )
        return [
            MetricInfo(
                id=point.payload["metric_id"],
                name=point.payload["metric_name"],
                description=point.payload.get("description", ""),
                relevant_columns=point.payload.get("relevant_columns", []),
                alias=point.payload.get("alias", [])
            )
            for point in result.points
        ]

    async def delete_metric(self, metric_id: str) -> None:
        """
        删除单个指标信息
        
        Args:
            metric_id: 指标信息ID
        """
        await self.client.delete(
            collection_name=self.collection_name,
            points_selector=[metric_id]
        )

    async def clear_collection(self) -> None:
        """清空整个集合"""
        await self.client.delete_collection(collection_name=self.collection_name)