"""
列信息 Qdrant 仓库模块

负责管理列信息在 Qdrant 向量数据库中的存储和检索，支持基于向量相似度的列信息查询。
"""

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, SearchRequest

from app.entities.column_info import ColumnInfo


class ColumnQdrantRepository:
    """
    列信息 Qdrant 仓库类
    
    提供列信息的向量存储、检索和删除操作，用于支持基于语义相似性的列信息召回。
    """
    
    def __init__(self, client: AsyncQdrantClient, collection_name: str = "column_collection"):
        """
        初始化列信息仓库
        
        Args:
            client: Qdrant 异步客户端实例
            collection_name: 集合名称，默认为 "column_collection"
        """
        self.client = client
        self.collection_name = collection_name

    async def init_collection(self, vector_size: int = 768) -> None:
        """
        初始化列信息集合，如果不存在则创建
        
        Args:
            vector_size: 向量维度，默认为768
        """
        await self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

    async def upsert_column(self, column_info: ColumnInfo, vector: list[float]) -> None:
        """
        插入或更新单个列信息及其向量
        
        Args:
            column_info: 列信息实体
            vector: 列信息的向量表示
        """
        payload = {
            "column_id": column_info.id,
            "column_name": column_info.name,
            "table_id": column_info.table_id,
            "type": column_info.type,
            "role": column_info.role,
            "description": column_info.description,
            "alias": column_info.alias
        }
        await self.client.upsert(
            collection_name=self.collection_name,
            points=[PointStruct(id=column_info.id, vector=vector, payload=payload)],
            wait=True
        )

    async def upsert_columns(self, columns: list[tuple[ColumnInfo, list[float]]]) -> None:
        """
        批量插入或更新列信息及其向量
        
        Args:
            columns: 列信息实体与向量的元组列表
        """
        points = []
        for idx, (column_info, vector) in enumerate(columns):
            payload = {
                "column_id": column_info.id,
                "column_name": column_info.name,
                "table_id": column_info.table_id,
                "type": column_info.type,
                "role": column_info.role,
                "description": column_info.description,
                "alias": column_info.alias
            }
            points.append(PointStruct(id=idx, vector=vector, payload=payload))
        
        await self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True
        )

    async def search(self, embedding: list[float], score_threshold: float = 0.6, limit: int = 20) -> list[ColumnInfo]:
        """
        根据向量相似度搜索列信息
        
        Args:
            embedding: 查询向量
            score_threshold: 相似度阈值，默认为0.6
            limit: 返回结果数量限制，默认为20
        
        Returns:
            匹配的列信息实体列表
        """
        result = await self.client.query_points(
            collection_name=self.collection_name,
            query=embedding,
            score_threshold=score_threshold,
            limit=limit,
            with_payload=True
        )
        return [
            ColumnInfo(
                id=point.payload["column_id"],
                name=point.payload["column_name"],
                table_id=point.payload["table_id"],
                type=point.payload["type"],
                role=point.payload["role"],
                description=point.payload.get("description", ""),
                alias=point.payload.get("alias", []),
                examples=[]
            )
            for point in result.points
        ]

    async def delete_column(self, column_id: str) -> None:
        """
        删除单个列信息
        
        Args:
            column_id: 列信息ID
        """
        await self.client.delete(
            collection_name=self.collection_name,
            points_selector=[column_id]
        )

    async def clear_collection(self) -> None:
        """清空整个集合"""
        await self.client.delete_collection(collection_name=self.collection_name)