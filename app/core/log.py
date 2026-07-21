"""
日志配置模块

负责初始化日志系统，支持控制台日志和文件日志两种输出方式。
使用 loguru 库提供高性能、结构化的日志记录功能。
"""
import sys
from pathlib import Path

from loguru import logger

from app.conf.app_config import app_config

# 日志格式定义：时间 | 级别 | 模块:函数:行号 - 消息
log_format = (
     "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
     "<level>{level: <8}</level> | "
     "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
     "<level>{message}</level>"
)

# 移除默认日志处理器
logger.remove()

# 配置控制台日志输出
if app_config.logging.console.enable:
    logger.add(sink=sys.stdout, level=app_config.logging.console.level, format=log_format)

# 配置文件日志输出
if app_config.logging.file.enable:
    path = Path(app_config.logging.file.path)
    path.mkdir(parents=True, exist_ok=True)  # 确保日志目录存在
    logger.add(
        sink=path / "app.log",
        level=app_config.logging.file.level,
        format=log_format,
        rotation=app_config.logging.file.rotation,  # 日志轮转
        retention=app_config.logging.file.retention,  # 日志保留
        encoding="utf-8"
    )