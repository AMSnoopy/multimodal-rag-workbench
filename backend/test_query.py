import sys
sys.path.insert(0, '.')

from dotenv import load_dotenv
load_dotenv()

from tools.multimodal_rag import MultiModalRAGTool

print("Testing paper_search query...")
tool = MultiModalRAGTool()

try:
    result = tool._query_documents("ResNest架构", top_k=1, image_top_k=1)
    print("\n[SUCCESS] Query result:")
    print(result[:1000])
except Exception as e:
    print(f"\n[ERROR] Query failed: {e}")
    import traceback
    traceback.print_exc()
