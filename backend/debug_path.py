from pathlib import Path
import sys
sys.path.insert(0, '.')

# 测试路径
cwd = Path.cwd()
print(f"Current dir: {cwd}")
print(f"Parent dir: {cwd.parent}")

# 新的工具代码中的路径计算
index_path = (cwd.parent / 'data' / 'storage_qwen_vl').resolve()
print(f"\nNew tool index path: {index_path}")
print(f"Exists: {index_path.exists()}")

# 检查 data 目录
data_dir = cwd.parent / 'data'
if data_dir.exists():
    print(f"\ndata dir exists: {data_dir}")
    print(f"data dir contents:")
    for item in data_dir.iterdir():
        print(f"  {item.name}")
        if item.name == 'storage_qwen_vl':
            print(f"    Index found!")
else:
    print(f"\ndata dir not exists: {data_dir}")
    print(f"Checking what's in parent dir:")
    for item in cwd.parent.iterdir():
        print(f"  {item.name}")
