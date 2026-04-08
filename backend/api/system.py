"""系统相关接口"""
from fastapi import APIRouter
from loguru import logger

from services.chat_service import ChatService
from services.model_service import ModelService

router = APIRouter(tags=["system"])
chat_service = ChatService()
model_service = ModelService()


@router.get("/")
async def root():
    """健康检查接口"""
    return {
        "message": "多模态 RAG 工作台 API",
        "version": "1.0.0",
        "status": "running",
        "langchain_version": "1.0.0"
    }


@router.get("/api/models")
async def get_models():
    """获取可用模型列表"""
    return {
        "models": model_service.get_available_models()
    }


@router.get("/api/knowledge-bases")
async def get_knowledge_bases():
    """获取知识库列表"""
    return {
        "knowledge_bases": chat_service.get_knowledge_bases()
    }
