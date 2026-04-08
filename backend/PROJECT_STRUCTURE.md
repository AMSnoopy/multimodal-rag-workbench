# 后端项目结构说明

## 📁 目录结构

```
backend/
├── main.py                    # FastAPI 主入口
│
├── config/                    # 配置模块
│   ├── __init__.py
│   ├── settings.py           # 应用配置（从环境变量读取）
│   └── constants.py          # 常量定义
│
├── database/                  # 数据库模块
│   ├── __init__.py
│   ├── connection.py         # 数据库连接和会话管理
│   └── operations.py         # 数据库操作封装
│
├── api/                       # API 路由层
│   ├── __init__.py
│   ├── router.py             # 路由注册器
│   ├── chat.py               # 聊天 API
│   ├── audio.py              # 音频处理 API
│   ├── pdf.py                # PDF 处理 API
│   ├── conversations.py      # 对话管理 API
│   └── system.py             # 系统 API
│
├── services/                  # 业务逻辑层
│   ├── __init__.py
│   ├── chat_service.py       # 聊天服务
│   ├── audio_processor.py    # 音频处理器
│   ├── pdf_processor.py      # PDF 处理器
│   ├── model_service.py      # 模型服务
│   └── reference_service.py  # 引用服务
│
├── models/                    # 数据模型层
│   ├── __init__.py
│   ├── database_models.py    # SQLAlchemy ORM 模型
│   ├── schemas.py            # Pydantic 模型
│   └── messages.py           # 消息转换工具
│
├── tools/                     # 工具层（Agent 工具）
│   ├── __init__.py
│   ├── base.py               # 工具基类
│   ├── registry.py           # 工具注册器
│   └── web_search.py         # 网络搜索工具
│
├── utils/                     # 工具函数
│   ├── __init__.py
│   └── callbacks.py          # 回调函数
│
├── scripts/                   # 脚本目录
│   ├── __init__.py
│   ├── start.py              # 启动脚本
│   └── init_db.py            # 数据库初始化脚本
│
├── tests/                     # 测试目录
│   ├── __init__.py
│   ├── test_api.py           # API 测试
│   └── test_streaming_chat.py # 流式聊天测试
│
├── data/                      # 数据目录
│   └── conversations.db      # SQLite 数据库
│
├── logs/                      # 日志目录
│   └── app.log               # 应用日志
│
└── figures/                   # 图片输出目录
```

## 🔧 模块说明

### 1. config/ - 配置模块
- **settings.py**: 使用 Pydantic 管理应用配置，从环境变量和 .env 文件读取
- **constants.py**: 定义应用常量（API 版本、文件类型等）

### 2. database/ - 数据库模块
- **connection.py**: 数据库连接、会话管理和初始化
- **operations.py**: 常用数据库操作封装（创建对话、添加消息等）

### 3. api/ - API 路由层
处理 HTTP 请求和响应，不包含业务逻辑
- **router.py**: 注册所有路由到 FastAPI 应用
- 各模块文件: 实现具体的 API 端点

### 4. services/ - 业务逻辑层
实现核心业务逻辑
- **chat_service.py**: 聊天功能，包括模型选择、流式响应生成
- **audio_processor.py**: 音频文件处理和语音转文字
- **pdf_processor.py**: PDF 文档解析和 OCR
- **model_service.py**: 模型管理和调用
- **reference_service.py**: 引用生成和管理

### 5. models/ - 数据模型层
- **database_models.py**: SQLAlchemy ORM 模型（Conversation, Message）
- **schemas.py**: Pydantic 模型（请求/响应验证）
- **messages.py**: LangChain 消息格式转换

### 6. tools/ - 工具层
Agent 工具，用于扩展 AI 能力
- **base.py**: 工具基类
- **registry.py**: 工具注册和管理
- **web_search.py**: 网络搜索工具

### 7. utils/ - 工具函数
通用工具函数和辅助方法

### 8. scripts/ - 脚本目录
便捷脚本和工具
- **start.py**: 快速启动应用
- **init_db.py**: 初始化数据库

### 9. tests/ - 测试目录
测试脚本和测试用例

## 📦 依赖关系

```
main.py
  ├── config.settings
  ├── database.connection
  └── api.router
        └── [所有 api 模块]
              └── services.*
                    └── models.*
```

## 🚀 启动方式

### 方式 1: 直接运行
```bash
cd backend
python main.py
```

### 方式 2: 使用脚本
```bash
cd backend/scripts
python start.py
```

### 方式 3: Uvicorn
```bash
cd backend
uvicorn main:app --reload --host localhost --port 8000
```

## ✅ 重构完成清单

- [x] 创建 `database/` 目录，移动 `database.py` 到 `database/connection.py`
- [x] 创建 `config/` 目录，移动 `config.py` 到 `config/settings.py`
- [x] 创建 `tests/` 目录，移动 `test_client.py` 到 `tests/`
- [x] 创建 `scripts/` 目录，移动 `start.py` 到 `scripts/`
- [x] 更新所有文件的导入路径
- [x] 删除根目录的旧文件
- [x] 创建 `database/operations.py` 封装数据库操作
- [x] 创建 `config/constants.py` 定义常量
- [x] 创建 `tests/test_api.py` API 测试
- [x] 创建 `scripts/init_db.py` 数据库初始化脚本

## 🎯 架构优势

1. **清晰的分层**: API → Service → Model，职责明确
2. **模块化**: 每个模块独立，便于维护和扩展
3. **可测试性**: 分层清晰，便于编写单元测试
4. **可配置性**: 配置集中管理，支持环境变量
5. **代码复用**: 数据库操作封装在 `operations.py`
