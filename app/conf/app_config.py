"""
应用配置模块

负责加载和管理整个应用的配置信息，包括：
- 日志配置
- 数据库连接配置（元数据库和数据仓库）
- 向量数据库配置（Qdrant）
- Embedding服务配置
- Elasticsearch配置
- LLM模型配置
"""
from dataclasses import dataclass
from pathlib import Path

from omegaconf import OmegaConf


@dataclass
class File:
    """文件日志配置"""
    enable: bool          # 是否启用文件日志
    level: str            # 日志级别
    path: str             # 日志文件存放路径
    rotation: str         # 日志轮转策略（如 "1 day"）
    retention: str        # 日志保留时间（如 "7 days"）


@dataclass
class Console:
    """控制台日志配置"""
    enable: bool          # 是否启用控制台日志
    level: str            # 日志级别


@dataclass
class LoggingConfig:
    """日志配置"""
    file: File            # 文件日志配置
    console: Console      # 控制台日志配置


@dataclass
class DBConfig:
    """数据库连接配置"""
    host: str             # 数据库主机地址
    port: int             # 数据库端口
    user: str             # 数据库用户名
    password: str         # 数据库密码
    database: str         # 数据库名称


@dataclass
class QdrantConfig:
    """Qdrant向量数据库配置"""
    host: str             # Qdrant主机地址
    port: int             # Qdrant端口
    embedding_size: int   # 向量维度


@dataclass
class EmbeddingConfig:
    """Embedding服务配置"""
    host: str             # Embedding服务主机地址
    port: int             # Embedding服务端口
    model: str            # 使用的模型名称


@dataclass
class ESConfig:
    """Elasticsearch配置"""
    host: str             # ES主机地址
    port: int             # ES端口
    index_name: str       # 索引名称


@dataclass
class LLMConfig:
    """大语言模型配置"""
    model_name: str       # 模型名称
    api_key: str          # API密钥
    base_url: str         # API基础地址


@dataclass
class RerankConfig:
    """Rerank重排序模型配置"""
    model_name: str       # 模型名称（如 bge-reranker-v2-m3）
    max_length: int = 512 # 最大输入长度


@dataclass
class AppConfig:
    """应用总配置"""
    logging: LoggingConfig    # 日志配置
    db_meta: DBConfig         # 元数据库配置
    db_dw: DBConfig           # 数据仓库配置
    qdrant: QdrantConfig      # Qdrant配置
    embedding: EmbeddingConfig # Embedding配置
    es: ESConfig              # Elasticsearch配置
    llm: LLMConfig            # LLM配置
    rerank: RerankConfig      # Rerank配置


# 从配置文件加载应用配置
config_file = Path(__file__).parents[2] / 'conf' / 'app_config.yaml'
context = OmegaConf.load(config_file)
schema = OmegaConf.structured(AppConfig)
app_config: AppConfig = OmegaConf.to_object(OmegaConf.merge(schema, context))
