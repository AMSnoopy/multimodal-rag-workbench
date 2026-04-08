"""路由注册器"""
from fastapi import FastAPI
from .chat import router as chat_router
from .pdf import router as pdf_router
from .audio import router as audio_router
from .system import router as system_router
from .conversations import router as conversations_router
from .csv import router as csv_router
from .images import router as images_router


def register_routers(app: FastAPI):
    """
    注册所有路由到 FastAPI 应用

    Args:
        app: FastAPI 应用实例
    """
    app.include_router(chat_router)
    app.include_router(pdf_router)
    app.include_router(audio_router)
    app.include_router(system_router)
    app.include_router(conversations_router)
    app.include_router(csv_router)
    app.include_router(images_router)
