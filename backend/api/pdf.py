"""PDF 处理接口"""
import base64
import json
from typing import Dict, Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from loguru import logger

from services.pdf_processor import PDFProcessor

router = APIRouter(prefix="/api/pdf", tags=["pdf"])
pdf_processor = PDFProcessor()


@router.post("/process")
async def process_pdf_stream(file_data: Dict[str, Any]):
    """
    流式处理PDF文档
    """
    try:
        # 提取请求数据
        content = file_data.get("content", "")  # base64编码的PDF内容
        filename = file_data.get("filename", "document.pdf")

        if not content:
            raise HTTPException(status_code=400, detail="缺少PDF内容")

        # 解码base64数据
        try:
            pdf_bytes = base64.b64decode(content.split(',')[-1])  # 去除data:application/pdf;base64,前缀
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"PDF数据解码失败: {str(e)}")

        logger.info(f"开始处理PDF: {filename}, 大小: {len(pdf_bytes)} bytes")

        # 定义流式响应生成器
        async def generate_pdf_stream():
            try:
                async for chunk in pdf_processor.process_pdf_stream(pdf_bytes, filename):
                    chunk_data = json.dumps(chunk, ensure_ascii=False)
                    yield f"data: {chunk_data}\n\n"

                    # 如果是错误，立即结束
                    if chunk.get("type") == "error":
                        break

            except Exception as e:
                logger.error(f"PDF流式处理失败: {str(e)}")
                error_chunk = json.dumps({
                    "type": "error",
                    "error": f"处理过程中出错: {str(e)}"
                }, ensure_ascii=False)
                yield f"data: {error_chunk}\n\n"

            yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate_pdf_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Access-Control-Allow-Origin": "*",
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF处理端点出错: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pages")
async def extract_pdf_pages(file_data: Dict[str, Any]):
    """
    提取PDF页面为图像（用于多模态处理）
    """
    try:
        content = file_data.get("content", "")
        max_pages = file_data.get("max_pages", 3)

        if not content:
            raise HTTPException(status_code=400, detail="缺少PDF内容")

        # 解码PDF数据
        try:
            pdf_bytes = base64.b64decode(content.split(',')[-1])
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"PDF数据解码失败: {str(e)}")

        logger.info(f"提取PDF页面图像，最多 {max_pages} 页")

        # 提取页面图像
        page_images = await pdf_processor.extract_pdf_pages_as_images(pdf_bytes, max_pages)

        return {
            "success": True,
            "total_pages": len(page_images),
            "images": page_images
        }

    except Exception as e:
        logger.error(f"PDF页面提取失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
