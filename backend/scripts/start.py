#!/usr/bin/env python3
"""
多模态 RAG 工作台后端启动脚本
"""

import os
import sys
from pathlib import Path

# 添加当前目录到 Python 路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))


def check_environment():
    """检查环境配置"""
    print("🔍 检查环境配置...")
    
    # 检查 .env 文件
    env_file = current_dir / ".env"
    if not env_file.exists():
        print("⚠️  未找到 .env 文件，使用默认配置")
        print("💡 建议创建 .env 文件并配置 OPENAI_API_KEY")
    
    # 检查 OpenAI API Key
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("⚠️  未配置 DASHSCOPE_API_KEY")
        print("💡 请在 .env 文件中设置: DASHSCOPE_API_KEY=your_api_key")
    else:
        print(f"✅ DashScope API Key 已配置 (前6位: {api_key[:6]}...)")
    
    # 检查日志目录
    logs_dir = current_dir / "logs"
    if not logs_dir.exists():
        logs_dir.mkdir(exist_ok=True)
        print(f"📁 创建日志目录: {logs_dir}")
    
    print("✅ 环境检查完成\n")

def install_dependencies():
    """检查并安装依赖"""
    print("📦 检查依赖包...")

    required_packages = {
        'fastapi': 'FastAPI',
        'uvicorn': 'Uvicorn',
        'langchain': 'LangChain',
        'langchain_openai': 'LangChain OpenAI',
        'langchain_tavily': 'Tavily Search (可选)',
        'llama_index': 'LlamaIndex (可选)',
    }

    missing = []
    for module, name in required_packages.items():
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            if '可选' in name:
                print(f"  ⚠️  {name} - 未安装 (部分功能将不可用)")
            else:
                print(f"  ❌ {name} - 缺失")
                missing.append(name)

    if missing:
        print(f"\n❌ 缺少必需的依赖包: {', '.join(missing)}")
        print("💡 请运行: pip install -r requirements.txt")
        return False

    print("\n✅ 主要依赖包已安装")
    return True

def main():
    """主函数"""
    print("启动多模态 RAG 工作台后端服务")
    print("=" * 50)

    # 检查环境
    check_environment()

    # 检查依赖
    if not install_dependencies():
        sys.exit(1)

    # 检查当前 Python 环境
    print(f"当前 Python: {sys.executable}")
    print(f"Python 版本: {sys.version.split()[0]}")

    # 提示：如果需要使用 conda 环境
    import shutil
    conda_path = shutil.which("conda")
    if conda_path and "anaconda" in sys.executable.lower():
        print(f"检测到 Anaconda 环境")

    # 启动服务
    print("\n启动 FastAPI 服务...")
    print("API 文档: http://localhost:8000/docs")
    print("流式聊天: http://localhost:8000/api/chat/stream")
    print("停止服务: Ctrl+C")
    print("-" * 50)

    try:
        # 使用 uvicorn 命令行方式启动
        import subprocess

        cmd = [
            sys.executable,
            "-m", "uvicorn",
            "main:app",
            "--host", "localhost",
            "--port", "8000"
        ]

        print(f"执行命令: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)

    except KeyboardInterrupt:
        print("\n服务已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        print(f"\n提示：")
        print(f"1. 确保在正确的环境中运行（建议使用 conda activate agent）")
        print(f"2. 或直接运行: python -m uvicorn main:app --host localhost --port 8000 --reload")
        sys.exit(1)

if __name__ == "__main__":
    main() 