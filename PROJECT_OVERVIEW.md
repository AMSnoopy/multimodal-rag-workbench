# 多模态 RAG 工作台 - 项目说明文档

## 📚 目录

- [项目概述](#项目概述)
- [系统架构](#系统架构)
- [后端架构详解](#后端架构详解)
- [前后端交互](#前后端交互)
- [数据流动过程](#数据流动过程)
- [核心功能实现](#核心功能实现)
- [API 接口文档](#api-接口文档)
- [部署指南](#部署指南)

---

## 项目概述

### 🎯 项目简介

这是一个基于 **LangChain 1.0** 构建的**多模态 RAG（检索增强生成）工作台**，支持：

- 📝 **智能问答**: 基于 LLM 的对话式问答
- 🖼️ **图像理解**: OCR 文字识别、对象检测、场景理解
- 🎙️ **音频处理**: 语音转文字（ASR）
- 📄 **PDF 解析**: 文档解析、OCR、向量化
- 🔍 **知识检索**: 基于向量数据库的知识检索
- 🤖 **Agent 工具**: 支持网络搜索等工具调用

### 🏗️ 技术栈

#### 前端
- **框架**: React + TypeScript
- **构建**: Vite
- **UI**: 自定义组件 + Tailwind CSS
- **状态管理**: React Hooks
- **HTTP**: Fetch API

#### 后端
- **框架**: FastAPI (Python)
- **LLM**: LangChain 1.0
- **数据库**: SQLite + SQLAlchemy
- **模型**: 通义千问 (Qwen VL)、DeepSeek
- **向量**: ChromaDB
- **日志**: Loguru

---

## 系统架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                         前端 (React)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 聊天界面  │  │ 文件上传  │  │ 对话管理  │  │ 状态管理  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP / SSE
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      后端 (FastAPI)                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                   API 路由层                         │   │
│  │  /api/chat  /api/audio  /api/pdf  /api/conversations│   │
│  └──────────────────────┬──────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────┴──────────────────────────────┐   │
│  │                  业务逻辑层 (Services)                │   │
│  │  ChatService  ModelService  AudioProcessor  PDF...   │   │
│  └──────────────────────┬──────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────┴──────────────────────────────┐   │
│  │                  数据层 (Models/Database)             │   │
│  │  Pydantic Models  SQLAlchemy  Message Conversion     │   │
│  └─────────────────────────────────────────────────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    外部服务 & 数据存储                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ LLM API  │  │ SQLite   │  │ ChromaDB │  │ Tavily   │   │
│  │(Qwen/DS) │  │ 对话数据  │  │ 向量存储  │  │ 搜索API  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 后端架构详解

### 📁 目录结构

```
backend/
├── main.py                    # FastAPI 应用入口
│
├── config/                    # 配置模块
│   ├── settings.py           # 应用配置（环境变量、API密钥等）
│   └── constants.py          # 常量定义（文件类型、大小限制等）
│
├── database/                  # 数据库模块
│   ├── connection.py         # 数据库连接和会话管理
│   └── operations.py         # 数据库操作封装
│
├── api/                       # API 路由层（HTTP 接口）
│   ├── router.py             # 路由注册器
│   ├── chat.py               # 聊天 API（流式/同步）
│   ├── audio.py              # 音频处理 API
│   ├── pdf.py                # PDF 处理 API
│   ├── conversations.py      # 对话管理 API
│   └── system.py             # 系统 API（健康检查、模型列表）
│
├── services/                  # 业务逻辑层（核心逻辑）
│   ├── chat_service.py       # 聊天服务（模型选择、流式生成）
│   ├── model_service.py      # 模型服务（LLM 调用）
│   ├── reference_service.py  # 引用服务（引用提取）
│   ├── audio_processor.py    # 音频处理器（ASR）
│   └── pdf_processor.py      # PDF 处理器（OCR、分块）
│
├── models/                    # 数据模型层
│   ├── schemas.py            # Pydantic 模型（请求/响应验证）
│   ├── messages.py           # 消息转换工具
│   └── database_models.py    # SQLAlchemy ORM 模型
│
├── tools/                     # Agent 工具层
│   ├── base.py               # 工具基类
│   ├── registry.py           # 工具注册器
│   └── web_search.py         # 网络搜索工具
│
├── scripts/                   # 脚本工具
│   ├── start.py              # 启动脚本
│   └── init_db.py            # 数据库初始化
│
├── tests/                     # 测试文件
│   ├── test_api.py           # API 测试
│   └── test_streaming_chat.py # 流式聊天测试
│
├── data/                      # 数据存储
│   └── conversations.db      # SQLite 数据库
│
└── logs/                      # 日志文件
    └── app.log
```

### 🏛️ 分层架构

#### 1. API 路由层 (`api/`)

**职责**: 处理 HTTP 请求和响应，参数验证，调用业务逻辑

**核心文件**:

- **`router.py`**: 路由注册器
  ```python
  def register_routers(app: FastAPI):
      app.include_router(chat_router)      # /api/chat/*
      app.include_router(audio_router)     # /api/audio/*
      app.include_router(pdf_router)       # /api/pdf/*
      app.include_router(system_router)    # /
      app.include_router(conversations_router)  # /api/conversations/*
  ```

- **`chat.py`**: 聊天 API（核心）
  - `POST /api/chat/stream` - 流式聊天（SSE）
  - `POST /api/chat` - 同步聊天

- **`conversations.py`**: 对话管理 API
  - `GET /api/conversations` - 获取所有对话
  - `POST /api/conversations` - 创建新对话
  - `GET /api/conversations/{id}` - 获取对话详情
  - `PUT /api/conversations/{id}` - 更新对话标题
  - `DELETE /api/conversations/{id}` - 删除对话
  - `POST /api/conversations/{id}/messages` - 添加消息
  - `GET /api/conversations/{id}/messages` - 获取消息列表

#### 2. 业务逻辑层 (`services/`)

**职责**: 实现核心业务逻辑，不处理 HTTP 细节

**核心服务**:

##### a) `ChatService` - 聊天服务

**功能**:
- 智能模型选择（根据输入内容选择合适的 LLM）
- 流式响应生成（SSE）
- 引用提取和管理
- Agent 工具调用

**核心方法**:
```python
class ChatService:
    def decide_target_model(
        self,
        content_blocks: List[Dict],
        history: List[Dict]
    ) -> Tuple[str, str]:
        """根据内容决定使用哪个模型
        返回: (模型名称, 原因说明)
        """

    async def generate_streaming_response(
        self,
        messages: List,
        model: str,
        pdf_chunks: List[Dict]
    ) -> AsyncGenerator:
        """生成流式响应（SSE）"""
```

**模型选择逻辑**:
```
输入内容 → 分析 → 决策
├─ 包含图片 → 使用 Qwen VL（多模态模型）
├─ 包含音频转写 → 使用 DeepSeek（纯文本）
└─ 纯文本 + PDF → 使用 DeepSeek + RAG
```

##### b) `ModelService` - 模型服务

**功能**:
- LLM 模型初始化和管理
- 模型调用（同步/异步）
- Agent 工具绑定

**支持的模型**:
- **Qwen VL Plus**: 通义千问视觉语言模型（多模态）
- **DeepSeek Chat**: DeepSeek 聊天模型（纯文本）

##### c) `ReferenceService` - 引用服务

**功能**:
- 从 AI 回答中提取引用标记 `[1]`, `[2]` 等
- 关联 PDF 文档块信息
- 生成结构化引用数据

##### d) `AudioProcessor` - 音频处理器

**功能**:
- 音频文件格式验证
- 调用 ASR API（阿里云 Qwen3-ASR-Flash）
- 返回转写文本和元数据

##### e) `PDFProcessor` - PDF 处理器

**功能**:
- PDF 文件解析
- OCR 文字识别
- 文档分块（chunking）
- 流式进度返回

#### 3. 数据模型层 (`models/`)

**职责**: 定义数据结构和转换逻辑

##### a) Pydantic 模型 (`schemas.py`)

**请求模型**:
```python
class MessageRequest(BaseModel):
    content: str                              # 纯文本内容
    content_blocks: List[ContentBlock]        # 多模态内容块
    pdf_chunks: List[Dict]                    # PDF 文档块
    history: List[Dict]                       # 对话历史
    model: str                                # 模型名称
    knowledge_base: str                       # 知识库名称

class ContentBlock(BaseModel):
    type: str          # 'text' | 'image' | 'audio' | 'pdf'
    content: str       # 内容数据
    thumbnail: str     # 缩略图（可选）
    transcription: str # 音频转写文本
```

**响应模型**:
```python
class MessageResponse(BaseModel):
    content: str
    role: str
    timestamp: str
    references: List[Dict]

class StreamingChunk(BaseModel):
    type: str          # 'content_delta' | 'message_complete' | 'error'
    content: str
    timestamp: str
    references: List[Dict]
    error: str
```

##### b) 数据库模型 (`database_models.py`)

```python
class Conversation(Base):
    __tablename__ = 'conversations'

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

    # 关联消息（级联删除）
    messages = relationship("Message", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = 'messages'

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(String, ForeignKey('conversations.id'))
    role = Column(String, nullable=False)  # 'user' | 'assistant'
    content_blocks = Column(Text)          # JSON 格式
    references = Column(Text)              # JSON 格式
    timestamp = Column(DateTime, default=datetime.now)
```

##### c) 消息转换 (`messages.py`)

**功能**:
- 前端格式 → LangChain 格式
- 支持多模态内容（文本、图片、音频）
- 添加系统提示词

**核心函数**:
```python
def convert_history_to_messages(
    history: List[Dict]
) -> List[HumanMessage | AIMessage | SystemMessage]:
    """将前端历史记录转换为 LangChain 消息格式"""

def create_multimodal_message(
    request: MessageRequest
) -> HumanMessage:
    """创建多模态消息（支持图片、音频等）"""
```

#### 4. 数据库层 (`database/`)

**职责**: 数据持久化和查询

##### a) 连接管理 (`connection.py`)

```python
# 创建数据库引擎
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def get_db_session() -> Session:
    """获取数据库会话"""
    return SessionLocal()

def init_database():
    """初始化数据库（创建表）"""
    Base.metadata.create_all(bind=engine)
```

##### b) 操作封装 (`operations.py`)

提供常用的数据库操作函数：
```python
def create_conversation(db, conv_id, title)
def get_conversation(db, conv_id)
def list_conversations(db, limit=None)
def delete_conversation(db, conv_id)
def add_message(db, conv_id, role, content_blocks, references)
def get_messages(db, conv_id)
```

#### 5. 配置层 (`config/`)

**职责**: 集中管理配置

##### a) 应用配置 (`settings.py`)

```python
class Settings(BaseSettings):
    # LLM 配置
    dashscope_api_key: str
    deepseek_api_key: str
    dashscope_model: str = "qwen3-vl-plus"
    deepseek_model: str = "deepseek-chat"

    # 服务器配置
    host: str = "localhost"
    port: int = 8000

    # CORS 配置
    allowed_origins: List[str] = ["http://localhost:5173"]

    # 日志配置
    log_level: str = "INFO"
    log_file: str = "logs/app.log"

    class Config:
        env_file = ".env"
```

##### b) 常量定义 (`constants.py`)

```python
API_VERSION = "1.0.0"
ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", ...]
MAX_IMAGE_SIZE = 10  # MB
```

#### 6. 工具层 (`tools/`)

**职责**: Agent 工具，扩展 AI 能力

##### a) 工具基类 (`base.py`)

```python
class BaseTool(ABC):
    @abstractmethod
    async def execute(self, **kwargs) -> Dict:
        """执行工具"""
        pass
```

##### b) 工具注册 (`registry.py`)

```python
class ToolRegistry:
    _tools: Dict[str, BaseTool] = {}

    @classmethod
    def register(cls, name: str, tool: BaseTool):
        cls._tools[name] = tool

    @classmethod
    def get(cls, name: str) -> BaseTool:
        return cls._tools.get(name)
```

##### c) 网络搜索 (`web_search.py`)

使用 Tavily API 进行网络搜索，获取实时信息。

---

## 前后端交互

### 🔌 通信方式

#### 1. HTTP 请求

**用途**: 普通的 API 调用（创建、读取、更新、删除）

**特点**:
- 请求-响应模式
- JSON 数据格式
- RESTful 风格

**示例**:
```typescript
// 前端发送 HTTP 请求
const response = await fetch('http://localhost:8000/api/conversations', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ title: '新对话' })
});
const data = await response.json();
```

#### 2. SSE (Server-Sent Events)

**用途**: 流式聊天响应

**特点**:
- 服务器主动推送
- 单向通信（服务器 → 客户端）
- 保持长连接
- 文本流式传输

**格式**:
```
data: {"type":"content_delta","content":"你","timestamp":"..."}
data: {"type":"content_delta","content":"好","timestamp":"..."}
data: {"type":"message_complete","content":"","timestamp":"..."}
data: [DONE]
```

**示例**:
```typescript
// 前端接收 SSE 流
const response = await fetch('http://localhost:8000/api/chat/stream', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'text/event-stream'
  },
  body: JSON.stringify(requestData)
});

const reader = response.body?.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;

  const chunk = decoder.decode(value);
  const lines = chunk.split('\n');

  for (const line of lines) {
    if (line.startsWith('data: ')) {
      const data = JSON.parse(line.slice(6));
      if (data.type === 'content_delta') {
        // 处理内容增量
        onContentDelta(data.content);
      } else if (data.type === 'message_complete') {
        // 消息完成
        onMessageComplete(data);
      }
    }
  }
}
```

### 📡 API 端点

#### 聊天相关

| 端点 | 方法 | 功能 | 通信方式 |
|------|------|------|----------|
| `/api/chat/stream` | POST | 流式聊天 | SSE |
| `/api/chat` | POST | 同步聊天 | HTTP |

#### 对话管理

| 端点 | 方法 | 功能 |
|------|------|------|
| `/api/conversations` | GET | 获取所有对话 |
| `/api/conversations` | POST | 创建新对话 |
| `/api/conversations/{id}` | GET | 获取对话详情 |
| `/api/conversations/{id}` | PUT | 更新对话标题 |
| `/api/conversations/{id}` | DELETE | 删除对话 |
| `/api/conversations/{id}/messages` | POST | 添加消息 |
| `/api/conversations/{id}/messages` | GET | 获取消息列表 |

#### 文件处理

| 端点 | 方法 | 功能 | 通信方式 |
|------|------|------|----------|
| `/api/audio/process` | POST | 处理音频（ASR） | HTTP |
| `/api/pdf/process` | POST | 处理 PDF | SSE |
| `/api/pdf/pages` | POST | 提取 PDF 页面图片 | HTTP |

#### 系统信息

| 端点 | 方法 | 功能 |
|------|------|------|
| `/` | GET | 健康检查 |
| `/api/models` | GET | 获取可用模型 |
| `/api/knowledge-bases` | GET | 获取知识库列表 |

---

## 数据流动过程

### 🔄 完整的聊天流程

```
┌─────────────────────────────────────────────────────────────┐
│ 1️⃣ 用户输入消息                                            │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 2️⃣ 前端处理                                                │
│  - 收集用户输入（文本、图片、音频、PDF）                    │
│  - 构建 contentBlocks 数组                                  │
│  - 调用 API                                                │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 3️⃣ 后端 API 层 (chat.py)                                  │
│  POST /api/chat/stream                                     │
│  - 接收请求（MessageRequest）                              │
│  - 参数验证（Pydantic）                                    │
│  - 调用 ChatService                                       │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 4️⃣ 业务逻辑层 (chat_service.py)                           │
│  - decide_target_model(): 决定使用哪个 LLM                 │
│  - convert_history_to_messages(): 转换历史记录             │
│  - create_multimodal_message(): 创建当前消息               │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 5️⃣ 模型服务 (model_service.py)                           │
│  - get_chat_model(): 获取 LLM 实例                         │
│  - 绑定 Agent 工具（web_search）                           │
│  - 调用 LLM（stream 模式）                                 │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 6️⃣ LLM API 调用                                            │
│  - 通义千问 API (Qwen VL) 或                              │
│  - DeepSeek API                                            │
│  - 流式返回 tokens                                         │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 7️⃣ 流式响应生成                                             │
│  - 接收 LLM tokens                                         │
│  - 累积完整内容                                            │
│  - 提取引用（如果有）                                      │
│  - 生成 SSE 数据块                                         │
│  - yield StreamingChunk                                   │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 8️⃣ 前端接收 SSE                                            │
│  - 解析 SSE 数据流                                         │
│  - 实时更新 UI（逐字显示）                                 │
│  - 更新消息状态（isStreaming）                             │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 9️⃣ 消息完成处理                                            │
│  - 前端立即保存消息到数据库                                │
│  POST /api/conversations/{id}/messages                    │
│  - 更新前端状态（isStreaming = false）                     │
│  - 显示引用（如果有）                                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 🔟 数据库存储                                               │
│  - 保存用户消息                                            │
│  - 保存 AI 回复                                            │
│  - 保存引用信息                                            │
│  - 更新对话 updated_at                                    │
└─────────────────────────────────────────────────────────────┘
```

### 📊 数据格式转换

#### 前端 → 后端

**前端数据结构**:
```typescript
interface Message {
  id: string;
  role: 'user' | 'assistant';
  contentBlocks: ContentBlock[];
  references?: Reference[];
  timestamp: Date;
  isStreaming?: boolean;
}

interface ContentBlock {
  type: 'text' | 'image' | 'audio' | 'pdf';
  content: string;           // base64 图片 / 文本 / 音频转写
  thumbnail?: string;
  transcription?: string;    // 音频转写文本
  filename?: string;         // PDF 文件名
  filesize?: number;
}
```

**HTTP 请求体**:
```json
{
  "content": "你好",
  "content_blocks": [
    { "type": "text", "content": "你好" },
    { "type": "image", "content": "data:image/jpeg;base64,...", "thumbnail": "..." },
    { "type": "audio", "content": "", "transcription": "音频转写文本" }
  ],
  "pdf_chunks": [
    {
      "content": "PDF 文档内容...",
      "metadata": { "source": "doc.pdf", "page_number": 1 }
    }
  ],
  "history": [
    {
      "role": "user",
      "content": "上一条消息",
      "content_blocks": [...]
    }
  ],
  "model": "qwen3-vl-plus",
  "knowledge_base": "default"
}
```

**后端接收（Pydantic 验证）**:
```python
class MessageRequest(BaseModel):
    content: str
    content_blocks: List[ContentBlock]
    pdf_chunks: List[Dict[str, Any]]
    history: List[Dict[str, Any]]
    model: str
    knowledge_base: str
```

**转换为 LangChain 格式**:
```python
# models/messages.py
def create_multimodal_message(request: MessageRequest) -> HumanMessage:
    message_content = [
        {"type": "text", "text": request.content},
        {"type": "image_url", "image_url": {"url": "data:image..."}},
        {"type": "text", "text": "[音频转写] ..."}
    ]
    return HumanMessage(content=message_content)
```

#### 后端 → 前端（SSE 流）

**SSE 数据格式**:
```
data: {"type":"content_delta","content":"你","timestamp":"2024-01-01T00:00:00"}

data: {"type":"content_delta","content":"好","timestamp":"2024-01-01T00:00:01"}

data: {"type":"message_complete","content":"","references":[],"timestamp":"2024-01-01T00:00:02"}

data: [DONE]
```

**前端解析**:
```typescript
for (const line of lines) {
  if (line.startsWith('data: ')) {
    const data = JSON.parse(line.slice(6));

    if (data.type === 'content_delta') {
      // 更新消息内容
      setMessages(prev => prev.map(msg =>
        msg.id === assistantMessageId
          ? { ...msg, contentBlocks: [{ type: 'text', content: fullContent }] }
          : msg
      ));
    } else if (data.type === 'message_complete') {
      // 消息完成，保存到数据库
      saveMessageToDatabase();
    }
  }
}
```

---

## 核心功能实现

### 1. 智能模型选择

**实现位置**: `services/chat_service.py`

**决策逻辑**:
```python
def decide_target_model(
    self,
    content_blocks: List[Dict],
    history: List[Dict]
) -> Tuple[str, str]:
    """智能选择模型"""

    # 检查是否包含图片
    has_images = any(
        block.get("type") == "image"
        for block in content_blocks
    )

    if has_images:
        return "qwen3-vl-plus", "包含图片，使用多模态模型"

    # 检查是否包含 PDF
    has_pdf = any(
        block.get("type") == "pdf"
        for block in content_blocks
    )

    if has_pdf:
        return "deepseek-chat", "包含 PDF 文档，使用 DeepSeek + RAG"

    # 默认使用 DeepSeek
    return "deepseek-chat", "纯文本对话，使用 DeepSeek"
```

### 2. 流式响应生成

**实现位置**: `services/chat_service.py`

**核心代码**:
```python
async def generate_streaming_response(
    self,
    messages: List,
    model: str,
    pdf_chunks: List[Dict]
) -> AsyncGenerator[Dict, None]:
    """生成流式响应"""

    # 获取 LLM 实例
    llm = self.model_service.get_chat_model(model)

    # 流式调用
    full_content = ""
    async for chunk in llm.astream(messages):
        content = chunk.content
        full_content += content

        # 发送内容增量
        yield {
            "type": "content_delta",
            "content": content,
            "timestamp": datetime.now().isoformat()
        }

    # 提取引用
    references = self.reference_service.extract_from_content(
        full_content, pdf_chunks
    )

    # 发送完成信号
    yield {
        "type": "message_complete",
        "content": full_content,
        "references": references,
        "timestamp": datetime.now().isoformat()
    }
```

### 3. 多模态消息构建

**实现位置**: `models/messages.py`

**支持的内容类型**:
- **文本**: 直接传递
- **图片**: Base64 编码，作为 `image_url` 类型
- **音频**: 使用转写文本，添加 `[音频转写]` 前缀
- **PDF**: 添加文件名和大小信息

```python
def create_multimodal_message(request: MessageRequest) -> HumanMessage:
    message_content = []

    # 文本内容
    if request.content.strip():
        message_content.append({
            "type": "text",
            "text": request.content
        })

    # 处理内容块
    for block in request.content_blocks:
        if block.type == "text":
            message_content.append({
                "type": "text",
                "text": block.content
            })
        elif block.type == "image":
            message_content.append({
                "type": "image_url",
                "image_url": {"url": block.content}
            })
        elif block.type == "audio":
            message_content.append({
                "type": "text",
                "text": f"[音频转写] {block.transcription}"
            })

    return HumanMessage(content=message_content)
```

### 4. 引用提取

**实现位置**: `services/reference_service.py`

**功能**: 从 AI 回答中提取 `[1]`, `[2]` 等引用标记，关联 PDF 文档块

```python
def extract_from_content(
    self,
    content: str,
    pdf_chunks: List[Dict]
) -> List[Dict]:
    """提取引用信息"""

    references = []

    # 查找所有引用标记 [1], [2], etc.
    pattern = r'\[(\d+)\]'
    matches = re.findall(pattern, content)

    for match in matches:
        ref_num = int(match)
        if ref_num <= len(pdf_chunks):
            chunk = pdf_chunks[ref_num - 1]
            reference = {
                "id": ref_num,
                "text": chunk["content"][:200] + "...",
                "source": chunk["metadata"]["source"],
                "page": chunk["metadata"]["page_number"],
                "source_info": chunk["metadata"]["source_info"]
            }
            references.append(reference)

    return references
```

### 5. 对话历史管理

**数据库流程**:

1. **创建对话**:
   ```python
   # 前端调用
   POST /api/conversations
   { "title": "新对话" }

   # 后端处理
   conv_id = str(int(datetime.now().timestamp() * 1000))
   conversation = Conversation(id=conv_id, title="新对话")
   db.add(conversation)
   db.commit()
   ```

2. **保存消息**:
   ```python
   # 前端调用（消息完成后）
   POST /api/conversations/{id}/messages
   {
     "role": "assistant",
     "contentBlocks": [{"type": "text", "content": "你好！"}],
     "references": []
   }

   # 后端处理
   message = Message(
       conversation_id=conv_id,
       role="assistant",
       content_blocks=json.dumps(contentBlocks),
       references=json.dumps(references),
       timestamp=datetime.now()
   )
   db.add(message)
   db.commit()
   ```

3. **加载对话**:
   ```python
   # 前端调用
   GET /api/conversations/{id}

   # 后端处理
   conversation = db.query(Conversation).filter_by(id=conv_id).first()
   return serialize_conversation(conversation)
   ```

---

## 部署指南

### 📦 环境要求

- **Python**: 3.9+
- **Node.js**: 16+
- **数据库**: SQLite（自动创建）

### 🔧 后端部署

1. **安装依赖**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **配置环境变量**:
   ```bash
   # 创建 .env 文件
   DASHSCOPE_API_KEY=your_dashscope_key
   DEEPSEEK_API_KEY=your_deepseek_key
   TAVILY_API_KEY=your_tavily_key
   ```

3. **初始化数据库**:
   ```bash
   python scripts/init_db.py
   ```

4. **启动服务**:
   ```bash
   # 方式 1: 直接运行
   python backend/main.py

   # 方式 2: 使用脚本
   python scripts/start.py

   # 方式 3: Uvicorn
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **访问 API 文档**:
   ```
   http://localhost:8000/docs
   ```

### 🌐 前端部署

1. **安装依赖**:
   ```bash
   cd frontend
   npm install
   ```

2. **配置 API 地址**:
   ```typescript
   // frontend/src/api/chat.ts
   const API_BASE_URL = 'http://localhost:8000';
   ```

3. **启动开发服务器**:
   ```bash
   npm run dev
   ```

4. **构建生产版本**:
   ```bash
   npm run build
   ```

### 🐳 Docker 部署（可选）

**后端 Dockerfile**:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "main.py"]
```

**启动**:
```bash
docker build -t rag-backend .
docker run -p 8000:8000 --env-file .env rag-backend
```

---

## 总结

### 🎯 后端核心优势

1. **清晰的分层架构**
   - API 层 → 业务逻辑层 → 数据层
   - 职责明确，易于维护

2. **完善的模块化设计**
   - 每个模块独立，低耦合
   - 便于测试和扩展

3. **智能的模型选择**
   - 根据输入内容自动选择合适的 LLM
   - 支持多模态和纯文本模型

4. **高效的流式响应**
   - 使用 SSE 实现实时流式输出
   - 用户体验流畅

5. **完整的对话管理**
   - SQLite 持久化存储
   - 支持多对话、多消息

6. **灵活的工具系统**
   - Agent 工具扩展 AI 能力
   - 网络搜索等工具支持

### 📊 前后端数据流

```
前端 React App
    ↓ HTTP/SSE
FastAPI Backend
    ↓ 业务逻辑
Services Layer
    ↓ 数据转换
Models Layer
    ↓ 持久化
SQLite Database
```

### 🚀 项目特点

- ✅ **多模态支持**: 文本、图片、音频、PDF
- ✅ **智能路由**: 自动选择合适的模型
- ✅ **流式响应**: 实时显示 AI 回复
- ✅ **对话管理**: 完整的 CRUD 操作
- ✅ **引用溯源**: PDF 文档引用
- ✅ **Agent 工具**: 网络搜索等扩展能力
- ✅ **代码质量**: 清晰的架构，无冗余代码

---

**文档版本**: 1.0
**最后更新**: 2026-01-03
**维护者**: Development Team
