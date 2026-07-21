"""
查询服务模块

提供自然语言查询的核心服务，负责：
1. 创建Agent上下文和初始状态
2. 启动Agent图的流式执行
3. 将执行结果转换为SSE格式输出

是API层和Agent层之间的桥梁。
"""
import json

from langchain_huggingface import HuggingFaceEndpointEmbeddings

from app.agent.context import DataAgentContext
from app.agent.graph import graph
from app.agent.state import DataAgentState
from app.clients.rerank_client_manager import RerankClientManager
from app.repositories.es.value_es_repository import ValueESRepository
from app.repositories.mysql.dw.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository


class QueryService:
    """
    查询服务类

    负责处理用户的自然语言查询，启动Agent图执行并返回流式结果。
    """

    def __init__(self,
                 embedding_client: HuggingFaceEndpointEmbeddings,
                 rerank_client: RerankClientManager,
                 column_qdrant_repository: ColumnQdrantRepository,
                 value_es_repository: ValueESRepository,
                 metric_qdrant_repository: MetricQdrantRepository,
                 meta_mysql_repository: MetaMySQLRepository,
                 dw_mysql_repository: DWMySQLRepository):
        """
        初始化查询服务

        Args:
            embedding_client: Embedding客户端
            rerank_client: Rerank客户端（重排序）
            column_qdrant_repository: 字段向量检索仓库
            value_es_repository: 字段取值全文检索仓库
            metric_qdrant_repository: 指标向量检索仓库
            meta_mysql_repository: 元数据库仓库
            dw_mysql_repository: 数据仓库仓库
        """
        self.embedding_client = embedding_client
        self.rerank_client = rerank_client
        self.column_qdrant_repository = column_qdrant_repository
        self.value_es_repository = value_es_repository
        self.metric_qdrant_repository = metric_qdrant_repository
        self.meta_mysql_repository = meta_mysql_repository
        self.dw_mysql_repository = dw_mysql_repository

    async def query(self, query: str):
        """
        执行自然语言查询

        创建Agent上下文和初始状态，启动Agent图的流式执行，
        将每个chunk转换为SSE格式的事件流输出。

        Args:
            query: 用户输入的自然语言查询文本

        Yields:
            SSE格式的事件字符串，包含执行进度、SQL语句和查询结果
        """
        # 创建Agent执行上下文，注入所有依赖资源
        context = DataAgentContext(
            embedding_client=self.embedding_client,
            rerank_client=self.rerank_client,
            column_qdrant_repository=self.column_qdrant_repository,
            value_es_repository=self.value_es_repository,
            metric_qdrant_repository=self.metric_qdrant_repository,
            meta_mysql_repository=self.meta_mysql_repository,
            dw_mysql_repository=self.dw_mysql_repository
        )
        # 创建初始状态，传入用户查询
        state = DataAgentState(query=query)

        try:
            # 使用custom模式启动Agent图的流式执行
            async for chunk in graph.astream(input=state, context=context, stream_mode="custom"):
                # 将chunk转换为SSE格式输出
                yield f"data: {json.dumps(chunk, ensure_ascii=False, default=str)}\n\n"
        except Exception as e:
            # 处理执行过程中的异常
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False, default=str)}\n\n"