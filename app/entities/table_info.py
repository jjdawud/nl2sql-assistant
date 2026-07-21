"""
表信息实体模块

定义表信息的数据结构，用于在应用层传递表元数据。
"""

from dataclasses import dataclass


@dataclass
class TableInfo:
    """
    表信息实体
    
    Attributes:
        id: 表唯一标识
        name: 表名称
        role: 表类型（如 fact 事实表、dim 维度表）
        description: 表描述信息
    """
    id: str
    name: str
    role: str
    description: str