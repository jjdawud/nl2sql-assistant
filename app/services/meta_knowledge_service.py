"""
元知识构建服务

负责从配置文件构建元数据知识，包括：
1. 将数据表和字段信息保存到元数据库
2. 将字段信息构建向量索引到Qdrant
3. 将字段取值构建全文索引到Elasticsearch
4. 将指标信息保存到元数据库并构建向量索引

使用方式：通过build_meta_knowledge.py脚本调用
"""
import sys
from pathlib import Path
from typing import List

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from omegaconf import OmegaConf

from app.entities.table_info import TableInfo
from app.entities.column_info import ColumnInfo
from app.entities.metric_info import MetricInfo
from app.entities.column_metric import ColumnMetric
from app.entities.value_info import ValueInfo

from app.repositories.mysql.dw.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository
from app.repositories.es.value_es_repository import ValueESRepository

from app.conf.meta_config import MetaConfig


class MetaKnowledgeService:
    """
    元知识构建服务类

    负责从配置文件读取元数据定义，构建完整的知识库，包括：
    - 元数据库存储（MySQL）
    - 向量索引（Qdrant）
    - 全文索引（Elasticsearch）
    """

    def __init__(self,
                 meta_mysql_repository: MetaMySQLRepository,
                 dw_mysql_repository: DWMySQLRepository,
                 column_qdrant_repository: ColumnQdrantRepository | None = None,
                 metric_qdrant_repository: MetricQdrantRepository | None = None,
                 value_es_repository: ValueESRepository | None = None,
                 embedding_client=None):
        """
        初始化元知识构建服务

        Args:
            meta_mysql_repository: 元数据库仓库
            dw_mysql_repository: 数据仓库仓库（用于获取字段类型和取值）
            column_qdrant_repository: 字段向量检索仓库（可选）
            metric_qdrant_repository: 指标向量检索仓库（可选）
            value_es_repository: 字段取值全文检索仓库（可选）
            embedding_client: Embedding客户端（可选）
        """
        self.meta_mysql_repository = meta_mysql_repository
        self.dw_mysql_repository = dw_mysql_repository
        self.column_qdrant_repository = column_qdrant_repository
        self.metric_qdrant_repository = metric_qdrant_repository
        self.value_es_repository = value_es_repository
        self.embedding_client = embedding_client

    async def build(self, config_path: Path):
        """
        构建元知识

        从配置文件读取元数据定义，构建完整的知识库。

        Args:
            config_path: 元数据配置文件路径
        """
        # 加载配置文件
        context = OmegaConf.load(config_path)
        schema = OmegaConf.structured(MetaConfig)
        meta_config: MetaConfig = OmegaConf.to_object(OmegaConf.merge(schema, context))

        # 处理表信息配置
        if meta_config.tables:
            table_infos: List[TableInfo] = []
            column_infos: List[ColumnInfo] = []
            value_infos: List[tuple[ValueInfo, str]] = []

            for table in meta_config.tables:
                # 创建表信息实体
                table_info = TableInfo(
                    id=table.name,
                    name=table.name,
                    role=table.role,
                    description=table.description
                )
                table_infos.append(table_info)

                # 从数据仓库获取字段类型信息
                column_types = await self.dw_mysql_repository.get_column_types(table.name)

                for column in table.columns:
                    # 从数据仓库获取字段取值示例
                    column_values = await self.dw_mysql_repository.get_column_values(table.name, column.name)
                    column_values_str = [str(v) if v is not None else None for v in column_values]

                    # 创建字段信息实体
                    column_info = ColumnInfo(
                        id=f"{table.name}.{column.name}",
                        name=column.name,
                        type=column_types.get(column.name, "unknown"),
                        role=column.role,
                        examples=column_values_str,
                        description=column.description,
                        alias=column.alias,
                        table_id=table.name
                    )
                    column_infos.append(column_info)

                    # 对于维度字段，创建字段取值实体（用于全文索引）
                    if column.role == "dimension" and self.value_es_repository:
                        for idx, val in enumerate(column_values):
                            if val is not None:
                                value_info = ValueInfo(
                                    id=f"{column_info.id}.{idx}",
                                    value=str(val),
                                    column_id=column_info.id
                                )
                                value_infos.append((value_info, column.name))

            # 保存表信息和字段信息到元数据库
            async with self.meta_mysql_repository.session.begin():
                await self.meta_mysql_repository.save_table_infos(table_infos)
                await self.meta_mysql_repository.save_column_infos(column_infos)

            # 打印构建结果
            print(f"\n=== 表信息 ({len(table_infos)} 张) ===")
            for ti in table_infos:
                print(f"  [{ti.role}] {ti.name}: {ti.description}")

            print(f"\n=== 字段信息 ({len(column_infos)} 个) ===")
            for ci in column_infos:
                print(f"  {ci.table_id}.{ci.name} [{ci.role}] ({ci.type}): {ci.description}")
                if ci.examples:
                    print(f"    示例值: {ci.examples[:5]}")

            # 构建字段向量索引
            if self.column_qdrant_repository and self.embedding_client:
                await self._build_column_vector_index(column_infos)

            # 构建字段取值全文索引
            if self.value_es_repository:
                await self._build_value_fulltext_index(value_infos)

        # 处理指标信息配置
        if meta_config.metrics:
            metric_infos: List[MetricInfo] = []
            column_metrics: List[ColumnMetric] = []

            for metric in meta_config.metrics:
                # 创建指标信息实体
                metric_info = MetricInfo(
                    id=metric.name,
                    name=metric.name,
                    description=metric.description,
                    relevant_columns=metric.relevant_columns,
                    alias=metric.alias
                )
                metric_infos.append(metric_info)

                # 创建字段-指标关联实体
                for col_id in metric.relevant_columns:
                    column_metric = ColumnMetric(
                        column_id=col_id,
                        metric_id=metric.name
                    )
                    column_metrics.append(column_metric)

            # 保存指标信息和关联关系到元数据库
            async with self.meta_mysql_repository.session.begin():
                await self.meta_mysql_repository.save_metric_infos(metric_infos)
                await self.meta_mysql_repository.save_column_metrics(column_metrics)

            # 打印构建结果
            print(f"\n=== 指标信息 ({len(metric_infos)} 个) ===")
            for mi in metric_infos:
                print(f"  {mi.name}: {mi.description}")
                if mi.relevant_columns:
                    print(f"    关联字段: {mi.relevant_columns}")

            # 构建指标向量索引
            if self.metric_qdrant_repository and self.embedding_client:
                await self._build_metric_vector_index(metric_infos)

    async def _build_column_vector_index(self, column_infos: List[ColumnInfo]):
        """
        构建字段向量索引

        将字段信息转换为向量，存储到Qdrant中。

        Args:
            column_infos: 字段信息列表
        """
        print("\n=== 构建字段向量索引 ===")
        # 构建字段文本描述（描述 + 名称 + 别名）
        texts = [f"{ci.description} {ci.name} {' '.join(ci.alias)}" for ci in column_infos]

        try:
            # 批量生成Embedding向量
            vectors = await self.embedding_client.aembed_documents(texts)

            # 将字段信息和向量一起插入Qdrant
            columns_with_vectors = list(zip(column_infos, vectors))
            await self.column_qdrant_repository.upsert_columns(columns_with_vectors)

            print(f"  成功构建 {len(column_infos)} 个字段的向量索引")
        except Exception as e:
            print(f"  构建字段向量索引失败: {e}")

    async def _build_metric_vector_index(self, metric_infos: List[MetricInfo]):
        """
        构建指标向量索引

        将指标信息转换为向量，存储到Qdrant中。

        Args:
            metric_infos: 指标信息列表
        """
        print("\n=== 构建指标向量索引 ===")
        # 构建指标文本描述（描述 + 名称 + 别名）
        texts = [f"{mi.description} {mi.name} {' '.join(mi.alias)}" for mi in metric_infos]

        try:
            # 批量生成Embedding向量
            vectors = await self.embedding_client.aembed_documents(texts)

            # 将指标信息和向量一起插入Qdrant
            metrics_with_vectors = list(zip(metric_infos, vectors))
            await self.metric_qdrant_repository.upsert_metrics(metrics_with_vectors)

            print(f"  成功构建 {len(metric_infos)} 个指标的向量索引")
        except Exception as e:
            print(f"  构建指标向量索引失败: {e}")

    async def _build_value_fulltext_index(self, value_infos: List[tuple[ValueInfo, str]]):
        """
        构建字段取值全文索引

        将字段取值信息存储到Elasticsearch中，支持全文搜索。

        Args:
            value_infos: 字段取值信息列表（元组：ValueInfo + 字段名称）
        """
        print("\n=== 构建字段取值全文索引 ===")
        try:
            await self.value_es_repository.upsert_values(value_infos)
            print(f"  成功构建 {len(value_infos)} 个字段取值的全文索引")
        except Exception as e:
            print(f"  构建字段取值全文索引失败: {e}")