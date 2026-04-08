"""音频处理接口"""
import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File
from loguru import logger

router = APIRouter(prefix="/api/audio", tags=["audio"])

# 初始化音频处理器
try:
    from services.audio_processor import AudioProcessor
    audio_processor = AudioProcessor()
    logger.info("✅ 音频处理器初始化成功")
except ImportError as e:
    logger.warning(f"⚠️ 音频处理器导入失败: {e}")
    audio_processor = None


@router.post("/process")
async def process_audio(file: UploadFile = File(...)):
    """处理音频文件，进行语音转文字"""

    if not audio_processor:
        raise HTTPException(status_code=500, detail="音频处理器未初始化，请检查依赖")

    try:
        logger.info(f"🎙️ 开始处理音频: {file.filename}")

        # 检查文件类型
        allowed_types = {
            'audio/mpeg', 'audio/mp3', 'audio/wav', 'audio/flac', 'audio/m4a', 'audio/ogg',
            'video/mp4', 'video/avi', 'video/mov', 'video/mkv', 'video/webm'
        }

        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail=f"不支持的文件类型: {file.content_type}")

        # 创建临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        try:
            # 处理音频
            result = audio_processor.process_audio_file(temp_file_path, file.filename)

            logger.info(f"音频处理成功: {file.filename}")
            return {
                "success": True,
                "filename": result["filename"],
                "transcription": result["transcription"],
                "duration": result["duration"],
                "format": result["format"]
            }

        finally:
            # 清理临时文件
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)

    except Exception as e:
        logger.error(f"音频处理失败: {e}")
        raise HTTPException(status_code=500, detail=f"音频处理失败: {str(e)}")
