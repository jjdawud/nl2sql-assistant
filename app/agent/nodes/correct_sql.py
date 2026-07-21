"""
SQL校正节点

当SQL验证失败时，使用LLM根据错误信息校正SQL语句。

输入信息：
- 原始SQL（sql）
- 错误信息（error）
- 用户查询（query）
- 表信息（table_infos）
- 指标信息（metric_infos）
- 日期信息（date_info）
- 数据库信息（db_info）

输出：校正后的SQL语句
"""
import yaml
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.prompt.prompt_loader import load_prompt


async def correct_sql(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    使用LLM校正SQL语句

    Args:
        state: 当前状态，包含原始SQL、错误信息和上下文信息
        runtime: 运行时上下文

    Returns:
        更新后的状态，包含校正后的SQL语句
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "校正SQL", "status": "running"})

    sql = state["sql"]
    error = state["error"]

    query = state["query"]
    table_infos = state["table_infos"]
    metric_infos = state["metric_infos"]
    date_info = state["date_info"]
    db_info = state["db_info"]

    try:
        # 使用提示词模板构建SQL校正请求
        prompt = PromptTemplate(
            template=load_prompt("correct_sql"),
            input_variables=["query", "table_infos", "metric_infos", "date_info", "db_info", "sql", "error"]
        )
        output_parser = StrOutputParser()

        chain = prompt | llm | output_parser

        # 将错误信息和上下文信息传入LLM进行校正
        result = await chain.ainvoke({
            "query": query,
            "table_infos": yaml.dump(table_infos, allow_unicode=True, sort_keys=False),
            "metric_infos": yaml.dump(metric_infos, allow_unicode=True, sort_keys=False),
            "date_info": yaml.dump(date_info, allow_unicode=True, sort_keys=False),
            "db_info": yaml.dump(db_info, allow_unicode=True, sort_keys=False),
            "sql": sql,
            "error": error
        })

        writer({"type": "progress", "step": "校正SQL", "status": "success"})
        logger.info(f"校正后的SQL: {result}")
        return {"sql": result}
    except Exception as e:
        writer({"type": "progress", "step": "校正SQL", "status": "error"})
        logger.error(f"校正SQL失败:{str(e)}")
        raise
