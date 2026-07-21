"""
召回信息合并节点

将召回的字段、取值、指标信息进行整合和补充，构建完整的表结构信息。

主要处理逻辑：
1. 补充指标关联的字段信息
2. 将字段取值示例添加到对应字段
3. 按表分组字段，并补充主键字段
4. 构建完整的表信息和指标信息状态
"""
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState, TableInfoState, MetricInfoState, ColumnInfoState
from app.core.log import logger
from app.entities.column_info import ColumnInfo
from app.entities.table_info import TableInfo


async def merge_retrieved_info(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    合并所有召回信息，构建完整的表结构和指标信息

    Args:
        state: 当前状态，包含召回的字段、取值、指标信息
        runtime: 运行时上下文，包含元数据库仓库

    Returns:
        更新后的状态，包含整理后的表信息和指标信息列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "合并召回信息", "status": "running"})

    retrieved_columns = state["retrieved_columns"]
    retrieved_values = state["retrieved_values"]
    retrieved_metrics = state["retrieved_metrics"]

    meta_mysql_repository = runtime.context["meta_mysql_repository"]

    # 将字段信息转换为字典，方便按ID查找
    retrieved_columns_map: dict[str, ColumnInfo] = {
        retrieved_column.id: retrieved_column for retrieved_column in retrieved_columns
    }

    table_infos: list[TableInfoState] = []

    try:
        # 步骤1：补充指标关联的字段信息
        # 如果指标关联的字段不在召回结果中，从元数据库查询补充
        for retrieved_metric in retrieved_metrics:
            relevant_columns = retrieved_metric.relevant_columns
            for relevant_column in relevant_columns:
                if relevant_column not in retrieved_columns_map:
                    column_info = await meta_mysql_repository.get_column_info_by_id(relevant_column)
                    retrieved_columns_map[relevant_column] = column_info

        # 步骤2：将字段取值示例添加到对应字段
        for retrieved_value in retrieved_values:
            column_id = retrieved_value.column_id
            column_value = retrieved_value.value

            # 如果字段不在召回结果中，从元数据库查询补充
            if column_id not in retrieved_columns_map:
                column_info = await meta_mysql_repository.get_column_info_by_id(column_id)
                retrieved_columns_map[column_id] = column_info
            # 将取值添加到字段的示例列表中
            if column_value not in retrieved_columns_map[column_id].examples:
                retrieved_columns_map[column_id].examples.append(column_value)

        # 步骤3：按表分组字段
        table_to_columns_map: dict[str, list[ColumnInfo]] = {}
        for column in retrieved_columns_map.values():
            table_id = column.table_id
            if table_id not in table_to_columns_map:
                table_to_columns_map[table_id] = []
            table_to_columns_map[table_id].append(column)

        # 步骤4：补充主键字段，确保表关联时可以正确JOIN
        for table_id in table_to_columns_map.keys():
            key_columns: list[ColumnInfo] = await meta_mysql_repository.get_key_columns_by_table_id(table_id)
            column_ids = [column.id for column in table_to_columns_map[table_id]]

            for key_column in key_columns:
                if key_column.id not in column_ids:
                    table_to_columns_map[table_id].append(key_column)

        # 步骤5：构建表信息状态列表
        for table_id, columns in table_to_columns_map.items():
            table: TableInfo = await meta_mysql_repository.get_table_info_by_id(table_id)
            columns_state = [
                ColumnInfoState(
                    name=column.name,
                    type=column.type,
                    role=column.role,
                    examples=column.examples,
                    description=column.description,
                    alias=column.alias
                ) for column in columns
            ]
            table_info_state = TableInfoState(
                name=table.name,
                role=table.role,
                description=table.description,
                columns=columns_state
            )
            table_infos.append(table_info_state)

        # 步骤6：构建指标信息状态列表
        metric_infos: list[MetricInfoState] = [
            MetricInfoState(
                name=metric_info.name,
                description=metric_info.description,
                relevant_columns=metric_info.relevant_columns,
                alias=metric_info.alias
            ) for metric_info in retrieved_metrics
        ]

        writer({"type": "progress", "step": "合并召回信息", "status": "success"})
        logger.info(
            f"合并召回信息: 表信息-{[table_info['name'] for table_info in table_infos]},"
            f"指标信息-{[metric_info['name'] for metric_info in metric_infos]}"
        )

        return {"table_infos": table_infos, "metric_infos": metric_infos}
    except Exception as e:
        writer({"type": "progress", "step": "合并召回信息", "status": "error"})
        logger.error(f"合并召回信息失败: {str(e)}")
        raise
