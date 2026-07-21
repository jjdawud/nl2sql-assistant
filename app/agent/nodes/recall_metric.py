"""
指标信息召回节点

通过向量检索从Qdrant召回与查询相关的指标信息。

流程：
1. 使用LLM扩展关键词（增加同义词、近义词等）
2. 对每个关键词生成Embedding向量
3. 在Qdrant中进行向量相似性搜索
4. 去重并返回召回的指标信息
"""
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.entities.metric_info import MetricInfo
from app.prompt.prompt_loader import load_prompt


async def recall_metric(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    从向量数据库召回指标信息

    Args:
        state: 当前状态，包含用户查询和关键词
        runtime: 运行时上下文，包含embedding客户端和Qdrant仓库

    Returns:
        更新后的状态，包含召回的指标信息列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "召回指标", "status": "running"})

    query = state["query"]
    keywords = state["keywords"]

    embedding_client = runtime.context['embedding_client']
    metric_qdrant_repository = runtime.context['metric_qdrant_repository']

    try:
        # 使用LLM扩展关键词，增加同义词、近义词等
        prompt = PromptTemplate(
            template=load_prompt("extend_keywords_for_metric_recall"),
            input_variables=["query"]
        )
        output_parser = JsonOutputParser()

        chain = prompt | llm | output_parser
        extended_keywords = await chain.ainvoke({"query": query})

        # 使用字典去重
        retrieved_metrics_map: dict[str, MetricInfo] = {}

        keywords = list(set(keywords + extended_keywords))
        logger.info(f"召回指标信息扩展关键词：{keywords}")

        # 对每个关键词进行向量检索
        for keyword in keywords:
            embedding = await embedding_client.aembed_query(keyword)
            payloads: list[MetricInfo] = await metric_qdrant_repository.search(embedding)
            for payload in payloads:
                metric_id = payload.id
                if metric_id not in retrieved_metrics_map:
                    retrieved_metrics_map[metric_id] = payload

        retrieved_metrics = list(retrieved_metrics_map.values())

        writer({"type": "progress", "step": "召回指标", "status": "success"})
        logger.info(f"召回指标信息：{list(retrieved_metrics_map.keys())}")
        return {"retrieved_metrics": retrieved_metrics}
    except Exception as e:
        writer({"type": "progress", "step": "召回指标", "status": "error"})
        logger.error(f"召回指标信息失败: {str(e)}")
        raise
