"""
列指标关联数据库模型模块

定义列与指标关联关系在 MySQL 数据库中的映射模型。
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ColumnMetricMySQL(Base):
    """
    列指标关联数据库模型
    
    对应数据库表：column_metric
    采用复合主键：(column_id, metric_id)
    """
    __tablename__ = "column_metric"

    column_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
        comment="列编号"
    )

    metric_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
        comment="指标编号"
    )
