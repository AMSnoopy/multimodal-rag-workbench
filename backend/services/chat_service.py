"""聊天核心服务"""
import json
import asyncio
from typing import List, Dict, Any, AsyncGenerator
from datetime import datetime
from loguru import logger

from langchain.agents import create_agent
from langchain.messages import HumanMessage, AIMessage, SystemMessage

from config.settings import settings
from .model_service import ModelService
from .reference_service import ReferenceService


class ChatService:
    """聊天核心服务"""

    def __init__(self):
        self.model_service = ModelService()
        self.reference_service = ReferenceService()

    def decide_target_model(
        self,
        content_blocks: List[Dict[str, Any]],
        history: List[Dict[str, Any]]
    ) -> tuple[str, str]:
        """
        决策使用哪个模型

        Args:
            content_blocks: 当前消息的内容块
            history: 对话历史

        Returns:
            (模型名称, 决策原因)
        """
        # 统一使用 qwen3.5-plus
        target_model = "qwen3.5-plus"
        reason = "统一使用 qwen3.5-plus 模型"

        logger.info(f"🧠 路由决策: [{target_model}] (原因: {reason})")
        return target_model, reason

    async def generate_streaming_response(
        self,
        messages: List,
        model_name: str,
        pdf_chunks: List[Dict[str, Any]] = None
    ) -> AsyncGenerator[str, None]:
        """
        使用 Agent 生成流式响应

        Args:
            messages: LangChain 消息列表
            model_name: 模型名称
            pdf_chunks: PDF文档块

        Yields:
            SSE 格式的流式数据
        """
        try:
            logger.info(f"开始生成流式响应，模型: {model_name}")
            logger.info(f"消息数量: {len(messages)}")

            # 如果有PDF内容，将其添加到系统消息中
            if pdf_chunks and len(pdf_chunks) > 0:
                logger.info(f"检测到 {len(pdf_chunks)} 个PDF块，添加到上下文中")
                messages = self._inject_pdf_content(messages, pdf_chunks)

            # 记录每条消息的类型
            self._log_messages(messages)

            # 获取模型
            model = self.model_service.get_chat_model(model_name)
            logger.info(f"模型初始化完成")

            # 导入工具
            from tools import tool_registry
            tools = tool_registry.get_all_tools()
            enabled_tools = [t for t in tool_registry._tools.values() if t.is_enabled()]
            logger.info(f"加载工具: {[t.name for t in enabled_tools]}")

            # 创建 Agent
            agent = create_agent(
                model=model,
                tools=tools,
            )
            logger.info("✅ Agent 创建成功")

            # 构建输入状态
            agent_input = {"messages": messages}

            # 流式处理
            full_response = ""
            final_messages_state = None

            logger.info(f"开始 Agent 流式生成...")

            # stream_mode=["messages", "values"]：
            # - messages: 负责给你吐字 (Token)
            # - values: 负责给你返回最新的完整消息列表 (State)
            # 创建同步生成器并异步迭代
            def sync_stream():
                """同步流式生成器"""
                nonlocal full_response
                for mode, data in agent.stream(agent_input, stream_mode=["messages", "values"]):
                    # mode 1: "messages" - 打字机模式 (逐 token)
                    if mode == "messages":
                        token, metadata = data  # data 包含 token 和元数据
                        if token.content:
                            content = token.content
                            full_response += content
                            yield {
                                'type': 'content_delta',
                                'content': content,
                                'timestamp': datetime.now().isoformat()
                            }

            # 使用 asyncio 来确保每次 yield 都让出控制权
            stream = sync_stream()
            for chunk in stream:
                yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                # 关键：让出控制权，允许 FastAPI 发送数据
                await asyncio.sleep(0)

            # 提取引用信息
            references = self.reference_service.extract_from_content(full_response, pdf_chunks) if pdf_chunks else []
            logger.info(f"提取到 {len(references)} 个引用")

            # 发送完成信号
            final_data = {
                "type": "message_complete",
                "full_content": full_response,
                "timestamp": datetime.now().isoformat(),
                "references": references
            }
            yield f"data: {json.dumps(final_data, ensure_ascii=False)}\n\n"

        except Exception as e:
            logger.error(f"Agent 流式响应生成失败: {e}")
            import traceback
            traceback.print_exc()
            error_data = {
                "type": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
            yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"

    def _inject_pdf_content(self, messages: List, pdf_chunks: List[Dict[str, Any]]) -> List:
        """注入 PDF 内容到最后一条用户消息"""
        if not messages:
            return messages

        pdf_content = "\n\n=== 参考文档内容 ===\n"
        for i, chunk in enumerate(pdf_chunks, 1):
            content = chunk.get("content", "")[:500]  # 限制长度
            source_info = chunk.get("metadata", {}).get("source_info", f"文档块 {i}")
            pdf_content += f"\n[{i}] {content}\n来源: {source_info}\n"

        pdf_content += "\n请在回答时引用相关内容，使用格式如 [1]、[2] 等。\n"

        # 添加到最后一条用户消息中
        if messages and isinstance(messages[-1], HumanMessage):
            if isinstance(messages[-1].content, str):
                messages[-1].content = messages[-1].content + pdf_content
                logger.info(f"已将PDF内容添加到用户消息中，总长度: {len(messages[-1].content)}")
            elif isinstance(messages[-1].content, list):
                messages[-1].content.append({"type": "text", "text": pdf_content})
                logger.info(f"已将PDF内容作为新块添加到用户消息中")

        return messages

    def _log_messages(self, messages: List):
        """记录消息信息"""
        for i, msg in enumerate(messages):
            if hasattr(msg, 'content'):
                if isinstance(msg.content, str):
                    logger.info(f"消息{i+1}: {type(msg).__name__} - 纯文本，长度: {len(msg.content)}")
                elif isinstance(msg.content, list):
                    logger.info(f"消息{i+1}: {type(msg).__name__} - 多模态，块数: {len(msg.content)}")
                    for j, block in enumerate(msg.content):
                        if isinstance(block, dict):
                            logger.info(f"   块{j+1}: {block.get('type', '未知')}")

    def get_knowledge_bases(self) -> List[Dict[str, Any]]:
        """获取知识库列表"""
        return [
            {
                "id": "default",
                "name": "默认知识库",
                "description": "通用知识库"
            },
            {
                "id": "technical",
                "name": "技术文档",
                "description": "技术相关文档库"
            }
        ]
