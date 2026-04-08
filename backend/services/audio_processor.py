import os
import tempfile
import base64
from typing import Dict, Any, Optional
from pathlib import Path
from http import HTTPStatus
from loguru import logger

# === 替换依赖 ===
# 移除 openai
import dashscope 
from pydub import AudioSegment
from moviepy import VideoFileClip
from config.settings import settings

class AudioProcessor:
    def __init__(self):
        # 替换原有的 OpenAI Client 初始化
        # 确保 config.py 中配置了 dashscope_api_key
        dashscope.api_key = settings.dashscope_api_key
        logger.info("✅ AudioProcessor 初始化完成 (引擎: Qwen3-ASR-Flash)")
    
    def process_audio_file(self, file_path: str, filename: str) -> Dict[str, Any]:
        """
        处理音频文件：转换格式、语音转文字
        (保持原函数逻辑，仅内部实现变更)
        """
        try:
            logger.info(f"开始处理音频文件: {filename}")
            
            # 检测文件类型
            file_ext = Path(filename).suffix.lower()
            logger.info(f"文件格式: {file_ext}")
            
            # 1. 转换为支持的音频格式 (此处会同时优化采样率为16k以适配Qwen)
            audio_path = self._convert_to_audio(file_path, file_ext)
            
            # 2. 语音转文字 (替换为 Qwen 调用)
            transcription = self._transcribe_audio(audio_path)
            
            # 清理临时转换的音频文件
            if audio_path != file_path and os.path.exists(audio_path):
                os.unlink(audio_path)
            
            # 3. 构造返回结果 (保持和你原来的字段一致)
            result = {
                "filename": filename,
                "transcription": transcription,
                "duration": self._get_audio_duration(file_path, file_ext),
                "format": file_ext
            }
            
            logger.info(f"✅ 音频处理完成: {len(transcription)} 字符")
            return result
            
        except Exception as e:
            logger.error(f"❌ 音频处理失败: {e}")
            raise Exception(f"音频处理失败: {str(e)}")
    
    def _convert_to_audio(self, file_path: str, file_ext: str) -> str:
        """
        将视频/音频转换为适配 Qwen 的 WAV 格式 (16000Hz, 单声道)
        """
        # 定义临时输出路径
        try:
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                output_path = temp_file.name

            # A. 如果是视频文件 -> 提取音频
            if file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                logger.info("🎬 检测到视频文件，提取音频并重采样...")
                video = VideoFileClip(file_path)
                # 直接写出为 16kHZ 单声道
                video.audio.write_audiofile(
                    output_path, 
                    fps=16000, 
                    nbytes=2, 
                    codec='pcm_s16le', 
                    verbose=False, 
                    logger=None
                )
                video.close()
                return output_path
            
            # B. 如果是音频文件 -> 统一转换为 16k wav
            else:
                logger.info(f"🔄 优化音频格式 (16kHZ/Mono)...")
                audio = AudioSegment.from_file(file_path)
                # 关键：Qwen 模型最佳实践是 16k 采样率 + 单声道
                audio = audio.set_frame_rate(16000).set_channels(1)
                audio.export(output_path, format="wav")
                return output_path

        except Exception as e:
            logger.warning(f"格式转换失败: {e}, 尝试直接使用原文件")
            return file_path
    
    def _transcribe_audio(self, audio_path: str) -> str:
        """
        使用阿里 Qwen3-ASR 进行语音转文字
        (替代原有的 OpenAI Whisper 逻辑)
        """
        logger.info("🗣️ 调用 Qwen3-ASR 开始转写...")
        
        # Windows 路径兼容性处理
        abs_path = os.path.abspath(audio_path).replace("\\", "/")
        local_file_url = f"file://{abs_path}"
        
        # 构造请求消息
        messages = [
            {
                "role": "system",
                "content": [{"text": "你是一个语音转写助手。"}]
            },
            {
                "role": "user",
                "content": [{"audio": local_file_url}]
            }
        ]

        try:
            # 调用 DashScope SDK
            response = dashscope.MultiModalConversation.call(
                model="qwen3-asr-flash",
                messages=messages,
                result_format="message"
            )
            
            if response.status_code == HTTPStatus.OK:
                if hasattr(response, 'output') and response.output.choices:
                    content_list = response.output.choices[0].message.content
                    transcript_text = ""
                    for item in content_list:
                        if "text" in item:
                            transcript_text += item["text"]
                    logger.info(f"📝 转写成功，长度: {len(transcript_text)}")
                    return transcript_text
                else:
                    return ""
            else:
                error_msg = f"Qwen API Error: {response.code} - {response.message}"
                logger.error(error_msg)
                raise Exception(error_msg)
        
        except Exception as e:
            logger.error(f"转写请求异常: {str(e)}")
            raise e
    
    def _get_audio_duration(self, file_path: str, file_ext: str) -> float:
        """
        获取音频时长（秒）
        (保持原代码逻辑不变)
        """
        try:
            if file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                video = VideoFileClip(file_path)
                duration = video.duration
                video.close()
                return duration
            else:
                audio = AudioSegment.from_file(file_path)
                return len(audio) / 1000.0
        except Exception as e:
            logger.warning(f"⚠️ 无法获取音频时长: {e}")
            return 0.0

    def process_audio_base64(self, base64_data: str, filename: str) -> Dict[str, Any]:
        """
        处理base64编码的音频数据
        (保持原代码逻辑不变)
        """
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as temp_file:
            # 这里需要处理一下 data URI scheme，以防传入包含 header 的 base64
            if ',' in base64_data:
                base64_data = base64_data.split(',')[1]
            
            audio_data = base64.b64decode(base64_data)
            temp_file.write(audio_data)
            temp_file_path = temp_file.name
        
        try:
            # 复用上面的 process_audio_file
            result = self.process_audio_file(temp_file_path, filename)
            return result
        finally:
            if os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except Exception:
                    pass

