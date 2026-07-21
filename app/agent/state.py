"""
Agent状态模块

定义DataAgent图执行过程中的状态数据结构，包括：
- 查询输入
- 召回的信息（字段、取值、指标）
- 处理后的表和指标信息
- 生成的SQL语句
- 执行结果和错误信息

状态在各个节点之间流转，每个节点读取输入状态并更新输出状态。
"""
from typing import TypedDict

from app.entities.column_info import ColumnInfo
from app.entities.metric_info import MetricInfo
from app.entities.value_info import ValueInfo


class ColumnInfoState(TypedDict):
    """字段信息状态（用于传递给LLM）"""
    name: str              # 字段名称
    type: str              # 字段类型
    role: str              # 字段角色（如 dimension/fact）
    examples: list         # 字段取值示例
    description: str       # 字段描述
    alias: list[str]       # 字段别名列表


class TableInfoState(TypedDict):
    """表信息状态（用于传递给LLM）"""
    name: str                      # 表名称
    role: str                      # 表角色（如 fact/dimension）
    description: str               # 表描述
    columns: list[ColumnInfoState] # 字段信息列表


class MetricInfoState(TypedDict):
    """指标信息状态（用于传递给LLM）"""
    name: str              # 指标名称
    description: str       # 指标描述
    relevant_columns: list[str]  # 关联字段ID列表
    alias: list[str]       # 指标别名列表


class DateInfoState(TypedDict):
    """日期信息状态"""
    date: str              # 当前日期
    weekday: str           # 星期几
    quarter: str           # 季度


class DBInfoState(TypedDict):
    """数据库信息状态"""
    dialect: str           # 数据库方言（如 mysql）
    version: str           # 数据库版本


class DataAgentState(TypedDict):
    """
    DataAgent图的全局状态

    这是Agent执行过程中各个节点共享的状态，包含查询处理的完整生命周期数据：
    
    查询输入阶段：
    - query: 用户输入的自然语言查询
    - keywords: 从查询中提取的关键词
    
    信息召回阶段：
    - retrieved_columns: 从向量库召回的字段信息
    - retrieved_values: 从ES召回的字段取值信息
    - retrieved_metrics: 从向量库召回的指标信息
    
    信息处理阶段：
    - table_infos: 整理后的表信息列表
    - metric_infos: 整理后的指标信息列表
    - date_info: 日期相关信息
    - db_info: 数据库相关信息
    
    SQL生成阶段：
    - sql: 生成的SQL语句
    
    验证和执行阶段：
    - error: SQL验证错误信息
    """
    query: str
    keywords: list[str]

    retrieved_columns: list[ColumnInfo]
    retrieved_values: list[ValueInfo]
    retrieved_metrics: list[MetricInfo]

    table_infos: list[TableInfoState]
    metric_infos: list[MetricInfoState]

    date_info: DateInfoState
    db_info: DBInfoState

    sql: str

    error: str
