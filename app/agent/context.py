"""
Agent上下文模块

定义DataAgent执行过程中需要的上下文数据，包括各种客户端和仓库实例。
这些资源在Agent图执行期间通过Runtime上下文传递给各个节点。
"""
from typing import TypedDict

from app.clients.embedding_client_manager import EmbeddingClientManager
from app.clients.rerank_client_manager import RerankClientManager
from app.repositories.es.value_es_repository import ValueESRepository
from app.repositories.mysql.dw.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository


class DataAgentContext(TypedDict):
    """
    DataAgent上下文类型

    包含Agent执行所需的所有依赖资源：
    - embedding_client: Embedding客户端，用于生成文本向量
    - rerank_client: Rerank客户端，用于对召回结果重排序
    - column_qdrant_repository: 字段向量检索仓库
    - value_es_repository: 字段取值全文检索仓库
    - metric_qdrant_repository: 指标向量检索仓库
    - meta_mysql_repository: 元数据库仓库，存储数据表和字段信息
    - dw_mysql_repository: 数据仓库仓库，存储业务数据
    """
    embedding_client: EmbeddingClientManager
    rerank_client: RerankClientManager
    column_qdrant_repository: ColumnQdrantRepository
    value_es_repository: ValueESRepository
    metric_qdrant_repository: MetricQdrantRepository
    meta_mysql_repository: MetaMySQLRepository
    dw_mysql_repository: DWMySQLRepository
