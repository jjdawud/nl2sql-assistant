"""
关键词提取节点

使用jieba分词库从用户查询中提取关键词，用于后续信息召回。

提取规则：
- 使用TF-IDF算法提取关键词
- 限定词性范围（名词、动词、形容词等）
- 将原始查询也加入关键词列表
"""
import jieba.analyse
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.core.log import logger


async def extract_keywords(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    """
    从用户查询中提取关键词

    Args:
        state: 当前状态，包含用户查询
        runtime: 运行时上下文

    Returns:
        更新后的状态，包含提取的关键词列表
    """
    writer = runtime.stream_writer
    writer({"type": "progress", "step": "抽取关键字", "status": "running"})

    query = state["query"]

    # 限定提取的词性范围
    # n: 名词, nr: 人名, ns: 地名, nt: 机构团体名, nz: 其他专有名词
    # v: 动词, vn: 名动词, a: 形容词, an: 名形词
    # eng: 英文, i: 成语, l: 常用固定短语
    allow_pos = (
        "n",
        "nr",
        "ns",
        "nt",
        "nz",
        "v",
        "vn",
        "a",
        "an",
        "eng",
        "i",
        "l",
    )

    # 使用jieba的TF-IDF算法提取关键词
    keywords = jieba.analyse.extract_tags(query, allowPOS=allow_pos)

    # 将原始查询也加入关键词列表，确保完整匹配
    keywords = list(set(keywords + [query]))

    writer({"type": "progress", "step": "抽取关键字", "status": "success"})
    logger.info(f"抽取关键字: {keywords}")
    return {"keywords": keywords}







