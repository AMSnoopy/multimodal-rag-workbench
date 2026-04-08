# 多模态 RAG 工作台

基于 **LangChain 1.0** 构建的多模态检索增强生成（RAG）系统，集成智能问答、图像理解、音频转写、PDF 解析、CSV 数据分析、网络搜索等功能，提供完整的对话管理与引用溯源能力。

## 功能特性

- **智能问答** — 基于 LLM 的流式对话，支持 SSE 实时输出，逐字显示 AI 回复
- **图像理解** — 支持上传 JPG/PNG/WebP 等图片，进行 OCR 文字识别、场景理解和对象检测
- **音频转写** — 支持上传 MP3/WAV/M4A 等音频文件，通过阿里云 Qwen3-ASR-Flash 实现语音转文字
- **PDF 解析** — 支持文档 OCR、智能分块、向量化，提供流式解析进度反馈
- **CSV 数据分析** — 上传 CSV 文件后可使用自然语言进行数据查询和统计分析
- **多模态文档检索** — 基于 LlamaIndex + Qwen3-VL-Embedding 实现图文混合检索，支持论文/技术文档的向量化搜索
- **Agent 工具调用** — 内置网络搜索（Tavily）、论文检索、CSV 分析等工具，AI 可自主决策调用
- **引用溯源** — AI 回答自动标注来源引用 `[1][2]`，可追溯到 PDF 文档的具体页码
- **对话管理** — 完整的多轮对话 CRUD，SQLite 持久化存储，支持对话切换和历史回溯
- **暗色/亮色主题** — 支持主题切换，适配不同使用环境

## 技术栈

### 前端

| 技术 | 说明 |
|------|------|
| React 18 | UI 框架 |
| TypeScript | 类型安全 |
| Vite 4 | 构建工具 |
| Tailwind CSS | 样式方案 |
| Radix UI | 无障碍组件库 |
| Framer Motion | 动画库 |
| react-markdown | Markdown 渲染 |
| lucide-react | 图标库 |

### 后端

| 技术 | 说明 |
|------|------|
| FastAPI | Web 框架 |
| LangChain 1.0 | LLM 编排框架 |
| SQLAlchemy | ORM |
| SQLite | 对话数据存储 |
| PyMuPDF | PDF 解析 |
| pydub / moviepy | 音频处理 |
| Loguru | 日志管理 |
| Pydantic | 数据验证 |

### AI 模型 & 服务

| 服务 | 用途 |
|------|------|
| Qwen3.5-Plus | 主力对话模型（通义千问） |
| Qwen3-ASR-Flash | 语音识别（ASR） |
| Qwen3-VL-Embedding | 多模态文本/图片向量化 |
| Tavily Search | 网络搜索 API |

## 系统架构

```
┌──────────────────────────────────────────────────────┐
│                    前端 (React + Vite)                 │
│   聊天界面 │ 文件上传 │ 对话管理 │ 引用面板 │ 粒子背景 │
└─────────────────────────┬────────────────────────────┘
                          │ HTTP / SSE
                          ▼
┌──────────────────────────────────────────────────────┐
│                   后端 (FastAPI)                       │
│  ┌─────────────────────────────────────────────────┐ │
│  │  API 路由层：chat │ audio │ pdf │ csv │ images  │ │
│  └──────────────────────┬──────────────────────────┘ │
│  ┌──────────────────────┴──────────────────────────┐ │
│  │  服务层：ChatService │ ModelService │ PDFProcessor│ │
│  │         AudioProcessor │ ReferenceService        │ │
│  └──────────────────────┬──────────────────────────┘ │
│  ┌──────────────────────┴──────────────────────────┐ │
│  │  工具层：web_search │ multimodal_rag │ csv_analyzer│ │
│  └─────────────────────────────────────────────────┘ │
└─────────────────────────┬────────────────────────────┘
                          │
              ┌───────────┼───────────┐
              ▼           ▼           ▼
         Qwen API     SQLite     Tavily API
        (LLM/ASR)   (对话存储)   (网络搜索)
```

## 项目结构

