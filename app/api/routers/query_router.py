"""
查询API路由

提供自然语言查询接口，支持流式响应返回执行进度和结果。

接口：POST /api/query
- 接收用户查询（JSON格式）
- 返回SSE（Server-Sent Events）流式响应
- 实时推送执行进度、SQL语句和查询结果
"""
from fastapi import APIRouter
from fastapi.params import Depends
from starlette.responses import StreamingResponse

from app.api.dependencies import get_query_service
from app.api.schemas.query_schema import QuerySchema
from app.services.query_service import QueryService

query_router = APIRouter()


@query_router.post("/api/query")
async def query(
    query: QuerySchema, query_service: QueryService = Depends(get_query_service)
):
    """
    自然语言查询接口

    Args:
        query: 查询请求体，包含用户输入的查询文本
        query_service: 查询服务（通过依赖注入获取）

    Returns:
        StreamingResponse: SSE流式响应，实时推送执行进度和结果
    """
    return StreamingResponse(
        query_service.query(query.query), media_type="text/event-stream"
    )