"""模型管理服务"""
import os
from typing import Literal
from fastapi import HTTPException
from loguru import logger

from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel

from config.settings import settings


class ModelService:
    """模型管理服务"""

    @staticmethod
    def get_chat_model(
        model_name: Literal["qwen3.5-plus", "qwen3-asr-flash"] = "qwen3.5-plus"
    ) -> BaseChatModel:
        """
        初始化聊天模型

        Args:
            model_name: 模型名称

        Returns:
            BaseChatModel: 聊天模型实例
        """
        try:
            logger.info(f"🔑 DashScope API Key (前6位): {settings.dashscope_api_key[:6]}...")
            logger.info(f"🌐 Base URL: {settings.dashscope_base_url}")
            logger.info(f"🤖 Requested model: {model_name}")
            # 使用 ChatOpenAI (支持通义千问等兼容 OpenAI API 的模型)
            model = ChatOpenAI(
                model=model_name,
                api_key=os.getenv("DASHSCOPE_API_KEY"),
                base_url=settings.dashscope_base_url,
                extra_body={"enable_thinking": False},
                temperature=settings.temperature,
                max_tokens=settings.max_tokens,
                streaming=True
            )
            logger.info(f"✅ 模型初始化成功: {model_name}")
            return model

        except Exception as e:
            logger.error(f"❌ 初始化模型失败: {e}")
            raise HTTPException(status_code=500, detail=f"模型初始化失败: {str(e)}")

    @staticmethod
    def get_available_models() -> list[dict]:
        """获取可用模型列表"""
        return [
            {
                "id": "qwen3.5-plus",
                "name": "通义千问 Qwen3.5-Plus",
                "description": "通用模型，支持文本和图像理解"
            },
            {
                "id": "qwen3-asr-flash",
                "name": "Qwen3-ASR-Flash",
                "description": "语音识别模型，支持音频转文字"
            }
        ]
