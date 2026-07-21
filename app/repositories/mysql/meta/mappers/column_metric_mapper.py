"""
列指标关联映射器模块

负责列与指标关联关系的实体与数据库模型之间的转换。
"""

from app.entities.column_metric import ColumnMetric
from app.models.column_metric import ColumnMetricMySQL


def to_entity(model: ColumnMetricMySQL) -> ColumnMetric:
    """
    将数据库模型转换为实体
    
    Args:
        model: 列指标关联数据库模型
        
    Returns:
        列指标关联实体
    """
    return ColumnMetric(
        column_id=model.column_id,
        metric_id=model.metric_id
    )


def to_model(entity: ColumnMetric) -> ColumnMetricMySQL:
    """
    将实体转换为数据库模型
    
    Args:
        entity: 列指标关联实体
        
    Returns:
        列指标关联数据库模型
    """
    return ColumnMetricMySQL(
        column_id=entity.column_id,
        metric_id=entity.metric_id
    )