"""
SQL生成节点

使用LLM根据用户查询和上下文信息生成SQL语句。

输入信息：
- 用户查询（query）
- 表信息（table_infos）
- 指标信息（metric_infos）
- 日期信息（date_info）
- 数据库信息（db_info）

输出：生成的SQL语句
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


async def generate_sql(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    使用LLM生成SQL语句

    Args:
        state: 当前状态，包含用户查询、表信息、指标信息、日期信息、数据库信息
        runtime: 运行时上下文

    Returns:
        更新后的状态，包含生成的SQL语句
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "生成SQL", "status": "running"})

    query = state["query"]
    table_infos = state["table_infos"]
    metric_infos = state["metric_infos"]
    date_info = state["date_info"]
    db_info = state["db_info"]

    try:
        # 使用提示词模板构建SQL生成请求
        prompt = PromptTemplate(
            template=load_prompt("generate_sql"),
            input_variables=["query", "table_infos", "metric_infos", "date_info", "db_info"]
        )
        output_parser = StrOutputParser()

        chain = prompt | llm | output_parser

        # 将上下文信息转换为YAML格式，便于LLM理解
        result = await chain.ainvoke({
            "query": query,
            "table_infos": yaml.dump(table_infos, allow_unicode=True, sort_keys=False),
            "metric_infos": yaml.dump(metric_infos, allow_unicode=True, sort_keys=False),
            "date_info": yaml.dump(date_info, allow_unicode=True, sort_keys=False),
            "db_info": yaml.dump(db_info, allow_unicode=True, sort_keys=False)
        })

        writer({"type": "progress", "step": "生成SQL", "status": "success"})
        writer({"type": "sql", "data": result})  # 发送SQL到前端
        logger.info(f"生成的SQL: {result}")
        return {"sql": result}
    except Exception as e:
        writer({"type": "progress", "step": "生成SQL", "status": "error"})
        logger.error(f"生成SQL失败: {str(e)}")
        raise