```
ocr_rag/
├── backend/                          # 后端服务
│   ├── main.py                       # FastAPI 应用入口
│   ├── config/
│   │   ├── settings.py               # 应用配置（环境变量、API Key）
│   │   └── constants.py              # 常量定义（文件类型、大小限制）
│   ├── api/
│   │   ├── router.py                 # 路由注册器
│   │   ├── chat.py                   # 聊天 API（流式 SSE）
│   │   ├── audio.py                  # 音频处理 API
│   │   ├── pdf.py                    # PDF 处理 API
│   │   ├── csv.py                    # CSV 上传与查询 API
│   │   ├── images.py                 # 图片访问 API
│   │   ├── conversations.py          # 对话管理 CRUD API
│   │   └── system.py                 # 系统 API（健康检查、模型列表）
│   ├── services/
│   │   ├── chat_service.py           # 聊天核心服务（Agent 流式生成）
│   │   ├── model_service.py          # LLM 模型管理与调用
│   │   ├── reference_service.py      # 引用提取服务
│   │   ├── audio_processor.py        # 音频 ASR 处理
│   │   └── pdf_processor.py          # PDF OCR 与分块处理
│   ├── models/
│   │   ├── schemas.py                # Pydantic 请求/响应模型
│   │   ├── messages.py               # 前端消息 → LangChain 消息转换
│   │   └── database_models.py        # SQLAlchemy ORM 模型
│   ├── database/
│   │   ├── connection.py             # 数据库连接管理
│   │   └── operations.py             # 数据库操作封装
│   ├── tools/
│   │   ├── base.py                   # 工具基类
│   │   ├── registry.py               # 工具注册器
│   │   ├── web_search.py             # Tavily 网络搜索工具
│   │   ├── multimodal_rag.py         # 多模态文档检索工具
│   │   └── csv_analyzer.py           # CSV 数据分析工具
│   ├── scripts/
│   │   └── init_db.py                # 数据库初始化脚本
│   └── requirements.txt
│
├── frontend/                         # 前端应用
│   ├── src/
│   │   ├── App.tsx                   # 主应用组件（状态管理核心）
│   │   ├── main.tsx                  # 入口文件
│   │   ├── api/
│   │   │   ├── chat.ts               # 聊天 API（SSE 流式通信）
│   │   │   ├── conversations.ts      # 对话管理 API
│   │   │   └── csv.ts                # CSV 上传 API
│   │   ├── components/
│   │   │   ├── 导航栏.tsx             # 顶部导航栏
│   │   │   ├── 侧边栏.tsx             # 对话列表侧边栏
│   │   │   ├── 顶部栏.tsx             # 模型/知识库选择栏
│   │   │   ├── 消息气泡.tsx           # 聊天消息气泡组件
│   │   │   ├── 输入栏.tsx             # 输入框与文件上传
│   │   │   ├── 引用抽屉.tsx           # 引用详情抽屉面板
│   │   │   ├── 引用上标.tsx           # 消息中的引用上标组件
│   │   │   ├── 日志抽屉.tsx           # PDF 解析日志面板
│   │   │   ├── 粒子背景.tsx           # 动态粒子背景效果
│   │   │   ├── 迷你波形.tsx           # 音频波形可视化
│   │   │   ├── 顶部进度条.tsx         # PDF 解析进度条
│   │   │   ├── 轻提示.tsx             # Toast 轻提示组件
│   │   │   ├── theme-provider.tsx    # 主题切换 Provider
│   │   │   ├── figma/                # Figma 设计相关组件
│   │   │   └── ui/                   # shadcn/ui 基础组件
│   │   ├── styles/
│   │   │   └── globals.css           # 全局样式
│   │   └── lib/
│   │       └── utils.ts              # 工具函数
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── tsconfig.json
│
├── data/                             # 数据存储目录
│   ├── conversations.db              # SQLite 对话数据库
│   ├── storage_qwen_vl/              # LlamaIndex 向量索引
│   ├── pdf-MD文件/                    # PDF 解析后的 Markdown 与图片
│   └── telco_data.csv                # 示例 CSV 数据
│
├── logs/                             # 日志目录
├── start.bat                         # Windows 一键启动脚本
└── PROJECT_OVERVIEW.md                # 项目详细说明文档
```

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+
- Conda（推荐）或 pip

### 1. 克隆项目

```bash
git clone https://github.com/your-username/ocr_rag.git
cd ocr_rag
```

### 2. 配置环境变量

在 `backend/` 目录下创建 `.env` 文件：

```env
# 阿里云百炼 API Key（必填）— 用于 Qwen 系列模型
DASHSCOPE_API_KEY=your_dashscope_api_key

# Tavily 搜索 API Key（可选）— 用于网络搜索功能
TAVILY_API_KEY=your_tavily_api_key
```

