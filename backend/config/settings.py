"""
应用配置
"""
import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # OpenAI 配置 pydantich会自动把环境变量转为小写
    dashscope_api_key: str = ""
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    # 服务器配置
    host: str = "localhost"
    port: int = 8000
    debug: bool = True

    # CORS 配置
    allowed_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # 日志配置
    log_level: str = "INFO"
    log_file: str = "logs/app.log"

    # 模型配置
    dashscope_model: str = "qwen3.5-plus"
    audio_model: str = "Qwen3-ASR-Flash"
    max_tokens: int = 2048
    temperature: float = 0.7

    # Agent 工具配置
    tavily_api_key: str = ""  # Tavily 搜索 API Key

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 创建全局配置实例  # 自动从环境变量和.env文件读取
settings = Settings()
