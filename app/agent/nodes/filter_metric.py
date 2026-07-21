"""
指标信息过滤节点

使用LLM分析用户查询，从召回的指标信息中筛选出与查询相关的指标。

过滤逻辑：
1. 将指标信息传入LLM，让LLM判断哪些指标与查询相关
2. 删除不相关的指标
3. 返回过滤后的指标信息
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


async def filter_metric(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    过滤与查询相关的指标

    Args:
        state: 当前状态，包含用户查询和指标信息列表
        runtime: 运行时上下文

    Returns:
        更新后的状态，包含过滤后的指标信息列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "过滤指标", "status": "running"})

    query = state["query"]
    metric_infos = state["metric_infos"]

    try:
        # 使用LLM分析查询，确定需要哪些指标
        prompt = PromptTemplate(
            template=load_prompt("filter_metric_info"),
            input_variables=["query", "metric_infos"]
        )
        output_parser = JsonOutputParser()

        chain = prompt | llm | output_parser

        result = await chain.ainvoke(
            {"query": query, "metric_infos": yaml.dump(metric_infos, allow_unicode=True, sort_keys=False)}
        )

        # 根据LLM返回的结果过滤指标信息
        # 使用切片拷贝避免迭代时修改列表导致的问题
        for metric_info in metric_infos[:]:
            if metric_info["name"] not in result:
                metric_infos.remove(metric_info)

        writer({"type": "progress", "step": "过滤指标", "status": "success"})
        logger.info(f"过滤后的指标: {[metric_info['name'] for metric_info in metric_infos]}")
        return {"metric_infos": metric_infos}
    except Exception as e:
        writer({"type": "progress", "step": "过滤指标", "status": "error"})
        logger.error(f"过滤指标失败:{str(e)}")
        raise
