"""
列信息映射器模块

负责列信息实体与数据库模型之间的转换。
"""

import json
from app.entities.column_info import ColumnInfo
from app.models.column_info import ColumnInfoMySQL


def to_entity(model: ColumnInfoMySQL) -> ColumnInfo:
    """
    将数据库模型转换为实体
    
    Args:
        model: 列信息数据库模型
        
    Returns:
        列信息实体
    """
    alias = []
    if model.alias:
        try:
            alias = json.loads(model.alias)
        except:
            alias = []
    
    return ColumnInfo(
        id=str(model.id),
        name=model.column_name,
        type="",
        role=model.role,
        examples=[],
        description=model.description or "",
        alias=alias,
        table_id=model.table_name
    )


def to_model(entity: ColumnInfo) -> ColumnInfoMySQL:
    """
    将实体转换为数据库模型
    
    Args:
        entity: 列信息实体
        
    Returns:
        列信息数据库模型
    """
    return ColumnInfoMySQL(
        table_name=entity.table_id,
        column_name=entity.name,
        role=entity.role,
        description=entity.description,
        alias=json.dumps(entity.alias),
        sync=entity.table_id is not None
    )