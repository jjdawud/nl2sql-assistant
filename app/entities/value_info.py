"""
值信息实体模块

定义列值信息的数据结构，用于在应用层传递列值数据。
"""

from dataclasses import dataclass


@dataclass
class ValueInfo:
    """
    值信息实体
    
    Attributes:
        id: 值唯一标识
        value: 列值内容
        column_id: 所属列ID
    """
    id: str
    value: str
    column_id: str