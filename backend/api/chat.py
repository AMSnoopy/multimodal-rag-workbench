"""聊天相关接口"""
import json
from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from loguru import logger

from models.schemas import MessageRequest, MessageResponse
from models.messages import convert_history_to_messages, create_multimodal_message
from services.chat_service import ChatService

router = APIRouter(prefix="/api/chat", tags=["chat"])
chat_service = ChatService()


@router.post("/stream")
async def chat_stream(request: MessageRequest):
    """
    流式聊天接口（支持多模态）
    统一使用 Qwen3.5-Plus 模型生成回答
    """
    try:
        # 记录请求信息
        has_images = any(block.type == "image" for block in request.content_blocks)
        content_preview = request.content[:100] if request.content else "多模态消息"
        logger.info(f"收到聊天请求: {content_preview}... (包含图片: {has_images})")

        # PDF chunks接收情况
        logger.info(f"接收到的PDF chunks数量: {len(request.pdf_chunks) if request.pdf_chunks else 0}")
        if request.pdf_chunks:
            logger.info(f"PDF chunks预览: {str(request.pdf_chunks[:2])[:200]}...")
        else:
            logger.info(f"PDF chunks为空或None: {request.pdf_chunks}")

        # 路由决策
        content_blocks_list = [block.model_dump() for block in request.content_blocks]
        target_model, reason = chat_service.decide_target_model(content_blocks_list, request.history)

        # 转换消息历史
        messages = convert_history_to_messages(request.history)

        # 添加当前用户消息（支持多模态）
        current_message = create_multimodal_message(request)
        messages.append(current_message)

        # 返回流式响应
        return StreamingResponse(
            chat_service.generate_streaming_response(messages, target_model, request.pdf_chunks),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream",
            }
        )

    except Exception as e:
        logger.error(f"聊天请求处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("")
async def chat_sync(request: MessageRequest):
    """同步聊天接口（支持多模态）"""
    try:
        # 记录请求信息
        has_images = any(block.type == "image" for block in request.content_blocks)
        content_preview = request.content[:100] if request.content else "多模态消息"
        logger.info(f"收到同步聊天请求: {content_preview}... (包含图片: {has_images})")

        # 转换消息历史
        messages = convert_history_to_messages(request.history)

        # 添加当前用户消息（支持多模态）
        current_message = create_multimodal_message(request)
        messages.append(current_message)

        # 获取模型响应
        from services.model_service import ModelService
        model_service = ModelService()
        model = model_service.get_chat_model(request.model)
        response = await model.ainvoke(messages)

        return MessageResponse(
            content=response.content,
            role="assistant",
            timestamp=datetime.now().isoformat(),
            references=[]
        )

    except Exception as e:
        logger.error(f"同步聊天请求处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
