"""
表信息过滤节点

使用LLM分析用户查询，从召回的表信息中筛选出与查询相关的表和字段。

过滤逻辑：
1. 将表信息传入LLM，让LLM判断哪些表和字段与查询相关
2. 删除不相关的表
3. 删除表中不相关的字段
4. 返回过滤后的表信息
"""
import yaml
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.prompt.prompt_loader import load_prompt


async def filter_table(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    过滤与查询相关的表和字段

    Args:
        state: 当前状态，包含用户查询和表信息列表
        runtime: 运行时上下文

    Returns:
        更新后的状态，包含过滤后的表信息列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "过滤表格", "status": "running"})

    query = state["query"]
    table_infos = state["table_infos"]

    try:
        # 使用LLM分析查询，确定需要哪些表和字段
        prompt = PromptTemplate(
            template=load_prompt("filter_table_info"),
            input_variables=["query", "table_infos"]
        )
        output_parser = JsonOutputParser()

        chain = prompt | llm | output_parser

        result = await chain.ainvoke(
            {"query": query, "table_infos": yaml.dump(table_infos, allow_unicode=True, sort_keys=False)}
        )

        # 根据LLM返回的结果过滤表信息
        # 使用切片拷贝避免迭代时修改列表导致的问题
        for table_info in table_infos[:]:
            if table_info["name"] not in result:
                # 删除不相关的表
                table_infos.remove(table_info)
            else:
                # 获取该表需要保留的字段列表
                selected_columns = result[table_info["name"]]
                # 删除表中不相关的字段
                for column_info in table_info["columns"][:]:
                    if column_info["name"] not in selected_columns:
                        table_info["columns"].remove(column_info)

        writer({"type": "progress", "step": "过滤表格", "status": "success"})
        logger.info(f"过滤后的表信息: {[table_info['name'] for table_info in table_infos]}")
        return {"table_infos": table_infos}
    except Exception as e:
        writer({"type": "progress", "step": "过滤表格", "status": "error"})
        logger.error(f"过滤表失败:{str(e)}")
        raise
