"""引用提取服务"""
import re
from typing import List, Dict, Any
from loguru import logger


class ReferenceService:
    """引用提取服务"""

    @staticmethod
    def extract_from_content(content: str, pdf_chunks: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        从AI回答内容中提取引用信息

        Args:
            content: AI回答内容
            pdf_chunks: PDF文档块信息

        Returns:
            引用信息列表
        """
        references = []

        # 查找所有的引用标记 [1], [2], etc.
        reference_pattern = r'\[(\d+)\]'
        matches = re.findall(reference_pattern, content)

        if matches and pdf_chunks:
            for match in matches:
                ref_num = int(match)
                if ref_num <= len(pdf_chunks):
                    chunk = pdf_chunks[ref_num - 1]  # 索引从0开始
                    reference = {
                        "id": ref_num,
                        "text": chunk.get("content", "")[:200] + "..." if len(chunk.get("content", "")) > 200 else chunk.get("content", ""),
                        "source": chunk.get("metadata", {}).get("source", "未知来源"),
                        "page": chunk.get("metadata", {}).get("page_number", 1),
                        "chunk_id": chunk.get("metadata", {}).get("chunk_id", 0),
                        "source_info": chunk.get("metadata", {}).get("source_info", "未知来源")
                    }
                    references.append(reference)

        logger.info(f"提取到 {len(references)} 个引用")
        return references
