"""
Agent图编排模块

定义DataAgent的完整执行流程，使用LangGraph构建状态机。

执行流程：
1. extract_keywords: 提取查询关键词
2. recall_column/recall_value/recall_metric: 并行召回字段、取值、指标信息
3. merge_retrieved_info: 合并所有召回信息
4. rerank: 使用Cross-Encoder对召回结果进行重排序
5. filter_table/filter_metric: 并行过滤表和指标信息
6. add_extra_context: 添加额外上下文（日期、数据库信息）
7. generate_sql: 生成SQL语句
8. validate_sql: 验证SQL语法
9. correct_sql: SQL校正（验证失败时执行）
10. execute_sql: 执行SQL查询

支持条件分支：SQL验证成功直接执行，失败则先校正再执行。
"""
from langgraph.constants import START, END
from langgraph.graph import StateGraph

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.agent.nodes.extract_keywords import extract_keywords
from app.agent.nodes.recall_column import recall_column
from app.agent.nodes.recall_value import recall_value
from app.agent.nodes.recall_metric import recall_metric
from app.agent.nodes.merge_retrieved_info import merge_retrieved_info
from app.agent.nodes.rerank import rerank
from app.agent.nodes.filter_table import filter_table
from app.agent.nodes.filter_metric import filter_metric
from app.agent.nodes.add_extra_context import add_extra_context
from app.agent.nodes.generate_sql import generate_sql
from app.agent.nodes.validate_sql import validate_sql
from app.agent.nodes.correct_sql import correct_sql
from app.agent.nodes.execute_sql import execute_sql

# 创建状态图构建器，定义状态和上下文类型
graph_builder = StateGraph(state_schema=DataAgentState, context_schema=DataAgentContext)

# 添加各个处理节点
graph_builder.add_node("extract_keywords", extract_keywords)       # 提取关键词
graph_builder.add_node("recall_column", recall_column)             # 召回字段信息
graph_builder.add_node("recall_value", recall_value)               # 召回字段取值
graph_builder.add_node("recall_metric", recall_metric)             # 召回指标信息
graph_builder.add_node("merge_retrieved_info", merge_retrieved_info) # 合并召回信息
graph_builder.add_node("rerank", rerank)                           # 重排序（新增）
graph_builder.add_node("filter_table", filter_table)               # 过滤表信息
graph_builder.add_node("filter_metric", filter_metric)             # 过滤指标信息
graph_builder.add_node("add_extra_context", add_extra_context)     # 添加额外上下文
graph_builder.add_node("generate_sql", generate_sql)               # 生成SQL
graph_builder.add_node("validate_sql", validate_sql)               # 验证SQL
graph_builder.add_node("correct_sql", correct_sql)                 # 校正SQL
graph_builder.add_node("execute_sql", execute_sql)                 # 执行SQL

# 定义图的执行流程

# 起始节点 -> 提取关键词
graph_builder.add_edge(START, "extract_keywords")

# 提取关键词 -> 并行召回字段、取值、指标信息
graph_builder.add_edge("extract_keywords", "recall_column")
graph_builder.add_edge("extract_keywords", "recall_value")
graph_builder.add_edge("extract_keywords", "recall_metric")

# 召回信息 -> 合并召回信息
graph_builder.add_edge("recall_column", "merge_retrieved_info")
graph_builder.add_edge("recall_value", "merge_retrieved_info")
graph_builder.add_edge("recall_metric", "merge_retrieved_info")

# 合并召回信息 -> 重排序 -> 并行过滤表和指标信息
graph_builder.add_edge("merge_retrieved_info", "rerank")
graph_builder.add_edge("rerank", "filter_table")
graph_builder.add_edge("rerank", "filter_metric")

# 过滤信息 -> 添加额外上下文
graph_builder.add_edge("filter_table", "add_extra_context")
graph_builder.add_edge("filter_metric", "add_extra_context")

# 添加上下文 -> 生成SQL -> 验证SQL
graph_builder.add_edge("add_extra_context", "generate_sql")
graph_builder.add_edge("generate_sql", "validate_sql")

# 条件分支：SQL验证成功直接执行，失败则先校正
graph_builder.add_conditional_edges(
    source="validate_sql",
    path=lambda state: "execute_sql" if state['error'] is None else "correct_sql",
    path_map={"execute_sql": "execute_sql", "correct_sql": "correct_sql"}
)

# SQL校正 -> 执行SQL -> 结束
graph_builder.add_edge("correct_sql", "execute_sql")
graph_builder.add_edge("execute_sql", END)

# 编译状态图，生成可执行的graph对象
graph = graph_builder.compile()
