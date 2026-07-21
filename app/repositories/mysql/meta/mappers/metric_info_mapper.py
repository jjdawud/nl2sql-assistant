"""
指标信息映射器模块

负责指标信息实体与数据库模型之间的转换。
"""

import json
from app.entities.metric_info import MetricInfo
from app.models.metric_info import MetricInfoMySQL


def to_entity(model: MetricInfoMySQL) -> MetricInfo:
    """
    将数据库模型转换为实体
    
    Args:
        model: 指标信息数据库模型
        
    Returns:
        指标信息实体
    """
    relevant_columns = []
    alias = []
    if model.relevant_columns:
        try:
            relevant_columns = json.loads(model.relevant_columns)
        except:
            relevant_columns = []
    if model.alias:
        try:
            alias = json.loads(model.alias)
        except:
            alias = []
    
    return MetricInfo(
        id=str(model.id),
        name=model.metric_name,
        description=model.description or "",
        relevant_columns=relevant_columns,
        alias=alias
    )


def to_model(entity: MetricInfo) -> MetricInfoMySQL:
    """
    将实体转换为数据库模型
    
    Args:
        entity: 指标信息实体
        
    Returns:
        指标信息数据库模型
    """
    return MetricInfoMySQL(
        metric_name=entity.name,
        description=entity.description,
        relevant_columns=json.dumps(entity.relevant_columns),
        alias=json.dumps(entity.alias)
    )