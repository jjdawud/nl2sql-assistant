import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from app.agent.context import DataAgentContext
from app.agent.graph import graph
from app.agent.state import DataAgentState
from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import meta_mysql_client_manager, dw_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.repositories.es.value_es_repository import ValueESRepository
from app.repositories.mysql.dw.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository


async def test_graph():
    print("=== 初始化客户端 ===")
    
    embedding_client_manager.init()
    qdrant_client_manager.init()
    es_client_manager.init()
    meta_mysql_client_manager.init()
    dw_mysql_client_manager.init()
    
    print("客户端初始化完成")
    
    async with meta_mysql_client_manager.session_factory() as meta_session, \
               dw_mysql_client_manager.session_factory() as dw_session:
        
        meta_mysql_repository = MetaMySQLRepository(meta_session)
        dw_mysql_repository = DWMySQLRepository(dw_session)
        column_qdrant_repository = ColumnQdrantRepository(qdrant_client_manager.client)
        value_es_repository = ValueESRepository(es_client_manager.client)
        metric_qdrant_repository = MetricQdrantRepository(qdrant_client_manager.client)

        context = DataAgentContext(
            embedding_client=embedding_client_manager,
            column_qdrant_repository=column_qdrant_repository,
            value_es_repository=value_es_repository,
            metric_qdrant_repository=metric_qdrant_repository,
            meta_mysql_repository=meta_mysql_repository,
            dw_mysql_repository=dw_mysql_repository
        )
        
        state = DataAgentState(query="统计各地区的销售总额")
        
        print("\n=== 开始执行Graph ===")
        
        async for chunk in graph.astream(input=state, context=context, stream_mode="values"):
            if isinstance(chunk, dict):
                for key, value in chunk.items():
                    if key in ["keywords", "retrieved_columns", "retrieved_values", "retrieved_metrics", 
                               "table_infos", "metric_infos", "date_info", "db_info", "sql", "error", "result"]:
                        print(f"[{key}]")
                        if isinstance(value, list):
                            print(f"  数量: {len(value)}")
                            if len(value) > 0 and isinstance(value[0], dict):
                                print(f"  示例: {value[:2]}")
                            else:
                                print(f"  内容: {value[:10]}")
                        elif isinstance(value, dict):
                            print(f"  内容: {value}")
                        else:
                            print(f"  内容: {str(value)[:200]}")
                    print()
        
        print("\n=== Graph执行完成 ===")
    
    await qdrant_client_manager.close()
    await es_client_manager.close()
    await meta_mysql_client_manager.close()
    await dw_mysql_client_manager.close()
    
    print("资源释放完成")


if __name__ == '__main__':
    asyncio.run(test_graph())
