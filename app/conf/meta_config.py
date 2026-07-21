"""
元数据配置模块

负责定义和加载业务元数据配置，包括：
- 数据表配置（表名、角色、描述、字段信息）
- 指标配置（指标名、描述、关联字段、别名）

这些配置用于指导Agent理解业务数据结构。
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from omegaconf import OmegaConf


@dataclass
class ColumnConfig:
    """字段配置"""
    name: str              # 字段名称
    role: str              # 字段角色（如 dimension/fact）
    description: str = ""  # 字段描述
    alias: List[str] = field(default_factory=list)  # 字段别名列表
    sync: bool = False     # 是否需要同步到向量数据库


@dataclass
class TableConfig:
    """数据表配置"""
    name: str              # 表名称
    role: str              # 表角色（如 fact/dimension）
    description: str = ""  # 表描述
    columns: List[ColumnConfig] = field(default_factory=list)  # 字段配置列表


@dataclass
class MetricConfig:
    """指标配置"""
    name: str              # 指标名称
    description: str = ""  # 指标描述
    relevant_columns: List[str] = field(default_factory=list)  # 关联字段列表
    alias: List[str] = field(default_factory=list)  # 指标别名列表


@dataclass
class MetaConfig:
    """元数据总配置"""
    tables: Optional[List[TableConfig]] = None   # 数据表配置列表
    metrics: Optional[List[MetricConfig]] = None # 指标配置列表


# 从配置文件加载元数据配置
config_file = Path(__file__).parents[2] / 'conf' / 'meta_config.yaml'
context = OmegaConf.load(config_file)
schema = OmegaConf.structured(MetaConfig)
meta_config: MetaConfig = OmegaConf.to_object(OmegaConf.merge(schema, context))
