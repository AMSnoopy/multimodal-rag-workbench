#!/usr/bin/env python3
"""
API 测试 - 测试各个 API 接口
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def test_conversations_api():
    """测试对话管理 API"""
    print("🧪 测试对话管理 API...")

    # 测试获取对话列表
    response = requests.get(f"{BASE_URL}/api/conversations")
    print(f"GET /api/conversations - {response.status_code}")
    if response.status_code == 200:
        conversations = response.json()
        print(f"  对话数量: {len(conversations)}")

    # 测试创建对话
    response = requests.post(f"{BASE_URL}/api/conversations", json={"title": "测试对话"})
    print(f"POST /api/conversations - {response.status_code}")
    if response.status_code == 200:
        conv = response.json()
        conv_id = conv["id"]
        print(f"  创建对话: {conv_id}")

        # 测试添加消息
        response = requests.post(
            f"{BASE_URL}/api/conversations/{conv_id}/messages",
            json={
                "role": "user",
                "contentBlocks": [{"type": "text", "content": "测试消息"}],
                "references": []
            }
        )
        print(f"POST /api/conversations/{conv_id}/messages - {response.status_code}")

        # 测试获取对话详情
        response = requests.get(f"{BASE_URL}/api/conversations/{conv_id}")
        print(f"GET /api/conversations/{conv_id} - {response.status_code}")


def test_system_api():
    """测试系统 API"""
    print("\n🧪 测试系统 API...")

    # 测试健康检查
    response = requests.get(f"{BASE_URL}/")
    print(f"GET / - {response.status_code}")
    if response.status_code == 200:
        print(f"  {response.json()}")

    # 测试获取模型列表
    response = requests.get(f"{BASE_URL}/api/models")
    print(f"GET /api/models - {response.status_code}")


if __name__ == "__main__":
    print("=" * 50)
    print("🚀 开始 API 测试")
    print("=" * 50)

    try:
        test_system_api()
        test_conversations_api()
        print("\n✅ 所有测试完成")
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保后端服务正在运行")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
