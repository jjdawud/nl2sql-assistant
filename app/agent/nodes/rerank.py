"""
Rerank重排序节点

使用Cross-Encoder模型对召回的表信息和指标信息进行重排序，提升与查询的相关性。

重排序流程：
1. 将表信息转换为文本描述（表名+描述+字段信息）
2. 使用Cross-Encoder计算每个表与查询的相关性分数
3. 按分数降序排列表信息
4. 将指标信息转换为文本描述（名称+描述+关联字段）
5. 使用Cross-Encoder计算每个指标与查询的相关性分数
6. 按分数降序排列指标信息

这样可以过滤掉低相关性的信息，减少后续LLM处理的数据量，提高SQL生成准确性。
"""
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.core.log import logger


async def rerank(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    对召回的表信息和指标信息进行重排序

    Args:
        state: 当前状态，包含用户查询、表信息列表、指标信息列表
        runtime: 运行时上下文，包含rerank客户端

    Returns:
        更新后的状态，包含重排序后的表信息和指标信息列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "重排序", "status": "running"})

    query = state["query"]
    table_infos = state["table_infos"]
    metric_infos = state["metric_infos"]

    rerank_client = runtime.context["rerank_client"]

    try:
        # 对表信息进行重排序
        if table_infos:
            # 将表信息转换为文本描述
            table_texts = [
                f"表名: {table['name']}, 角色: {table['role']}, 描述: {table['description']}, "
                f"字段: {', '.join([col['name'] + '(' + col['description'] + ')' for col in table['columns']])}"
                for table in table_infos
            ]
            
            # 使用Cross-Encoder进行重排序
            ranked_tables = rerank_client.rerank(query, table_texts, top_k=len(table_infos))
            
            # 根据重排序结果重新排列表信息
            table_infos = [table_infos[idx] for idx, _ in ranked_tables]

        # 对指标信息进行重排序
        if metric_infos:
            # 将指标信息转换为文本描述
            metric_texts = [
                f"指标名: {metric['name']}, 描述: {metric['description']}, "
                f"关联字段: {', '.join(metric['relevant_columns'])}, 别名: {', '.join(metric['alias'])}"
                for metric in metric_infos
            ]
            
            # 使用Cross-Encoder进行重排序
            ranked_metrics = rerank_client.rerank(query, metric_texts, top_k=len(metric_infos))
            
            # 根据重排序结果重新排列指标信息
            metric_infos = [metric_infos[idx] for idx, _ in ranked_metrics]

        writer({"type": "progress", "step": "重排序", "status": "success"})
        logger.info(f"重排序完成: 表-{[t['name'] for t in table_infos]}, 指标-{[m['name'] for m in metric_infos]}")

        return {"table_infos": table_infos, "metric_infos": metric_infos}
    except Exception as e:
        writer({"type": "progress", "step": "重排序", "status": "error"})
        logger.error(f"重排序失败: {str(e)}")
        raise