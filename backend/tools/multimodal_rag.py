"""多模态文档检索工具 - 支持图文混合检索"""
import os
from typing import Any, Optional, List
from pathlib import Path
from loguru import logger

try:
    from llama_index.core import Settings, StorageContext, load_index_from_storage
    from llama_index.core.embeddings import MultiModalEmbedding
    from llama_index.core.schema import ImageType
    from llama_index.llms.langchain import LangChainLLM
    LLAMA_INDEX_AVAILABLE = True
except ImportError:
    LLAMA_INDEX_AVAILABLE = False
    MultiModalEmbedding = object
    logger.warning("llama-index 未安装，paper_search 工具将不可用")
    logger.info("安装方法: pip install llama-index dashscope")

from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from config.settings import settings
from .base import BaseTool


class DashScopeMultiModalEmbedding(MultiModalEmbedding):
    """
    适配阿里百炼最新 Qwen3-VL-Embedding 模型
    """
    def __init__(self, api_key: str, model_name: str = "qwen3-vl-embedding"):
        super().__init__(model_name=model_name)
        # 设置环境变量
        os.environ["DASHSCOPE_API_KEY"] = api_key

    def _get_dashscope(self):
        """获取 dashscope 实例"""
        try:
            import dashscope
            return dashscope
        except ImportError:
            logger.warning("dashscope 未安装")
            return None

    # --- 通用调用逻辑 (私有方法) ---
    def _call_api(self, input_data: list) -> List[float]:
        """
        统一处理 API 调用与结果解析
        input_data 示例: [{'text': 'hello'}] 或 [{'image': 'file://...'}]
        """
        dashscope = self._get_dashscope()
        if not dashscope:
            return [0.0] * 1536

        try:
            from http import HTTPStatus
            resp = dashscope.MultiModalEmbedding.call(
                model=self.model_name,
                input=input_data
            )

            if resp.status_code == HTTPStatus.OK:
                # 适配新版返回结构: output -> embeddings -> [0] -> embedding
                if 'embeddings' in resp.output and len(resp.output['embeddings']) > 0:
                    return resp.output['embeddings'][0]['embedding']
                else:
                    logger.warning(f"⚠️ API 返回结果为空: {resp}")
                    return [0.0] * 1536
            else:
                logger.warning(f"⚠️ API 调用失败: {resp.message}")
                return [0.0] * 1536
        except Exception as e:
            logger.warning(f"⚠️ 网络或处理异常: {e}")
            return [0.0] * 1536

    # --- 1. 图片向量化 ---
    def _get_image_embedding(self, img_file_path: ImageType) -> List[float]:
        # 必须转换为绝对路径并加 file:// 前缀
        abs_path = Path(img_file_path).absolute()
        input_data = [{'image': f"file://{abs_path}"}]
        return self._call_api(input_data)

    # --- 2. 文档文本向量化 ---
    def _get_text_embedding(self, text: str) -> List[float]:
        input_data = [{'text': text}]
        return self._call_api(input_data)

    # --- 3. 查询文本向量化 ---
    def _get_query_embedding(self, query: str) -> List[float]:
        input_data = [{'text': query}]
        return self._call_api(input_data)

    # --- 4. 异步方法 ---
    async def _aget_image_embedding(self, img_file_path: ImageType) -> List[float]:
        return self._get_image_embedding(img_file_path)

    async def _aget_text_embedding(self, text: str) -> List[float]:
        return self._get_text_embedding(text)

    async def _aget_query_embedding(self, query: str) -> List[float]:
        return self._get_query_embedding(query)


class DocumentQueryInput(BaseModel):
    """文档查询输入参数"""
    query: str = Field(description="关于论文或文档的问题，例如：'ResNest的整体架构包含哪几个核心层？'或'论文中提到的注意力机制是如何实现的？'")
    top_k: int = Field(default=2, description="返回最相关的文本段落数量，默认2")
    image_top_k: int = Field(default=1, description="返回最相关的图片数量，默认1")


