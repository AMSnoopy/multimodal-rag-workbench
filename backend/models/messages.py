"""消息转换与构建逻辑"""
from typing import List, Dict, Any
from loguru import logger

from langchain.messages import HumanMessage, AIMessage, SystemMessage

from .schemas import MessageRequest


# 系统提示词
SYSTEM_PROMPT = """你是一名多才多艺的智能助手，具备以下能力：

1. 文档理解与分析
2. 图像内容识别和分析（OCR、对象检测、场景理解）
3. 音频转写与分析
4. 知识检索与问答

可用工具：
- web_search: 搜索互联网信息，获取最新资讯、新闻、天气等实时数据

重要指导原则：
- 当用户询问实时信息、新闻、天气等需要联网的内容时，请使用 web_search 工具
- 当用户上传图片并提出问题时，请结合图片内容和用户的具体问题来回答
- 仔细分析图片中的文字、图表、对象、场景等所有可见信息
- 根据用户的问题重点，有针对性地分析图片相关部分
- 如果图片包含文字，请准确识别并在回答中引用
- 如果用户只上传图片没有问题，则提供图片的全面分析

引用格式要求（重要）：
- 当回答基于提供的参考文档内容时，必须在相关信息后添加引用标记，格式为[1]、[2]等
- 引用标记应紧跟在相关内容后面，如："这是重要信息[1]"
- 每个不同的文档块使用对应的引用编号
- 如果用户消息中包含"=== 参考文档内容 ==="部分，必须使用其中的内容来回答问题并添加引用
- 只需要在正文中使用角标引用，不需要在最后列出"参考来源"

请以专业、准确、友好的方式回答，并严格遵循引用格式。当有参考文档时，优先使用文档内容回答。"""


def convert_history_to_messages(history: List[Dict[str, Any]]) -> List:
    """
    将历史记录转换为 LangChain 消息格式，支持多模态内容

    返回: List[HumanMessage | AIMessage | SystemMessage]
    """
    messages = []

    # 添加系统消息
    messages.append(SystemMessage(content=SYSTEM_PROMPT))

    # 转换历史消息
    logger.info(f"处理历史消息: {len(history)} 条")
    for i, msg in enumerate(history):
        content = msg.get("content", "")
        content_blocks = msg.get("content_blocks", [])
        logger.info(f"历史消息 {i+1}: {msg['role']}, 内容块数: {len(content_blocks)}, 音频转写: {any(b.get('transcription') for b in content_blocks)}")

        if msg["role"] == "user":
            # 如果有多模态内容块，构建复合消息
            if content_blocks:
                message_content = []

                # 添加文本内容（如果有）
                if content.strip():
                    message_content.append({
                        "type": "text",
                        "text": content
                    })

                # 处理内容块
                for block in content_blocks:
                    if block.get("type") == "text":
                        message_content.append({
                            "type": "text",
                            "text": block.get("content", "")
                        })
                    elif block.get("type") == "image":
                        # 图片内容块
                        image_data = block.get("content", "")
                        if image_data.startswith("data:image"):
                            message_content.append({
                                "type": "image_url",
                                "image_url": {
                                    "url": image_data
                                }
                            })
                    elif block.get("type") == "audio":
                        # 音频内容块 - 使用转写文本
                        if block.get("transcription"):
                            message_content.append({
                                "type": "text",
                                "text": f"[音频转写] {block.get('transcription')}"
                            })

                messages.append(HumanMessage(content=message_content))
            else:
                # 纯文本消息
                messages.append(HumanMessage(content=content))

        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=content))

    return messages


def create_multimodal_message(request: MessageRequest) -> HumanMessage:
    """创建多模态消息"""
    logger.info(f"开始构建多模态消息...")
    logger.info(f"文本内容: {request.content[:100]}..." if request.content else "📝 无文本内容")
    logger.info(f"内容块数量: {len(request.content_blocks)}")

    message_content = []

    # 添加文本内容（如果有）
    if request.content.strip():
        logger.info(f"添加文本内容")
        message_content.append({
            "type": "text",
            "text": request.content
        })

    # 处理内容块
    for i, block in enumerate(request.content_blocks):
        logger.info(f"处理内容块 {i+1}/{len(request.content_blocks)}: {block.type}")

        if block.type == "text":
            logger.info(f"添加文本块: {block.content[:50]}...")
            message_content.append({
                "type": "text",
                "text": block.content
            })
        elif block.type == "image":
            # 图片内容块
            if block.content.startswith("data:image"):
                logger.info(f"添加图片块，数据长度: {len(block.content)}")
                message_content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": block.content
                    }
                })
            else:
                logger.warning(f"图片数据格式不正确: {block.content[:50]}...")
        elif block.type == "audio":
            # 音频内容块 - 直接使用转写文本
            if block.transcription:
                logger.info(f"添加音频转写文本: {block.transcription[:50]}...")
                message_content.append({
                    "type": "text",
                    "text": f"[音频转写] {block.transcription}"
                })
            else:
                logger.warning(f"音频块缺少转写文本")
        elif block.type == "pdf":
            # PDF内容块 - 使用文件名作为标识
            logger.info(f"添加PDF块: {block.filename}")
            message_content.append({
                "type": "text",
                "text": f"[PDF文档] {block.filename} ({(block.filesize or 0) / 1024:.1f} KB)"
            })
        else:
            logger.warning(f"未知内容块类型: {block.type}")

    logger.info(f"消息构建完成，内容块数量: {len(message_content)}")

    # 如果只有纯文本，直接返回字符串
    if len(message_content) == 1 and message_content[0]["type"] == "text":
        logger.info(f"返回纯文本消息")
        return HumanMessage(content=message_content[0]["text"])

    # 多模态消息
    logger.info(f"返回多模态消息")
    return HumanMessage(content=message_content)
