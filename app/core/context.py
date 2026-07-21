"""
请求上下文模块

提供请求级别的上下文变量，用于追踪和管理请求相关信息。
"""
from contextvars import ContextVar

# 请求ID上下文变量，用于在异步请求中传递请求标识
request_id_ctx_var = ContextVar("request_id", default="1")