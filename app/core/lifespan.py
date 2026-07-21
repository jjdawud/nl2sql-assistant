"""
应用生命周期管理模块

负责管理应用启动和关闭时的资源初始化与清理工作，包括：
- 启动时：初始化所有客户端连接（Embedding、Qdrant、ES、MySQL、Rerank）
- 关闭时：关闭所有客户端连接，释放资源
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import meta_mysql_client_manager, dw_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.clients.rerank_client_manager import rerank_client_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI应用生命周期管理函数

    应用启动时执行 yield 之前的代码，关闭时执行 yield 之后的代码
    """
    # 应用启动时初始化所有客户端连接
    embedding_client_manager.init()
    qdrant_client_manager.init()
    es_client_manager.init()
    meta_mysql_client_manager.init()
    dw_mysql_client_manager.init()
    rerank_client_manager.init()

    yield  # 应用运行期间

    # 应用关闭时清理所有客户端连接
    await qdrant_client_manager.close()
    await es_client_manager.close()
    await meta_mysql_client_manager.close()
    await dw_mysql_client_manager.close()