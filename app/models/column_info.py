"""
列信息数据库模型模块

定义列元数据在 MySQL 数据库中的映射模型。
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ColumnInfoMySQL(Base):
    """
    列信息数据库模型
    
    对应数据库表：column_metadata
    """
    __tablename__ = "column_metadata"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="列编号"
    )
    table_name: Mapped[str] = mapped_column(
        String(100),
        comment="所属表名称"
    )
    column_name: Mapped[str] = mapped_column(
        String(100),
        comment="列名称"
    )
    role: Mapped[str] = mapped_column(
        String(20),
        comment="列类型(primary_key,foreign_key,measure,dimension)"
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        comment="列描述"
    )
    alias: Mapped[str | None] = mapped_column(
        Text,
        comment="列别名(JSON格式)"
    )
    sync: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        comment="是否同步"
    )