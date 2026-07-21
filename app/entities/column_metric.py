"""
列指标关联实体模块

定义列与指标之间关联关系的数据结构。
"""

from dataclasses import dataclass


@dataclass
class ColumnMetric:
    """
    列指标关联实体
    
    Attributes:
        column_id: 列ID
        metric_id: 指标ID
    """
    column_id: str
    metric_id: str