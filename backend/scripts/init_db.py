#!/usr/bin/env python3
"""
数据库初始化脚本
用于初始化数据库和创建示例数据
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import init_database
from loguru import logger


def main():
    """主函数"""
    print("=" * 50)
    print("🚀 初始化数据库")
    print("=" * 50)

    try:
        init_database()
        print("\n✅ 数据库初始化成功！")
    except Exception as e:
        print(f"\n❌ 数据库初始化失败: {e}")
        logger.error(f"数据库初始化失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
