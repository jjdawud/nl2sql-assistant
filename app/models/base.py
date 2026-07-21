"""
SQLAlchemy 基础模型模块

定义所有数据库模型的基类，使用 DeclarativeBase 声明式基类。
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """SQLAlchemy 声明式基类，所有数据库模型都继承此类"""
    pass
