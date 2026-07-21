"""
字段取值召回节点

通过全文检索从Elasticsearch召回与查询相关的字段取值信息。

流程：
1. 使用LLM扩展关键词
2. 在ES中进行全文搜索
3. 去重并返回召回的字段取值信息
"""
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.entities.value_info import ValueInfo
from app.prompt.prompt_loader import load_prompt


async def recall_value(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    从ES召回字段取值信息

    Args:
        state: 当前状态，包含用户查询和关键词
        runtime: 运行时上下文，包含ES仓库

    Returns:
        更新后的状态，包含召回的字段取值信息列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "召回字段取值", "status": "running"})

    query = state["query"]
    keywords = state["keywords"]

    value_es_repository = runtime.context["value_es_repository"]

    try:
        # 使用LLM扩展关键词，增加同义词、近义词等
        prompt = PromptTemplate(
            template=load_prompt("extend_keywords_for_value_recall"),
            input_variables=["query"]
        )
        output_parser = JsonOutputParser()

        chain = prompt | llm | output_parser
        extended_keywords = await chain.ainvoke({"query": query})

        # 使用字典去重
        values_map: dict[str, ValueInfo] = {}
        keywords = list(set(keywords + extended_keywords))
        logger.info(f"召回字段取值扩展关键词：{keywords}")

        # 在ES中进行全文搜索
        for keyword in keywords:
            values: list[ValueInfo] = await value_es_repository.search(keyword)
            for value in values:
                value_id = value.id
                if value_id not in values_map:
                    values_map[value_id] = value

        retrieved_values = list(values_map.values())

        writer({"type": "progress", "step": "召回字段取值", "status": "success"})
        logger.info(f"召回字段取值：{list(values_map.keys())}")

        return {'retrieved_values': retrieved_values}
    except Exception as e:
        writer({"type": "progress", "step": "召回字段取值", "status": "error"})
        logger.error(f"召回字段取值失败: {str(e)}")
        raise
