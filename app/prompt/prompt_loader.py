"""
Prompt加载器模块

提供从文件加载Prompt模板的功能，支持从项目根目录的prompts文件夹读取。
"""

from pathlib import Path


def load_prompt(name: str) -> str:
    """
    加载指定名称的Prompt模板文件
    
    Args:
        name: Prompt模板名称（不含.prompt后缀）
    
    Returns:
        Prompt模板内容字符串
    """
    prompt_path = Path(__file__).parents[2] / 'prompts' / f'{name}.prompt'
    return prompt_path.read_text(encoding='utf-8')