"""
表信息数据库模型模块

定义表元数据在 MySQL 数据库中的映射模型。
"""

from sqlalchemy import String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

from app.models.base import Base


class TableInfoMySQL(Base):
    """
    表信息数据库模型
    
    对应数据库表：table_metadata
    """
    __tablename__ = "table_metadata"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="表编号"
    )
    table_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        comment="表名称"
    )
    role: Mapped[str] = mapped_column(
        String(20),
        comment="表类型(fact/dim)"
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        comment="表描述"
    )
    create_time: Mapped[datetime | None] = mapped_column(
        DateTime,
        comment="创建时间"
    )
    update_time: Mapped[datetime | None] = mapped_column(
        DateTime,
        comment="更新时间"
    )