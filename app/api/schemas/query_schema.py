"""
API请求/响应模型

定义查询接口的数据结构。
"""
from pydantic import BaseModel


class QuerySchema(BaseModel):
    """
    查询请求模型

    Attributes:
        query: 用户输入的自然语言查询文本
    """
    query: str