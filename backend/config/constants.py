"""
常量定义
"""

# API 版本
API_VERSION = "1.0.0"

# 数据库配置
DB_DIR = "data"
DB_FILE = "conversations.db"

# 日志配置
LOG_DIR = "logs"
LOG_FORMAT = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>"

# 支持的文件类型
ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/gif", "image/webp"]
ALLOWED_AUDIO_TYPES = ["audio/mpeg", "audio/mp3", "audio/wav", "audio/flac", "audio/m4a", "audio/ogg"]
ALLOWED_PDF_TYPES = ["application/pdf"]

# 最大文件大小 (MB)
MAX_IMAGE_SIZE = 10
MAX_AUDIO_SIZE = 50
MAX_PDF_SIZE = 100
