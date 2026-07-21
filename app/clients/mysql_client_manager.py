import sys
from pathlib import Path

from sqlalchemy.ext.asyncio import async_sessionmaker

sys.path.insert(0, str(Path(__file__).parents[2]))

from app.conf.app_config import DBConfig, app_config
# 导入SQLAlchemy异步引擎创建方法与类型注解
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, AsyncSession
from sqlalchemy import text


class MySQLClientManager:
    """
    MySQL异步客户端管理器
    基于SQLAlchemy异步引擎封装，统一管理数据库连接配置，提供连接初始化与资源释放能力
    """

    def __init__(self, config: DBConfig):
        """
        初始化管理器
        :param config: MySQL配置对象，包含地址、端口、用户名、密码、数据库名
        """
        # 异步数据库引擎，初始为None，调用init后才真正创建
        self.engine: AsyncEngine | None = None
        self.session_factory = None
        # 保存配置信息
        self.config: DBConfig = config

    def _get_url(self) -> str:
        """
        私有方法：拼接SQLAlchemy异步数据库连接串
        仅保留asyncmy原生支持的参数，避免未知参数报错
        :return: 完整的数据库连接URL
        """
        return (
            f"mysql+asyncmy://{self.config.user}:{self.config.password}"
            f"@{self.config.host}:{self.config.port}/{self.config.database}"
            f"?charset=utf8mb4"
        )

    def init(self) -> None:
        """初始化MySQL异步数据库引擎"""
        self.engine = create_async_engine(
            url=self._get_url(),
            echo=False,  # 设为True可打印执行的SQL语句，调试时开启
            pool_pre_ping=True,  # 连接前自动探活，避免失效连接报错
            pool_recycle=3600,  # 连接回收周期，避免MySQL 8小时超时断开
            # ========== 通过驱动原生参数关闭SSL，等效useSSL=false ==========
            connect_args={
                "ssl": False
            }
        )
        self.session_factory = async_sessionmaker(
            self.engine, autoflush=True, expire_on_commit=False
        )

    async def close(self) -> None:
        """异步关闭数据库引擎，释放连接池资源"""
        if self.engine is not None:
            await self.engine.dispose()
            self.engine = None


# 创建全局单例的MySQL管理器实例，项目中其他地方直接导入使用
dw_mysql_client_manager = MySQLClientManager(app_config.db_dw)
meta_mysql_client_manager = MySQLClientManager(app_config.db_meta)

if __name__ == '__main__':
    import asyncio
    from sqlalchemy.ext.asyncio import AsyncSession

    dw_mysql_client_manager.init()

    async def test():
        async with dw_mysql_client_manager.session_factory() as session:
            await session.execute(text("SET time_zone = '+08:00'"))
            
            result = await session.execute(text("SELECT VERSION()"))
            version = result.scalar_one()
            print(f"MySQL连接成功，服务版本：{version}")

            result = await session.execute(text("SHOW TABLES"))
            tables = result.scalars().all()
            print(f"当前库包含的表：{tables}")

            result = await session.execute(text("SELECT * FROM fact_order LIMIT 5"))
            rows = result.fetchall()
            print(f"\n订单数据示例：")
            for row in rows:
                print(row)

        await dw_mysql_client_manager.close()
        print("\nMySQL连接已释放")

    asyncio.run(test())