"""
测试 TavilySearch 工具
"""
import os
from dotenv import load_dotenv

# 设置 UTF-8 编码
import sys
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 加载环境变量
load_dotenv()

print("[CHECK] Checking environment...")
api_key = os.getenv("TAVILY_API_KEY")
if api_key:
    print(f"[OK] TAVILY_API_KEY configured (first 6 chars: {api_key[:6]}...)")
else:
    print("[ERROR] TAVILY_API_KEY not configured")
    exit(1)

print("\n[IMPORT] Importing TavilySearch...")
try:
    from langchain_tavily import TavilySearch
    print("[OK] TavilySearch imported successfully")
except ImportError as e:
    print(f"[ERROR] Import failed: {e}")
    print("[HINT] Please run: pip install langchain-tavily")
    exit(1)

print("\n[CREATE] Creating TavilySearch instance...")
try:
    web_search = TavilySearch(max_results=2)
    print("[OK] TavilySearch instance created successfully")
except Exception as e:
    print(f"[ERROR] Creation failed: {e}")
    exit(1)

print("\n[SEARCH] Executing search test...")
try:
    result = web_search.invoke("today date")
    print("[OK] Search successful!")
    print(f"\nResult type: {type(result)}")
    print(f"\nResult preview:")
    print(str(result)[:800])
except Exception as e:
    print(f"[ERROR] Search failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n[SUCCESS] All tests passed!")

