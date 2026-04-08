"""数据模型定义"""
from typing import List, Dict, Any
from pydantic import BaseModel, Field


class ContentBlock(BaseModel):
    """内容块模型（支持多模态）"""
    type: str = Field(..., description="内容类型: text, image, audio")
    content: str = Field(..., description="内容数据")
    thumbnail: str = Field(default="", description="缩略图（可选）")
    transcription: str = Field(default="", description="音频转写文本（音频类型专用）")


class MessageRequest(BaseModel):
    """消息请求模型（支持多模态）"""
    content: str = Field(default="", description="纯文本内容（兼容旧版）")
    content_blocks: List[ContentBlock] = Field(default=[], description="多模态内容块")
    pdf_chunks: List[Dict[str, Any]] = Field(default=[], description="PDF文档块信息，用于引用溯源")
    history: List[Dict[str, Any]] = Field(default=[], description="对话历史")
    model: str = Field(default="qwen3.5-plus", description="使用的模型")
    knowledge_base: str = Field(default="default", description="知识库名称")


class MessageResponse(BaseModel):
    """消息响应模型"""
    content: str
    role: str
    timestamp: str
    references: List[Dict[str, Any]] = Field(default=[])


class StreamingChunk(BaseModel):
    """流式响应数据块"""
    type: str = Field(..., description="数据块类型: content_delta, message_complete, error")
    content: str = Field(default="", description="内容（部分）")
    full_content: str = Field(default="", description="完整内容")
    timestamp: str = Field(..., description="时间戳")
    references: List[Dict[str, Any]] = Field(default=[], description="引用信息")
    error: str = Field(default="", description="错误信息")
