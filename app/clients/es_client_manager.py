# 导入Elasticsearch配置类
from app.conf.app_config import ESConfig, app_config
# 修正：原代码拼写错误 AysncElasticsearch → AsyncElasticsearch
from elasticsearch import AsyncElasticsearch


class ESClientManager:
    """
    Elasticsearch异步客户端管理器
    封装ES连接的初始化、关闭逻辑，统一管理配置，提供异步读写能力
    """

    def __init__(self, config: ESConfig):
        """
        初始化管理器
        :param config: ES配置对象，包含地址、端口、索引名等信息
        """
        # 客户端实例，初始为None，调用init后才创建连接
        self.client: AsyncElasticsearch | None = None
        # 修正：参数名大写不规范，统一为小写config
        self.config: ESConfig = config

    def _get_url(self) -> str:
        """
        私有方法：拼接ES服务的完整HTTP地址
        :return: 服务访问URL
        """
        return f"http://{self.config.host}:{self.config.port}"

    def init(self) -> None:
        """初始化ES异步客户端连接"""
        # 修正1：拼写错误 AysncElasticsearch → AsyncElasticsearch
        # 修正2：参数名错误 host → hosts，ES客户端接收hosts列表参数
        self.client = AsyncElasticsearch(hosts=[self._get_url()])

    async def close(self) -> None:
        """异步关闭ES客户端连接，释放资源"""
        # 增加判空逻辑，避免未初始化就调用close导致报错
        if self.client is not None:
            await self.client.close()
            self.client = None


# 创建全局单例的ES管理器实例，项目中其他地方直接导入使用
# 注意：确保app_config中存在es配置项
es_client_manager = ESClientManager(app_config.es)

if __name__ == '__main__':
    import asyncio

    # 初始化连接
    es_client_manager.init()
    client = es_client_manager.client

    async def test():
        # ===================== 测试1：创建索引 =====================
        index_name = "test_cities"
        # 先判断索引是否存在，不存在则创建
        if not await client.indices.exists(index=index_name):
            await client.indices.create(
                index=index_name,
                mappings={
                    "properties": {
                        "city": {"type": "text"},
                        "country": {"type": "keyword"},
                        "population": {"type": "integer"}
                    }
                }
            )
            print(f"索引 {index_name} 创建成功")
        else:
            print(f"索引 {index_name} 已存在")

        # ===================== 测试2：批量写入文档 =====================
        cities = [
            {"city": "北京", "country": "中国", "population": 21540000},
            {"city": "上海", "country": "中国", "population": 24870000},
            {"city": "纽约", "country": "美国", "population": 8400000},
            {"city": "伦敦", "country": "英国", "population": 9000000},
        ]

        # 批量写入
        for idx, city_data in enumerate(cities):
            await client.index(
                index=index_name,
                id=idx + 1,
                document=city_data
            )
        print(f"成功写入 {len(cities)} 条文档")

        # ===================== 测试3：查询数据 =====================
        # 查询国家为中国的城市
        search_result = await client.search(
            index=index_name,
            query={
                "match": {
                    "country": "中国"
                }
            }
        )

        print("\n查询结果（国家=中国）：")
        for hit in search_result["hits"]["hits"]:
            print(f"ID: {hit['_id']}, 内容: {hit['_source']}")

        # ===================== 测试结束，关闭连接 =====================
        await es_client_manager.close()
        print("\nES连接已关闭")

    asyncio.run(test())