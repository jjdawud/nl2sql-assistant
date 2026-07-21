"""
元数据 MySQL 仓库模块

负责管理元数据（表信息、列信息、指标信息）在 MySQL 数据库中的存储和查询操作。
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.entities.table_info import TableInfo
from app.entities.column_info import ColumnInfo
from app.entities.metric_info import MetricInfo
from app.entities.column_metric import ColumnMetric

from app.models.table_info import TableInfoMySQL
from app.models.column_info import ColumnInfoMySQL
from app.models.metric_info import MetricInfoMySQL

from app.repositories.mysql.meta.mappers import (
    table_info_to_model,
    table_info_to_entity,
    column_info_to_model,
    column_info_to_entity,
    metric_info_to_model,
    metric_info_to_entity
)


class MetaMySQLRepository:
    """
    元数据 MySQL 仓库类
    
    提供元数据的增删改查操作，通过 Mapper 实现实体与数据库模型之间的转换。
    """
    
    def __init__(self, session: AsyncSession):
        """
        初始化元数据仓库
        
        Args:
            session: SQLAlchemy 异步会话实例
        """
        self.session = session

    async def save_table_infos(self, table_infos: list[TableInfo]):
        """
        批量保存表信息
        
        Args:
            table_infos: 表信息实体列表
        """
        models = [table_info_to_model(ti) for ti in table_infos]
        self.session.add_all(models)

    async def save_column_infos(self, column_infos: list[ColumnInfo]):
        """
        批量保存列信息
        
        Args:
            column_infos: 列信息实体列表
        """
        models = [column_info_to_model(ci) for ci in column_infos]
        self.session.add_all(models)

    async def save_metric_infos(self, metric_infos: list[MetricInfo]):
        """
        批量保存指标信息
        
        Args:
            metric_infos: 指标信息实体列表
        """
        models = [metric_info_to_model(mi) for mi in metric_infos]
        self.session.add_all(models)

    async def save_column_metrics(self, column_metrics: list[ColumnMetric]):
        """保存列与指标关联关系（预留方法）"""
        pass

    async def find_table_info_by_id(self, table_id: str) -> TableInfo | None:
        """
        根据表ID查找表信息
        
        Args:
            table_id: 表名称（作为ID）
        
        Returns:
            表信息实体或 None
        """
        result = await self.session.execute(
            select(TableInfoMySQL).where(TableInfoMySQL.table_name == table_id)
        )
        model = result.scalar_one_or_none()
        if model:
            return table_info_to_entity(model)
        return None

    async def find_column_info_by_id(self, column_id: str) -> ColumnInfo | None:
        """
        根据列ID查找列信息
        
        列ID格式为 "表名.列名"
        
        Args:
            column_id: 列ID
        
        Returns:
            列信息实体或 None
        """
        parts = column_id.split('.')
        if len(parts) == 2:
            table_name, column_name = parts
            result = await self.session.execute(
                select(ColumnInfoMySQL).where(
                    ColumnInfoMySQL.table_name == table_name,
                    ColumnInfoMySQL.column_name == column_name
                )
            )
            model = result.scalar_one_or_none()
            if model:
                return column_info_to_entity(model)
        return None

    async def find_metric_info_by_id(self, metric_id: str) -> MetricInfo | None:
        """
        根据指标ID查找指标信息
        
        Args:
            metric_id: 指标名称（作为ID）
        
        Returns:
            指标信息实体或 None
        """
        result = await self.session.execute(
            select(MetricInfoMySQL).where(MetricInfoMySQL.metric_name == metric_id)
        )
        model = result.scalar_one_or_none()
        if model:
            return metric_info_to_entity(model)
        return None

    async def delete_table_info_by_id(self, table_id: str):
        """
        根据表ID删除表信息
        
        Args:
            table_id: 表名称
        """
        result = await self.session.execute(
            select(TableInfoMySQL).where(TableInfoMySQL.table_name == table_id)
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)

    async def delete_column_info_by_id(self, column_id: str):
        """
        根据列ID删除列信息
        
        Args:
            column_id: 列ID（格式：表名.列名）
        """
        parts = column_id.split('.')
        if len(parts) == 2:
            table_name, column_name = parts
            result = await self.session.execute(
                select(ColumnInfoMySQL).where(
                    ColumnInfoMySQL.table_name == table_name,
                    ColumnInfoMySQL.column_name == column_name
                )
            )
            model = result.scalar_one_or_none()
            if model:
                await self.session.delete(model)

    async def delete_metric_info_by_id(self, metric_id: str):
        """
        根据指标ID删除指标信息
        
        Args:
            metric_id: 指标名称
        """
        result = await self.session.execute(
            select(MetricInfoMySQL).where(MetricInfoMySQL.metric_name == metric_id)
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)

    async def get_column_info_by_id(self, column_id: str) -> ColumnInfo | None:
        """
        获取列信息（find_column_info_by_id 的别名）
        
        Args:
            column_id: 列ID
        
        Returns:
            列信息实体或 None
        """
        return await self.find_column_info_by_id(column_id)

    async def get_table_info_by_id(self, table_id: str) -> TableInfo | None:
        """
        获取表信息（find_table_info_by_id 的别名）
        
        Args:
            table_id: 表名称
        
        Returns:
            表信息实体或 None
        """
        return await self.find_table_info_by_id(table_id)

    async def get_key_columns_by_table_id(self, table_id: str) -> list[ColumnInfo]:
        """
        获取指定表的主键和外键列信息
        
        Args:
            table_id: 表名称
        
        Returns:
            主键和外键列信息列表
        """
        result = await self.session.execute(
            select(ColumnInfoMySQL).where(
                ColumnInfoMySQL.table_name == table_id,
                ColumnInfoMySQL.role.in_(["primary_key", "foreign_key"])
            )
        )
        models = result.scalars().all()
        return [column_info_to_entity(model) for model in models]