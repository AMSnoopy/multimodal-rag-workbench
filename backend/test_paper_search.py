import sys
sys.path.insert(0, '.')

from pathlib import Path
from tools.multimodal_rag import MultiModalRAGTool

print("Testing paper_search tool...")
tool = MultiModalRAGTool()
print(f"Tool name: {tool.name}")
print(f"Tool enabled: {tool.is_enabled()}")
print(f"Index path: {tool.index_path}")
print(f"Index exists: {tool.index_path.exists()}")

if tool.is_enabled():
    print("\n[OK] Tool is enabled and ready to use!")
else:
    print("\n[ERROR] Tool is disabled")
    print("Please ensure llama-index is installed in the conda agent environment")
