"""对话管理接口"""
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from loguru import logger

from database.connection import get_db_session
from models.database_models import Conversation, Message

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


# Pydantic 模型用于请求体
class CreateConversationRequest(BaseModel):
    title: str = "新对话"


class UpdateConversationRequest(BaseModel):
    title: str


class AddMessageRequest(BaseModel):
    role: str
    contentBlocks: List[Dict[str, Any]]
    references: List[Dict[str, Any]] = []


def serialize_conversation(conv: Conversation) -> Dict[str, Any]:
    """序列化对话对象"""
    return {
        "id": conv.id,
        "title": conv.title,
        "timestamp": conv.created_at.isoformat(),
        "messageCount": len(conv.messages),
        "messages": [
            {
                "id": str(msg.id),
                "role": msg.role,
                "contentBlocks": json.loads(msg.content_blocks) if msg.content_blocks else [],
                "references": json.loads(msg.references) if msg.references else [],
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in conv.messages
        ]
    }


@router.get("")
async def get_conversations():
    """
    获取所有对话列表

    Returns:
        List[Dict]: 对话列表，按创建时间倒序排列
    """
    try:
        db = get_db_session()

        # 查询所有对话，按创建时间倒序
        conversations = db.query(Conversation).order_by(Conversation.created_at.desc()).all()

        # 序列化结果
        result = [serialize_conversation(conv) for conv in conversations]

        db.close()
        logger.info(f"📋 获取对话列表: 共 {len(result)} 个对话")

        return result

    except Exception as e:
        logger.error(f"❌ 获取对话列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取对话列表失败: {str(e)}")


@router.post("")
async def create_conversation(request: CreateConversationRequest = None):
    """
    创建新对话

    Args:
        request: 创建对话请求

    Returns:
        Dict: 新创建的对话信息
    """
    try:
        # 如果没有提供请求体，使用默认值
        title = request.title if request else "新对话"

        db = get_db_session()

        # 生成对话ID（使用时间戳）
        conv_id = str(int(datetime.now().timestamp() * 1000))

        # 创建新对话
        new_conv = Conversation(
            id=conv_id,
            title=title,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

        db.add(new_conv)
        db.commit()
        db.refresh(new_conv)

        result = serialize_conversation(new_conv)
        db.close()

        logger.info(f"✅ 创建新对话: {conv_id} - {title}")
        return result

    except Exception as e:
        logger.error(f"❌ 创建对话失败: {e}")
        raise HTTPException(status_code=500, detail=f"创建对话失败: {str(e)}")


@router.get("/{conv_id}")
async def get_conversation(conv_id: str):
    """
    获取单个对话详情

    Args:
        conv_id: 对话ID

    Returns:
        Dict: 对话详情
    """
    try:
        db = get_db_session()

        # 查询对话
        conv = db.query(Conversation).filter(Conversation.id == conv_id).first()

        if not conv:
            db.close()
            raise HTTPException(status_code=404, detail=f"对话 {conv_id} 不存在")

        result = serialize_conversation(conv)
        db.close()

        logger.info(f"📥 获取对话详情: {conv_id} - {len(result['messages'])} 条消息")
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 获取对话详情失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取对话详情失败: {str(e)}")


@router.put("/{conv_id}")
async def update_conversation(conv_id: str, request: UpdateConversationRequest):
    """
    更新对话标题

    Args:
        conv_id: 对话ID
        request: 更新请求

    Returns:
        Dict: 更新后的对话信息
    """
    try:
        db = get_db_session()

        # 查询对话
        conv = db.query(Conversation).filter(Conversation.id == conv_id).first()

        if not conv:
            db.close()
            raise HTTPException(status_code=404, detail=f"对话 {conv_id} 不存在")

        # 更新标题
        conv.title = request.title
        conv.updated_at = datetime.now()

        db.commit()
        db.refresh(conv)

        result = serialize_conversation(conv)
        db.close()

        logger.info(f"✏️ 更新对话标题: {conv_id} -> {request.title}")
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 更新对话失败: {e}")
        raise HTTPException(status_code=500, detail=f"更新对话失败: {str(e)}")


@router.delete("/{conv_id}")
async def delete_conversation(conv_id: str):
    """
    删除对话

    Args:
        conv_id: 对话ID

    Returns:
        Dict: 删除结果
    """
    try:
        db = get_db_session()

        # 查询对话
        conv = db.query(Conversation).filter(Conversation.id == conv_id).first()

        if not conv:
            db.close()
            raise HTTPException(status_code=404, detail=f"对话 {conv_id} 不存在")

        # 删除对话（级联删除相关消息）
        db.delete(conv)
        db.commit()
        db.close()

        logger.info(f"🗑️ 删除对话: {conv_id}")
        return {"success": True, "message": f"对话 {conv_id} 已删除"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 删除对话失败: {e}")
        raise HTTPException(status_code=500, detail=f"删除对话失败: {str(e)}")


@router.post("/{conv_id}/messages")
async def add_message(conv_id: str, request: AddMessageRequest):
    """
    向对话添加消息

    Args:
        conv_id: 对话ID
        request: 消息请求

    Returns:
        Dict: 新添加的消息信息
    """
    try:
        db = get_db_session()

        # 查询对话
        conv = db.query(Conversation).filter(Conversation.id == conv_id).first()

        if not conv:
            db.close()
            raise HTTPException(status_code=404, detail=f"对话 {conv_id} 不存在")

        # 创建新消息
        new_msg = Message(
            conversation_id=conv_id,
            role=request.role,
            content_blocks=json.dumps(request.contentBlocks, ensure_ascii=False),
            references=json.dumps(request.references, ensure_ascii=False),
            timestamp=datetime.now()
        )

        db.add(new_msg)
        db.commit()
        db.refresh(new_msg)

        # 更新对话的 updated_at 时间
        conv.updated_at = datetime.now()
        db.commit()

        result = {
            "id": str(new_msg.id),
            "role": new_msg.role,
            "contentBlocks": json.loads(new_msg.content_blocks) if new_msg.content_blocks else [],
            "references": json.loads(new_msg.references) if new_msg.references else [],
            "timestamp": new_msg.timestamp.isoformat()
        }

        db.close()

        logger.info(f"💾 添加消息到对话 {conv_id}: {request.role} - msg_id={new_msg.id}")
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 添加消息失败: {e}")
        raise HTTPException(status_code=500, detail=f"添加消息失败: {str(e)}")


@router.get("/{conv_id}/messages")
async def get_messages(conv_id: str):
    """
    获取对话的所有消息

    Args:
        conv_id: 对话ID

    Returns:
        List[Dict]: 消息列表
    """
    try:
        db = get_db_session()

        # 查询对话是否存在
        conv = db.query(Conversation).filter(Conversation.id == conv_id).first()

        if not conv:
            db.close()
            raise HTTPException(status_code=404, detail=f"对话 {conv_id} 不存在")

        # 查询消息（按 ID 升序）
        messages = db.query(Message).filter(
            Message.conversation_id == conv_id
        ).order_by(Message.id.asc()).all()

        result = [
            {
                "id": str(msg.id),
                "role": msg.role,
                "contentBlocks": json.loads(msg.content_blocks) if msg.content_blocks else [],
                "references": json.loads(msg.references) if msg.references else [],
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in messages
        ]

        db.close()

        logger.info(f"📥 获取对话消息: {conv_id} - {len(result)} 条消息")
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 获取消息失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取消息失败: {str(e)}")