class MultiModalRAGTool(BaseTool):
    """
    多模态文档检索工具

    从本地向量索引中检索相关文档和图片
    支持论文、技术文档等图文混合内容的智能检索
    """

    # 索引存储目录
    PERSIST_DIR = "storage_qwen_vl"

    @property
    def index_path(self) -> Path:
        # 获取索引路径
        # backend/ -> ../data/storage_qwen_vl
        cwd = Path.cwd()
        index_path = cwd.parent / "data" / self.PERSIST_DIR
        return index_path.resolve()

    @property
    def name(self) -> str:
        return "论文检索_search"

    @property
    def description(self) -> str:
        return """检索已索引的本地论文和技术文档库中的内容。系统已经索引了多篇论文PDF，可以直接查询，无需用户上传文件。

重要提示：当用户询问"论文中..."、"文档中..."、"文章中..."等问题时，必须使用此工具检索已索引的论文库，不要要求用户上传文件。

可检索的内容类型：
- 论文中的架构设计和技术细节（如 ResNest 架构、注意力机制等）
- 算法原理和数学公式
- 实验结果和数据分析
- 模型架构图和流程图
- 代码实现和配置参数

典型用户问题（必须使用此工具）：
- "论文中提到的注意力机制是如何实现的？"
- "ResNest的整体架构包含哪几个核心层？"
- "文档中关于模型训练的配置是什么？"
- "论文里的损失函数是什么？"
- "文章中提到的数据集有多大？"
- "ResNest架构有什么特点？"

注意：直接使用此工具检索已索引的内容即可，无需指定论文标题或上传文件。
"""

    def is_enabled(self) -> bool:
        """检查工具是否可用"""
        if not LLAMA_INDEX_AVAILABLE:
            logger.warning("[论文检索_search] llama-index 未安装，工具已禁用")
            logger.info("[论文检索_search] 安装方法: pip install llama-index dashscope")
            return False

        # 检查索引目录是否存在
        index_exists = self.index_path.exists()
        logger.info(f"[论文检索_search] 索引路径: {self.index_path}")
        logger.info(f"[论文检索_search] 索引存在: {index_exists}")

        if not index_exists:
            logger.warning(f"[论文检索_search] 索引目录不存在: {self.index_path}")
            return False

        logger.info(f"[论文检索_search] 工具已启用")
        return True

    def get_tool(self) -> Any:
        """返回 LangChain 工具实例"""
        if not self.is_enabled():
            raise RuntimeError("MultiModalRAG 工具不可用，请检查索引目录是否存在")

        try:
            tool = StructuredTool.from_function(
                func=self._query_documents,
                name=self.name,
                description=self.description,
                args_schema=DocumentQueryInput
            )
            logger.info(f"✅ {self.name} 工具初始化成功")
            return tool
        except Exception as e:
            logger.error(f"❌ {self.name} 工具初始化失败: {e}")
            raise

    def _load_index(self):
        """加载本地向量索引"""
        try:
            # 构建绝对路径
            index_path = self.index_path

            if not index_path.exists():
                raise FileNotFoundError(f"索引目录不存在: {index_path}")

            logger.info(f"📂 加载本地索引: {index_path}")

            # 初始化 Embedding 模型
            embed_model = DashScopeMultiModalEmbedding(
                api_key=settings.dashscope_api_key
            )

            # 设置 LLM（使用与 chat 相同的配置）
            from langchain_openai import ChatOpenAI
            llm = ChatOpenAI(
                base_url=settings.dashscope_base_url,
                model=settings.dashscope_model,
                api_key=settings.dashscope_api_key
            )
            Settings.llm = LangChainLLM(llm=llm)

            # 加载存储上下文
            storage_context = StorageContext.from_defaults(persist_dir=str(index_path))

            # 加载索引
            from llama_index.core.indices.multi_modal import MultiModalVectorStoreIndex
            index = load_index_from_storage(
                storage_context,
                embed_model=embed_model,
                image_embed_model=embed_model
            )

            logger.info("✅ 索引加载完成")
            return index

        except Exception as e:
            logger.error(f"❌ 索引加载失败: {e}")
            raise

    def _query_documents(self, query: str, top_k: int = 2, image_top_k: int = 1) -> str:
        """
        查询文档并返回相关内容

        Args:
            query: 查询问题
            top_k: 返回最相关的文本段落数
            image_top_k: 返回最相关的图片数

        Returns:
            检索结果文本
        """
        try:
            logger.info(f"🔍 查询文档: {query}")

            # 加载索引
            index = self._load_index()

            # 创建查询引擎
            query_engine = index.as_query_engine(
                similarity_top_k=top_k,
                image_similarity_top_k=image_top_k
            )

            # 执行查询
            response = query_engine.query(query)

            logger.info(f"📦 检索到 {len(response.source_nodes)} 个节点")

            # 构建结果
            result_parts = [f"📚 论文检索结果：\n"]

            # 分类处理文本和图片节点
            text_nodes = []
            image_nodes = []
            image_paths = []

            for node_with_score in response.source_nodes:
                node = node_with_score.node
                score = node_with_score.score

                # 检查是否是图片节点
                if hasattr(node, 'image_path') and node.image_path:
                    image_nodes.append((node, score))
                    image_paths.append(node.image_path)
                # 文本节点
                elif hasattr(node, 'text'):
                    text_nodes.append((node, score))

            # 添加 LLM 生成的答案
            if response.response:
                result_parts.append(f"\n💡 AI 解答:\n{response.response}\n")

            # 添加文本内容
            if text_nodes:
                result_parts.append("\n📝 相关文本段落：\n")
                for i, (node, score) in enumerate(text_nodes[:top_k], 1):
                    text_preview = node.text[:300]
                    result_parts.append(f"\n{i}. [相似度: {score:.4f}]\n   {text_preview}...")
                    if hasattr(node, 'metadata') and node.metadata:
                        file_name = node.metadata.get('file_name', node.metadata.get('source', '未知文档'))
                        page = node.metadata.get('page_label', '')
                        page_info = f" (第{page}页)" if page else ""
                        result_parts.append(f"   📄 来源: {file_name}{page_info}")

            # 添加图片信息
            if image_nodes or image_paths:
                result_parts.append(f"\n\n🖼️ 相关图片: {len(image_nodes)} 张\n")
                for i, (img_path, (node, score)) in enumerate(zip(image_paths[:image_top_k], image_nodes[:image_top_k]), 1):
                    # 转换为可访问的 URL
                    try:
                        # 获取图片文件名
                        img_filename = Path(img_path).name
                        # 使用图片 API 路径
                        img_url = f"/api/images/{img_filename}"
                        result_parts.append(f"{i}. ![相关图片 {i}]({img_url})")
                        result_parts.append(f"   *[相似度: {score:.4f}]*")
                    except Exception as e:
                        logger.warning(f"处理图片路径失败: {e}")
                        result_parts.append(f"{i}. 📷 {Path(img_path).name} [相似度: {score:.4f}]")

                result_parts.append("\n💡 提示: 图片已包含在检索上下文中，可以基于图片内容回答问题")

            return "\n".join(result_parts)

        except Exception as e:
            logger.error(f"❌ 文档查询失败: {e}")
            import traceback
            traceback.print_exc()
            return f"查询文档时出错: {str(e)}\n\n提示：请确保索引目录 {self.PERSIST_DIR} 存在且包含有效的向量索引。"
