"""
额外上下文添加节点

为SQL生成提供额外的上下文信息，包括：
- 日期信息：当前日期、星期几、季度
- 数据库信息：数据库方言、版本等

这些信息有助于LLM生成更准确的SQL语句。
"""
from datetime import datetime

from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState, DateInfoState
from app.core.log import logger


async def add_extra_context(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    添加日期和数据库信息作为额外上下文

    Args:
        state: 当前状态
        runtime: 运行时上下文，包含数据仓库仓库

    Returns:
        更新后的状态，包含日期信息和数据库信息
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "添加额外上下文信息", "status": "running"})

    dw_mysql_repository = runtime.context["dw_mysql_repository"]

    try:
        # 获取当前日期信息
        today = datetime.today()
        date = today.strftime("%Y-%m-%d")
        weekday = today.strftime("%A")
        quarter = f"Q{(today.month - 1) // 3 + 1}"  # Q1-Q4

        date_info = DateInfoState(date=date, weekday=weekday, quarter=quarter)

        # 获取数据库信息（方言、版本等）
        db_info = await dw_mysql_repository.get_db_info()

        writer({"type": "progress", "step": "添加额外上下文信息", "status": "success"})
        logger.info(f"额外上下文信息：数据库信息-{db_info} 日期信息-{date_info}")
        return {
            "date_info": date_info,
            "db_info": db_info,
        }
    except Exception as e:
        writer({"type": "progress", "step": "添加额外上下文信息", "status": "error"})
        logger.error(f"添加上下文失败:{str(e)}")
        raise
