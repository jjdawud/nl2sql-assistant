"""
SQL执行节点

在数据仓库中执行SQL语句，并返回查询结果。

执行流程：
1. 从状态中获取SQL语句
2. 使用数据仓库仓库执行SQL
3. 将结果发送到前端
"""
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.core.log import logger


async def execute_sql(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    在数据仓库中执行SQL语句

    Args:
        state: 当前状态，包含SQL语句
        runtime: 运行时上下文，包含数据仓库仓库

    Returns:
        查询结果（通过writer发送到前端）
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "执行SQL", "status": "running"})

    sql = state["sql"]

    dw_mysql_repository = runtime.context["dw_mysql_repository"]

    try:
        # 在数据仓库中执行SQL
        result = await dw_mysql_repository.execute_sql(sql)

        writer({"type": "progress", "step": "执行SQL", "status": "success"})
        writer({"type": "result", "data": result})  # 发送结果到前端
        logger.info(f"执行SQL结果: {result}")

    except Exception as e:
        writer({"type": "progress", "step": "执行SQL", "status": "error"})
        logger.error(f"执行SQL失败:{str(e)}")
        raise
