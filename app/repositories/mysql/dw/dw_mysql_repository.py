"""
数据仓库 MySQL 仓库模块

负责与数据仓库（dw）数据库交互，提供表结构查询、SQL执行等功能。
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class DWMySQLRepository:
    """
    数据仓库 MySQL 仓库类
    
    提供数据仓库的表结构查询、SQL验证和执行功能，用于支持SQL生成和执行流程。
    """
    
    def __init__(self, session: AsyncSession):
        """
        初始化数据仓库仓库
        
        Args:
            session: SQLAlchemy 异步会话实例
        """
        self.session = session

    async def get_column_types(self, table_name: str) -> dict[str, str]:
        """
        获取表的列类型信息
        
        Args:
            table_name: 表名称
        
        Returns:
            列名到类型的映射字典
        """
        sql = f"show columns from {table_name}"
        result = await self.session.execute(text(sql))
        return {row['Field']: row['Type'] for row in result.mappings().fetchall()}

    async def get_column_values(self, table_name: str, column_name: str, limit: int = 10) -> list:
        """
        获取指定列的唯一值列表
        
        Args:
            table_name: 表名称
            column_name: 列名称
            limit: 返回数量限制，默认为10
        
        Returns:
            列值列表
        """
        sql = f"select distinct {column_name} from {table_name} limit {limit}"
        result = await self.session.execute(text(sql))
        return [row[0] for row in result.fetchall()]

    async def get_table_count(self, table_name: str) -> int:
        """
        获取表的记录数
        
        Args:
            table_name: 表名称
        
        Returns:
            记录数量
        """
        sql = f"select count(*) from {table_name}"
        result = await self.session.execute(text(sql))
        return result.scalar_one()

    async def get_table_columns(self, table_name: str) -> list[dict]:
        """
        获取表的完整列信息
        
        Args:
            table_name: 表名称
        
        Returns:
            列信息字典列表，包含名称、类型、是否可空、键类型、默认值和注释
        """
        sql = f"show full columns from {table_name}"
        result = await self.session.execute(text(sql))
        columns = []
        for row in result.mappings().fetchall():
            columns.append({
                'name': row['Field'],
                'type': row['Type'],
                'nullable': row['Null'] == 'YES',
                'key': row['Key'],
                'default': row['Default'],
                'comment': row['Comment']
            })
        return columns

    async def get_tables(self) -> list[str]:
        """
        获取数据库中所有表名
        
        Returns:
            表名列表
        """
        sql = "show tables"
        result = await self.session.execute(text(sql))
        return [row[0] for row in result.fetchall()]

    async def get_db_info(self):
        """
        获取数据库信息
        
        Returns:
            包含数据库版本和方言的字典
        """
        result = await self.session.execute(text("select version()"))
        version = result.scalar()

        dialect = self.session.get_bind().dialect.name

        return {'version': version, 'dialect': dialect}

    async def validate_sql(self, sql):
        """
        验证SQL语句的有效性
        
        通过执行EXPLAIN语句来验证SQL是否合法
        
        Args:
            sql: 待验证的SQL语句
        """
        await self.session.execute(text(f"explain {sql}"))

    async def execute_sql(self, sql):
        """
        执行SQL语句并返回结果
        
        Args:
            sql: 待执行的SQL语句
        
        Returns:
            查询结果列表，每行数据为字典格式
        """
        result = await self.session.execute(text(sql))
        return [dict(row) for row in result.mappings().fetchall()]