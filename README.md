# 🤖 AI Chat Studio

一个从零构建的轻量级 **全栈 + AI 流式对话工作台**，基于 **Python + FastAPI + SQLite + 原生流式前端** 实现，正在持续迭代 RAG 知识库与 AI Agent 能力。

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Streaming-009688?style=flat-square&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Persistent-003B57?style=flat-square&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## ✨ 界面预览

![AI Chat Studio Preview](./docs/preview.png)

---

## 🚀 核心特性（v0.1）

- **实时流式打字机输出**：后端基于 FastAPI `StreamingResponse` + 生成器 `yield`，前端使用 Fetch `ReadableStream` 逐块解码渲染，告别长文本干等。
- **多轮上下文 & 永久记忆**：基于 SQLite 自动建表与持久化存储，重启服务器或刷新网页后对话记录完整保留，支持一键清空历史。
- **安全环境变量管理**：API Key 通过 `.env` 注入，避免敏感密钥硬编码入库。
- **开箱即用**：内置 Swagger 交互接口文档 (`/docs`)，访问根路径即可直接打开暗黑主题聊天界面。

---

## 🏗️ 系统架构

```text
Browser (frontend/index.html)
   │  POST /chat/stream · GET /history · DELETE /history
   ▼
FastAPI Server (backend/main.py)
   ├── StreamingResponse (SSE 实时吐字)
   ├── Pydantic BaseModel (请求体校验)
   ├── SQLite Persistence (backend/database.py -> chat.db)
   └── DeepSeek Chat Completions API (stream=True)
```

---

## 📁 目录结构

```text
ai-chat-studio/
├── backend/
│   ├── main.py          # FastAPI 应用入口与流式对话接口
│   └── database.py      # SQLite 建表与消息增删查封装
├── frontend/
│   └── index.html       # 暗黑主题流式聊天界面
├── docs/
│   └── preview.png      # 界面预览图
├── .env.example         # 环境变量配置模板
├── .gitignore           # 忽略 .env / 虚拟环境 / 数据库文件
├── requirements.txt     # Python 依赖清单
└── README.md
```

---

## 🛠️ 快速开始

### 1. 克隆仓库并安装依赖
```bash
git clone https://github.com/serin05/ai-chat-studio.git
cd ai-chat-studio
pip install -r requirements.txt
```

### 2. 配置环境变量
复制配置模板为 `.env`，并填入你自己的 DeepSeek API Key：
```bash
cp .env.example .env
```
编辑 `.env`：
```env
DEEPSEEK_API_KEY=你的真实Key
```

### 3. 启动服务
```bash
uvicorn backend.main:app --reload
```
启动后在浏览器访问：
- 聊天界面：`http://127.0.0.1:8000`
- API 交互文档：`http://127.0.0.1:8000/docs`

---

## 🗺️ 迭代路线图 (Roadmap)

- [x] **v0.1**：FastAPI 流式输出 + SQLite 永久持久化 + 暗黑聊天前端
- [ ] **v0.2**：RAG 文档知识库问答（PDF/TXT 上传解析、向量检索、引用溯源）
- [ ] **v0.3**：AI Agent 工具调用（Function Calling / MCP）
- [ ] **v1.0**：React + TypeScript + Tailwind 前端重构、多会话管理、用户鉴权与 Docker 一键部署

---

## 📄 License

[MIT License](./LICENSE)
