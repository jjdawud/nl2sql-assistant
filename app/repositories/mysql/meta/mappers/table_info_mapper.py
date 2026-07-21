"""
表信息映射器模块

负责表信息实体与数据库模型之间的转换。
"""

import json
from app.entities.table_info import TableInfo
from app.models.table_info import TableInfoMySQL


def to_entity(model: TableInfoMySQL) -> TableInfo:
    """
    将数据库模型转换为实体
    
    Args:
        model: 表信息数据库模型
        
    Returns:
        表信息实体
    """
    return TableInfo(
        id=str(model.id),
        name=model.table_name,
        role=model.role,
        description=model.description or ""
    )


def to_model(entity: TableInfo) -> TableInfoMySQL:
    """
    将实体转换为数据库模型
    
    Args:
        entity: 表信息实体
        
    Returns:
        表信息数据库模型
    """
    return TableInfoMySQL(
        table_name=entity.name,
        role=entity.role,
        description=entity.description
    )