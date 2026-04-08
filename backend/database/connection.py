"""
数据库连接和会话管理
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from models.database_models import Base
import os

# 数据库文件路径
DB_DIR = "data"
DB_FILE = os.path.join(DB_DIR, "conversations.db")
# Windows 路径兼容
DATABASE_URL = f"sqlite:///{DB_FILE}"

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite 特定配置
    echo=False  # 设为 True 可以看到执行的 SQL 语句
)

# 创建 Session 工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_database():
    """
    初始化数据库
    创建 data 目录（如果不存在）并创建所有表
    """
    # 确保 data 目录存在
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        print(f"✅ 创建数据库目录: {DB_DIR}")

    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print(f"✅ 数据库初始化完成: {DB_FILE}")


def get_db() -> Session:
    """
    获取数据库会话
    用于依赖注入
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session() -> Session:
    """
    获取数据库会话（直接调用方式）
    用于非 FastAPI 依赖注入的场景
    """
    return SessionLocal()
