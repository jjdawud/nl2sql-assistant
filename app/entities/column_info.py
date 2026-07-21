"""
列信息实体模块

定义列信息的数据结构，用于在应用层传递列元数据。
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class ColumnInfo:
    """
    列信息实体
    
    Attributes:
        id: 列唯一标识（格式：表名.列名）
        name: 列名称
        type: 列数据类型
        role: 列角色（primary_key/foreign_key/measure/dimension）
        examples: 列值示例列表
        description: 列描述信息
        alias: 列别名列表
        table_id: 所属表ID
    """
    id: str
    name: str
    type: str
    role: str
    examples: list[Any]
    description: str
    alias: list[str]
    table_id: str