import sys
sys.path.insert(0, '.')

from dotenv import load_dotenv
load_dotenv()

# 直接导入并测试
from pathlib import Path
from loguru import logger

try:
    from llama_index.core import Settings, StorageContext, load_index_from_storage
    from llama_index.core.embeddings import MultiModalEmbedding
    from llama_index.llms.langchain import LangChainLLM
    from langchain_openai import ChatOpenAI
    print("✅ 导入成功")

    # 获取索引路径
    cwd = Path.cwd()
    index_path = (cwd.parent / "data" / "storage_qwen_vl").resolve()
    print(f"索引路径: {index_path}")
    print(f"索引存在: {index_path.exists()}")

    if not index_path.exists():
        print("❌ 索引目录不存在")
        sys.exit(1)

    # 加载索引
    print("开始加载索引...")
    storage_context = StorageContext.from_defaults(persist_dir=str(index_path))

    # 设置 LLM
    llm = ChatOpenAI(
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model="qwen3.5-plus",
        api_key=os.getenv("DASHSCOPE_API_KEY")
    )
    Settings.llm = LangChainLLM(llm=llm)

    # 定义简单的 Embedding 类
    import os
    from typing import List
    from llama_index.core.schema import ImageType

    class SimpleEmbedding(MultiModalEmbedding):
        def __init__(self):
            super().__init__(model_name="text-embedding-v3")
            import dashscope
            dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")

        def _get_image_embedding(self, img_file_path: ImageType) -> List[float]:
            return [0.0] * 1024

        def _get_text_embedding(self, text: str) -> List[float]:
            import dashscope
            from http import HTTPStatus
            resp = dashscope.TextEmbedding.call(
                model="text-embedding-v3",
                input=text
            )
            if resp.status_code == HTTPStatus.OK:
                return resp.output['embeddings'][0]['embedding']
            return [0.0] * 1024

        def _get_query_embedding(self, query: str) -> List[float]:
            return self._get_text_embedding(query)

        async def _aget_image_embedding(self, img_file_path: ImageType) -> List[float]:
            return self._get_image_embedding(img_file_path)

        async def _aget_text_embedding(self, text: str) -> List[float]:
            return self._get_text_embedding(text)

        async def _aget_query_embedding(self, query: str) -> List[float]:
            return self._get_query_embedding(query)

    embed_model = SimpleEmbedding()

    from llama_index.core.indices.multi_modal import MultiModalVectorStoreIndex
    index = load_index_from_storage(
        storage_context,
        embed_model=embed_model,
        image_embed_model=embed_model
    )

    print("✅ 索引加载成功")

    # 测试查询
    query_engine = index.as_query_engine(
        similarity_top_k=2,
        image_similarity_top_k=1
    )

    response = query_engine.query("ResNest的整体架构包含哪几个核心层？")

    print(f"\n查询结果:")
    print(response.response)

    print(f"\n检索到的节点数: {len(response.source_nodes)}")

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
