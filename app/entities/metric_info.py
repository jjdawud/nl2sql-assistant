"""
指标信息实体模块

定义指标信息的数据结构，用于在应用层传递指标元数据。
"""

from dataclasses import dataclass


@dataclass
class MetricInfo:
    """
    指标信息实体
    
    Attributes:
        id: 指标唯一标识
        name: 指标名称
        description: 指标描述信息
        relevant_columns: 关联列ID列表
        alias: 指标别名列表
    """
    id: str
    name: str
    description: str
    relevant_columns: list[str]
    alias: list[str]