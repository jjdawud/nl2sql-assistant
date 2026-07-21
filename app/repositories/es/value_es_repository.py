"""
值信息 Elasticsearch 仓库模块

负责管理值信息在 Elasticsearch 中的存储、检索和删除操作，支持按关键词搜索列值。
"""

from elasticsearch import AsyncElasticsearch

from app.entities.value_info import ValueInfo


class ValueESRepository:
    """
    值信息 Elasticsearch 仓库类
    
    提供值信息的索引初始化、增删改查操作，用于支持列值的全文搜索。
    """
    
    def __init__(self, client: AsyncElasticsearch, index_name: str = "value_index"):
        """
        初始化值信息仓库
        
        Args:
            client: Elasticsearch 异步客户端实例
            index_name: 索引名称，默认为 "value_index"
        """
        self.client = client
        self.index_name = index_name

    async def init_index(self) -> None:
        """初始化值信息索引，如果不存在则创建"""
        if not await self.client.indices.exists(index=self.index_name):
            await self.client.indices.create(
                index=self.index_name,
                mappings={
                    "properties": {
                        "value": {"type": "text", "analyzer": "standard"},
                        "column_id": {"type": "keyword"},
                        "column_name": {"type": "keyword"}
                    }
                }
            )

    async def upsert_value(self, value_info: ValueInfo, column_name: str) -> None:
        """
        插入或更新单个值信息
        
        Args:
            value_info: 值信息实体
            column_name: 列名称
        """
        await self.client.index(
            index=self.index_name,
            id=value_info.id,
            document={
                "value": str(value_info.value),
                "column_id": value_info.column_id,
                "column_name": column_name
            }
        )

    async def upsert_values(self, values: list[tuple[ValueInfo, str]]) -> None:
        """
        批量插入或更新值信息
        
        Args:
            values: 值信息和列名称的元组列表
        """
        for value_info, column_name in values:
            await self.client.index(
                index=self.index_name,
                id=value_info.id,
                document={
                    "value": str(value_info.value),
                    "column_id": value_info.column_id,
                    "column_name": column_name
                }
            )

    async def search(self, query: str, column_id: str | None = None, limit: int = 10) -> list[ValueInfo]:
        """
        搜索值信息
        
        Args:
            query: 搜索关键词
            column_id: 列ID过滤条件（可选）
            limit: 返回结果数量限制，默认为10
        
        Returns:
            值信息实体列表
        """
        body = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"value": query}}
                    ]
                }
            },
            "size": limit
        }
        
        if column_id:
            body["query"]["bool"]["filter"] = [
                {"term": {"column_id": column_id}}
            ]
        
        result = await self.client.search(index=self.index_name, body=body)
        return [
            ValueInfo(
                id=hit["_id"],
                value=hit["_source"]["value"],
                column_id=hit["_source"]["column_id"]
            )
            for hit in result["hits"]["hits"]
        ]

    async def delete_value(self, value_id: str) -> None:
        """
        删除单个值信息
        
        Args:
            value_id: 值信息ID
        """
        await self.client.delete(index=self.index_name, id=value_id)

    async def delete_by_column_id(self, column_id: str) -> None:
        """
        根据列ID删除所有相关值信息
        
        Args:
            column_id: 列ID
        """
        await self.client.delete_by_query(
            index=self.index_name,
            body={"query": {"term": {"column_id": column_id}}}
        )

    async def clear_index(self) -> None:
        """清空整个索引"""
        await self.client.indices.delete(index=self.index_name, ignore=[404])