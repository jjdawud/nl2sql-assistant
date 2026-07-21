"""
配置加载工具模块

提供通用的配置文件加载函数，支持类型安全的配置解析。
"""
from pathlib import Path
from typing import Type, TypeVar

from omegaconf import OmegaConf

T = TypeVar("T")


def load_config(config_file: Path, schema_cls: Type[T]) -> T:
    """
    加载配置文件并转换为指定类型的对象

    Args:
        config_file: 配置文件路径
        schema_cls: 配置数据类类型

    Returns:
        配置对象实例
    """
    context = OmegaConf.load(config_file)
    schema = OmegaConf.structured(schema_cls)
    config: T = OmegaConf.to_object(OmegaConf.merge(schema, context))
    return config