"""
指标信息数据库模型模块

定义指标元数据在 MySQL 数据库中的映射模型。
"""

from sqlalchemy import String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

from app.models.base import Base


class MetricInfoMySQL(Base):
    """
    指标信息数据库模型
    
    对应数据库表：metric_metadata
    """
    __tablename__ = "metric_metadata"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="指标编号"
    )
    metric_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        comment="指标名称"
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        comment="指标描述"
    )
    relevant_columns: Mapped[str | None] = mapped_column(
        Text,
        comment="关联字段(JSON格式)"
    )
    alias: Mapped[str | None] = mapped_column(
        Text,
        comment="指标别名(JSON格式)"
    )
    create_time: Mapped[datetime | None] = mapped_column(
        DateTime,
        comment="创建时间"
    )
    update_time: Mapped[datetime | None] = mapped_column(
        DateTime,
        comment="更新时间"
    )