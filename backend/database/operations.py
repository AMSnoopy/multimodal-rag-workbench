"""
数据库操作封装
提供常用的数据库操作函数
"""
from sqlalchemy.orm import Session
from models.database_models import Conversation, Message
from typing import List, Optional, Dict, Any
import json


def create_conversation(
    db: Session,
    conv_id: str,
    title: str = "新对话"
) -> Conversation:
    """
    创建新对话

    Args:
        db: 数据库会话
        conv_id: 对话ID
        title: 对话标题

    Returns:
        Conversation: 创建的对话对象
    """
    from datetime import datetime

    conv = Conversation(
        id=conv_id,
        title=title,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def get_conversation(db: Session, conv_id: str) -> Optional[Conversation]:
    """
    获取对话

    Args:
        db: 数据库会话
        conv_id: 对话ID

    Returns:
        Optional[Conversation]: 对话对象或None
    """
    return db.query(Conversation).filter(Conversation.id == conv_id).first()


def list_conversations(db: Session, limit: int = None) -> List[Conversation]:
    """
    列出所有对话

    Args:
        db: 数据库会话
        limit: 限制数量

    Returns:
        List[Conversation]: 对话列表
    """
    query = db.query(Conversation).order_by(Conversation.created_at.desc())
    if limit:
        query = query.limit(limit)
    return query.all()


def delete_conversation(db: Session, conv_id: str) -> bool:
    """
    删除对话

    Args:
        db: 数据库会话
        conv_id: 对话ID

    Returns:
        bool: 是否删除成功
    """
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if conv:
        db.delete(conv)
        db.commit()
        return True
    return False


def add_message(
    db: Session,
    conv_id: str,
    role: str,
    content_blocks: List[Dict[str, Any]],
    references: List[Dict[str, Any]] = None
) -> Message:
    """
    添加消息到对话

    Args:
        db: 数据库会话
        conv_id: 对话ID
        role: 角色 ('user' 或 'assistant')
        content_blocks: 内容块列表
        references: 引用信息列表

    Returns:
        Message: 创建的消息对象
    """
    from datetime import datetime

    if references is None:
        references = []

    # 检查对话是否存在
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise ValueError(f"对话 {conv_id} 不存在")

    # 创建消息
    msg = Message(
        conversation_id=conv_id,
        role=role,
        content_blocks=json.dumps(content_blocks, ensure_ascii=False),
        references=json.dumps(references, ensure_ascii=False),
        timestamp=datetime.now()
    )

    db.add(msg)
    db.commit()
    db.refresh(msg)

    # 更新对话的 updated_at 时间
    conv.updated_at = datetime.now()
    db.commit()

    return msg


def get_messages(db: Session, conv_id: str) -> List[Message]:
    """
    获取对话的所有消息

    Args:
        db: 数据库会话
        conv_id: 对话ID

    Returns:
        List[Message]: 消息列表
    """
    return db.query(Message).filter(
        Message.conversation_id == conv_id
    ).order_by(Message.id.asc()).all()