> 获取 API Key：
> - 阿里云百炼：[https://dashscope.console.aliyun.com/](https://dashscope.console.aliyun.com/)
> - Tavily：[https://tavily.com/](https://tavily.com/)

### 3. 启动后端

```bash
cd backend

# 创建并激活 Conda 环境（推荐）
conda create -n agent python=3.10
conda activate agent

# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

后端将在 `http://localhost:8000` 启动，API 文档访问 `http://localhost:8000/docs`。

### 4. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端将在 `http://localhost:5173` 启动。

### 5. 一键启动（Windows）

双击项目根目录下的 `start.bat`，将自动在新窗口中启动前后端服务。

## API 接口

### 聊天

| 端点 | 方法 | 说明 | 通信方式 |
|------|------|------|----------|
| `/api/chat/stream` | POST | 流式聊天 | SSE |
| `/api/chat` | POST | 同步聊天 | HTTP |

### 对话管理

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/conversations` | GET | 获取所有对话 |
| `/api/conversations` | POST | 创建新对话 |
| `/api/conversations/{id}` | GET | 获取对话详情 |
| `/api/conversations/{id}` | PUT | 更新对话标题 |
| `/api/conversations/{id}` | DELETE | 删除对话 |
| `/api/conversations/{id}/messages` | POST | 添加消息 |
| `/api/conversations/{id}/messages` | GET | 获取消息列表 |

### 文件处理

| 端点 | 方法 | 说明 | 通信方式 |
|------|------|------|----------|
| `/api/audio/process` | POST | 音频 ASR 转写 | HTTP |
| `/api/pdf/process` | POST | PDF 解析处理 | SSE |
| `/api/pdf/pages` | POST | 提取 PDF 页面图片 | HTTP |
| `/api/csv/upload` | POST | 上传 CSV 文件 | HTTP |
| `/api/csv/list` | GET | 获取 CSV 文件列表 | HTTP |
| `/api/csv/query` | POST | 自然语言查询 CSV | HTTP |
| `/api/images/{filename}` | GET | 获取检索到的图片 | HTTP |

### 系统

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 健康检查 |
| `/api/models` | GET | 获取可用模型列表 |
| `/api/knowledge-bases` | GET | 获取知识库列表 |

## SSE 流式通信

聊天接口使用 Server-Sent Events（SSE）实现流式响应，格式如下：

```
data: {"type":"content_delta","content":"你","timestamp":"2026-01-01T00:00:00"}

data: {"type":"content_delta","content":"好","timestamp":"2026-01-01T00:00:01"}

data: {"type":"message_complete","full_content":"你好！","references":[],"timestamp":"2026-01-01T00:00:02"}

data: [DONE]
```

- `content_delta` — 内容增量，每个 token 实时推送
- `message_complete` — 消息完成，包含完整内容和引用信息
- `error` — 错误信息

## 核心工作流

### 聊天流程

```
用户输入 → 前端构建多模态消息 → POST /api/chat/stream
  → ChatService 智能选择模型
  → 转换为 LangChain 消息格式
  → 创建 Agent（绑定工具）
  → LLM 流式生成
  → SSE 逐 token 推送到前端
  → 提取引用信息
  → 消息保存到 SQLite
```

### PDF 处理流程

```
上传 PDF → 前端读取为 Base64 → POST /api/pdf/process
  → PyMuPDF 解析文档
  → OCR 文字识别
  → 智能分块（Chunking）
  → 流式返回处理进度
  → 前端展示解析步骤
  → 提取的文档块用于 RAG 检索
```

### 多模态消息构建

前端将文本、图片、音频、PDF 统一为 `content_blocks` 数组：

```typescript
content_blocks: [
  { type: "text", content: "请分析这张图片" },
  { type: "image", content: "data:image/jpeg;base64,..." },
  { type: "audio", content: "", transcription: "语音转写文本" },
  { type: "pdf", content: "document.pdf", filename: "document.pdf" }
]
```

后端将其转换为 LangChain 多模态消息格式发送给 LLM。

## 键盘快捷键

| 快捷键 | 功能 |
|--------|------|
| `Enter` | 发送消息 |
| `Shift + Enter` | 换行 |
| `Ctrl/Cmd + U` | 上传 PDF |
| `Ctrl/Cmd + I` | 上传图片 |
| `Ctrl/Cmd + C` | 上传 CSV |
| `Ctrl/Cmd + M` | 上传音频 |
| `Esc` | 关闭弹窗/抽屉 |

## 生产构建

### 前端

```bash
cd frontend
npm run build
# 构建产物在 dist/ 目录
```

### 后端

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 许可证

MIT License
