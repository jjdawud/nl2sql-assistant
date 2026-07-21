"""
字段信息召回节点

通过向量检索从Qdrant召回与查询相关的字段信息。

流程：
1. 使用LLM扩展关键词（增加同义词、近义词等）
2. 对每个关键词生成Embedding向量
3. 在Qdrant中进行向量相似性搜索
4. 去重并返回召回的字段信息
"""
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.entities.column_info import ColumnInfo
from app.prompt.prompt_loader import load_prompt


async def recall_column(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    从向量数据库召回字段信息

    Args:
        state: 当前状态，包含用户查询和关键词
        runtime: 运行时上下文，包含embedding客户端和Qdrant仓库

    Returns:
        更新后的状态，包含召回的字段信息列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "召回字段", "status": "running"})

    query = state["query"]
    keywords = state["keywords"]

    embedding_client = runtime.context["embedding_client"]
    column_qdrant_repository = runtime.context["column_qdrant_repository"]

    try:
        # 使用LLM扩展关键词，增加同义词、近义词等，提高召回率
        prompt = PromptTemplate(
            template=load_prompt("extend_keywords_for_column_recall"),
            input_variables=["query"],
        )
        output_parser = JsonOutputParser()

        chain = prompt | llm | output_parser
        extended_keywords = await chain.ainvoke({"query": query})

        # 合并原始关键词和扩展关键词，去重
        keywords = list(set(keywords + extended_keywords))
        logger.info(f"召回字段信息扩展关键词：{keywords}")

        # 使用字典去重，确保每个字段只保留一条记录
        retrieved_columns_map: dict[str, ColumnInfo] = {}

        # 对每个关键词进行向量检索
        for keyword in keywords:
            # 生成关键词的Embedding向量
            embedding = await embedding_client.aembed_query(keyword)
            # 在Qdrant中搜索相似的字段信息
            payloads: list[ColumnInfo] = await column_qdrant_repository.search(embedding)
            for payload in payloads:
                column_id = payload.id
                if column_id not in retrieved_columns_map:
                    retrieved_columns_map[column_id] = payload

        retrieved_columns = list(retrieved_columns_map.values())

        writer({"type": "progress", "step": "召回字段", "status": "success"})
        logger.info(f"召回字段信息：{list(retrieved_columns_map.keys())}")
        return {"retrieved_columns": retrieved_columns}
    except Exception as e:
        writer({"type": "progress", "step": "召回字段", "status": "error"})
        logger.error(f"召回字段信息失败: {str(e)}")
        raise
