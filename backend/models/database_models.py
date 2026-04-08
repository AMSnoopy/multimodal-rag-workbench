"""
数据库模型定义
使用 SQLAlchemy ORM 定义对话和消息的数据结构
"""
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Conversation(Base):
    """
    对话表
    存储对话的基本信息
    """
    __tablename__ = 'conversations'

    id = Column(String, primary_key=True)  # 对话ID（时间戳字符串）
    title = Column(String, nullable=False)  # 对话标题
    created_at = Column(DateTime, default=datetime.now)  # 创建时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)  # 更新时间

    # 关联消息表（级联删除：删除对话时自动删除相关消息）
    messages = relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.id"  # 使用 ID 自增顺序保证消息顺序
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            "id": self.id,
            "title": self.title,
            "timestamp": self.created_at,
            "messageCount": len(self.messages),
            "messages": [msg.to_dict() for msg in self.messages]
        }


class Message(Base):
    """
    消息表
    存储每条消息的内容（包括文本、图片、音频等多模态内容）
    """
    __tablename__ = 'messages'

    id = Column(Integer, primary_key=True, autoincrement=True)  # 消息ID（自增）
    conversation_id = Column(
        String,
        ForeignKey('conversations.id', ondelete='CASCADE'),
        nullable=False
    )  # 所属对话ID（外键）
    role = Column(String, nullable=False)  # 角色：'user' 或 'assistant'
    content_blocks = Column(Text, nullable=True)  # JSON 格式存储内容块（文本、图片、音频等）
    references = Column(Text, nullable=True)  # JSON 格式存储引用信息
    timestamp = Column(DateTime, default=datetime.now)  # 消息时间戳

    # 反向关联到对话表
    conversation = relationship("Conversation", back_populates="messages")

    def to_dict(self):
        """转换为字典格式"""
        import json
        return {
            "id": str(self.id),
            "role": self.role,
            "contentBlocks": json.loads(self.content_blocks) if self.content_blocks else [],
            "references": json.loads(self.references) if self.references else [],
            "timestamp": self.timestamp
        }
