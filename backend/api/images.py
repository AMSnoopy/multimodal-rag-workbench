"""图片 API - 提供检索到的图片访问"""
import os
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from loguru import logger

router = APIRouter(prefix="/api/images", tags=["images"])


@router.get("/{filename}")
async def get_image(filename: str):
    """
    通过文件名获取图片

    Args:
        filename: 图片文件名（如 20fbcaee49dc3e5becb317218eec8935dd030c705cf187822775e32cf0c97ff6.jpg）

    Returns:
        图片文件
    """
    # 图片存储在 data/pdf-MD文件/images/ 目录
    # 从 backend 目录获取 data 目录的绝对路径
    backend_dir = Path(__file__).parent.parent
    images_dir = backend_dir.parent / "data" / "pdf-MD文件" / "images"

    image_path = images_dir / filename

    logger.info(f"请求图片: {filename}")
    logger.info(f"图片目录: {images_dir}")
    logger.info(f"完整路径: {image_path}")
    logger.info(f"文件存在: {image_path.exists()}")

    if image_path.exists():
        return FileResponse(image_path)

    logger.warning(f"图片未找到: {filename}")
    raise HTTPException(status_code=404, detail=f"图片未找到: {filename}")
