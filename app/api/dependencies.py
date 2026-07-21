"""
依赖注入模块

定义FastAPI的依赖注入函数，用于管理服务的生命周期和依赖关系。

依赖链：
- get_query_service -> 各个repository -> 各个session/client
- 每个请求都会创建新的数据库session
- 客户端连接（embedding、qdrant、es、rerank）是全局共享的
"""
from fastapi import Depends
from langchain_huggingface import HuggingFaceEndpointEmbeddings
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import meta_mysql_client_manager, dw_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.clients.rerank_client_manager import rerank_client_manager, RerankClientManager
from app.repositories.es.value_es_repository import ValueESRepository
from app.repositories.mysql.dw.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository
from app.services.query_service import QueryService


async def get_meta_session():
    """获取元数据库的AsyncSession"""
    async with meta_mysql_client_manager.session_factory() as session:
        yield session


async def get_dw_session():
    """获取数据仓库的AsyncSession"""
    async with dw_mysql_client_manager.session_factory() as session:
        yield session


async def get_embedding_client():
    """获取Embedding客户端"""
    return embedding_client_manager.client


async def get_rerank_client():
    """获取Rerank客户端"""
    return rerank_client_manager


async def get_column_qdrant_repository():
    """获取字段向量检索仓库"""
    return ColumnQdrantRepository(qdrant_client_manager.client)


async def get_value_es_repository():
    """获取字段取值全文检索仓库"""
    return ValueESRepository(es_client_manager.client)


async def get_metric_qdrant_repository():
    """获取指标向量检索仓库"""
    return MetricQdrantRepository(qdrant_client_manager.client)


async def get_meta_mysql_repository(session: AsyncSession = Depends(get_meta_session)):
    """获取元数据库仓库"""
    return MetaMySQLRepository(session)


async def get_dw_mysql_repository(session: AsyncSession = Depends(get_dw_session)):
    """获取数据仓库仓库"""
    return DWMySQLRepository(session)


async def get_query_service(
        embedding_client: HuggingFaceEndpointEmbeddings = Depends(get_embedding_client),
        rerank_client: RerankClientManager = Depends(get_rerank_client),
        column_qdrant_repository: ColumnQdrantRepository = Depends(get_column_qdrant_repository),
        value_es_repository: ValueESRepository = Depends(get_value_es_repository),
        metric_qdrant_repository: MetricQdrantRepository = Depends(get_metric_qdrant_repository),
        meta_mysql_repository: MetaMySQLRepository = Depends(get_meta_mysql_repository),
        dw_mysql_repository: DWMySQLRepository = Depends(get_dw_mysql_repository)
) -> QueryService:
    """
    获取查询服务实例

    使用FastAPI依赖注入自动组装所有依赖项，创建完整的QueryService实例。
    """
    return QueryService(
        embedding_client=embedding_client,
        rerank_client=rerank_client,
        column_qdrant_repository=column_qdrant_repository,
        value_es_repository=value_es_repository,
        metric_qdrant_repository=metric_qdrant_repository,
        meta_mysql_repository=meta_mysql_repository,
        dw_mysql_repository=dw_mysql_repository
    )