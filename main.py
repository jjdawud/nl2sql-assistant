"""
NL2SQL Assistant — 基于大模型的智能数据查询系统

基于大语言模型的自然语言查询数据分析系统，主要功能：
- 接收用户自然语言查询
- 通过Agent图自动生成SQL语句
- 执行SQL查询并返回结果
- 支持实时进度流式展示

技术栈：
- FastAPI：Web框架
- LangGraph：Agent图编排
- LangChain：LLM集成
- SQLAlchemy：数据库操作
- Qdrant：向量检索
- Elasticsearch：全文检索
"""
import uuid

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from app.api.routers.query_router import query_router
from app.core.context import request_id_ctx_var
from app.core.lifespan import lifespan

# 创建FastAPI应用实例，配置生命周期管理
app = FastAPI(lifespan=lifespan)

# 挂载静态文件目录（前端页面）
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# 注册API路由
app.include_router(query_router)


@app.get("/", response_class=HTMLResponse)
async def index():
    """
    首页入口

    返回前端HTML页面
    """
    with open("app/static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    HTTP中间件：为每个请求生成唯一ID

    用于请求追踪和日志关联
    """
    request_id_ctx_var.set(uuid.uuid4())
    response = await call_next(request)
    return response


if __name__ == '__main__':
    """
    应用入口
    
    使用uvicorn启动开发服务器
    """
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)