import asyncio
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from app.conf.app_config import QdrantConfig, app_config


class QdrantClientManager:
    """
    Qdrant异步客户端管理器
    封装Qdrant连接的初始化、获取、关闭逻辑，统一管理配置
    """

    def __init__(self, config: QdrantConfig):
        self.client: AsyncQdrantClient | None = None
        self.config: QdrantConfig = config

    def _get_url(self) -> str:
        """拼接Qdrant服务HTTP地址"""
        return f"http://{self.config.host}:{self.config.port}"

    def init(self) -> None:
        """初始化异步客户端实例（实例化本身是同步的，无需async）"""
        self.client = AsyncQdrantClient(url=self._get_url())

    # ========== 修改点1：close方法改为异步 ==========
    async def close(self) -> None:
        """异步关闭客户端连接，释放资源"""
        if self.client is not None:
            # ========== 修改点2：异步方法必须加await才会真正执行 ==========
            await self.client.close()
            self.client = None


# 全局单例
qdrant_client_manager = QdrantClientManager(app_config.qdrant)

if __name__ == '__main__':
    qdrant_client_manager.init()
    client = qdrant_client_manager.client

    async def test():
        # 1. 创建集合
        await client.create_collection(
            collection_name="test_collection_async",
            vectors_config=VectorParams(size=4, distance=Distance.COSINE),
        )

        # 2. 写入数据
        await client.upsert(
            collection_name="test_collection_async",
            wait=True,
            points=[
                PointStruct(id=1, vector=[0.04, 0.61, 0.34, 0.43], payload={"city": "Berlin"}),
                PointStruct(id=2, vector=[0.45, 0.69, 0.34, 0.37], payload={"city": "London"}),
                PointStruct(id=3, vector=[0.67, 0.31, 0.37, 0.83], payload={"city": "Moscow"}),
                PointStruct(id=4, vector=[0.84, 0.91, 0.84, 0.43], payload={"city": "New York"}),
                PointStruct(id=5, vector=[0.02, 0.64, 0.93, 0.93], payload={"city": "Beijing"}),
                PointStruct(id=6, vector=[0.58, 0.45, 0.17, 0.16], payload={"city": "Mumbai"}),
            ]
        )

        # 3. 向量查询
        search_result = await client.query_points(
            collection_name="test_collection_async",
            query=[0.1, 0.34, 0.31, 0.74],
            with_payload=False,
            limit=3
        )

        print("查询结果：")
        print(search_result.points)

        # ========== 修改点3：调用异步close方法必须加await ==========
        await qdrant_client_manager.close()

    asyncio.run(test())