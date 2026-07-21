"""
LLM模型初始化模块

负责初始化大语言模型客户端，配置模型参数和连接信息。

使用LangChain的init_chat_model统一接口，可以灵活切换不同的模型提供商。
当前配置为OpenAI兼容接口。
"""
from langchain.chat_models import init_chat_model

from app.conf.app_config import app_config

# 初始化LLM模型
# model_provider: 模型提供商（openai表示兼容OpenAI API的接口）
# base_url: API基础地址
# api_key: API密钥
# temperature: 温度参数，0表示确定性输出
llm = init_chat_model(
    model=app_config.llm.model_name,
    model_provider="openai",
    base_url=app_config.llm.base_url,
    api_key=app_config.llm.api_key,
    temperature=0
)


if __name__ == '__main__':
    """测试LLM连接是否正常"""
    print(llm.invoke("你好").content)