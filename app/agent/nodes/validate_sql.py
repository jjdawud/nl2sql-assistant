"""
SQL验证节点

在执行SQL之前，先验证SQL语法是否正确。

验证方式：使用数据库的PREPARE语句或EXPLAIN语句检查SQL语法
- 验证成功：返回error=None，继续执行SQL
- 验证失败：返回error信息，进入SQL校正流程
"""
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.core.log import logger


async def validate_sql(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    验证SQL语法是否正确

    Args:
        state: 当前状态，包含生成的SQL语句
        runtime: 运行时上下文，包含数据仓库仓库

    Returns:
        更新后的状态，包含验证结果（error为None表示成功）
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "验证SQL", "status": "running"})

    dw_mysql_repository = runtime.context["dw_mysql_repository"]

    sql = state["sql"]

    try:
        # 使用数据库验证SQL语法
        await dw_mysql_repository.validate_sql(sql)
        writer({"type": "progress", "step": "验证SQL", "status": "success"})
        logger.info(f"SQL验证成功: {sql}")
        return {"error": None}
    except Exception as e:
        # SQL语法错误，记录错误信息
        writer({"type": "progress", "step": "验证SQL", "status": "error"})
        logger.error(f"SQL验证失败: {sql}")
        return {"error": str(e)}
