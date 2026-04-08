"""多模态 RAG 工作台 API - 主入口"""
from dotenv import load_dotenv
from loguru import logger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 本地配置
from config.settings import settings
from api.router import register_routers

# 加载环境变量
load_dotenv(override=True)

# 配置日志
logger.add(settings.log_file, rotation="500 MB", level=settings.log_level)

# 创建应用
app = FastAPI(
    title="多模态 RAG 工作台 API",
    description="基于 LangChain 1.0 的智能对话 API (支持 Agent 工具调用)",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化数据库
try:
    from database import init_database
    init_database()
    logger.info("✅ 数据库初始化成功")
except Exception as e:
    logger.error(f"❌ 数据库初始化失败: {e}")

# 初始化工具系统
try:
    from tools import init_tools
    init_tools()
    logger.info("✅ 工具系统初始化成功")
except Exception as e:
    logger.warning(f"⚠️ 工具系统初始化失败: {e}")

# 注册路由
register_routers(app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower()
    )
