"""
元知识构建脚本

用于从配置文件构建完整的知识库，包括：
1. 初始化元数据库表（清空并重建）
2. 初始化Qdrant向量集合（列信息和指标信息）
3. 初始化Elasticsearch索引（字段取值）
4. 调用元知识服务构建完整知识库

使用方式：
    python app/scripts/build_meta_knowledge.py -c config/meta_config.yaml
"""

import sys
import argparse
import asyncio
from pathlib import Path
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).parents[2]))

from app.clients.mysql_client_manager import dw_mysql_client_manager, meta_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.embedding_client_manager import embedding_client_manager

from app.repositories.mysql.dw.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository
from app.repositories.es.value_es_repository import ValueESRepository

from app.services.meta_knowledge_service import MetaKnowledgeService


async def build(config_path: Path):
    """
    执行元知识构建流程
    
    Args:
        config_path: 元数据配置文件路径
    """
    # 初始化所有客户端管理器
    meta_mysql_client_manager.init()
    dw_mysql_client_manager.init()
    qdrant_client_manager.init()
    es_client_manager.init()
    embedding_client_manager.init()

    # 清空元数据库表（为重新构建做准备）
    async with meta_mysql_client_manager.session_factory() as session:
        await session.execute(text("TRUNCATE TABLE column_metadata"))
        await session.execute(text("TRUNCATE TABLE table_metadata"))
        await session.execute(text("TRUNCATE TABLE metric_metadata"))
        await session.commit()
    print("Meta database tables truncated")

    # 创建仓库实例
    column_qdrant_repo = ColumnQdrantRepository(qdrant_client_manager.client)
    metric_qdrant_repo = MetricQdrantRepository(qdrant_client_manager.client)
    value_es_repo = ValueESRepository(es_client_manager.client)

    # 初始化Qdrant集合（如果不存在）
    try:
        await column_qdrant_repo.init_collection()
        print("Column Qdrant collection initialized")
    except Exception as e:
        print(f"Column Qdrant collection already exists or error: {e}")

    try:
        await metric_qdrant_repo.init_collection()
        print("Metric Qdrant collection initialized")
    except Exception as e:
        print(f"Metric Qdrant collection already exists or error: {e}")

    # 初始化Elasticsearch索引（如果不存在）
    try:
        await value_es_repo.init_index()
        print("Value ES index initialized")
    except Exception as e:
        print(f"Value ES index already exists or error: {e}")

    # 创建会话并调用元知识服务构建知识库
    async with meta_mysql_client_manager.session_factory() as meta_session, \
               dw_mysql_client_manager.session_factory() as dw_session:

        meta_mysql_repository = MetaMySQLRepository(meta_session)
        dw_mysql_repository = DWMySQLRepository(dw_session)

        meta_knowledge_service = MetaKnowledgeService(
            meta_mysql_repository=meta_mysql_repository,
            dw_mysql_repository=dw_mysql_repository,
            column_qdrant_repository=column_qdrant_repo,
            metric_qdrant_repository=metric_qdrant_repo,
            value_es_repository=value_es_repo,
            embedding_client=embedding_client_manager
        )

        await meta_knowledge_service.build(config_path)

    # 关闭所有客户端连接
    await meta_mysql_client_manager.close()
    await dw_mysql_client_manager.close()
    await qdrant_client_manager.close()
    await es_client_manager.close()
    await embedding_client_manager.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Build meta knowledge')
    parser.add_argument('-c', '--conf', required=True, help='Config file path')
    args = parser.parse_args()
    config_path = args.conf
    asyncio.run(build(Path(config_path)))