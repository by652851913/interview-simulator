# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 启动与运行

```bash
# 安装依赖
pip install -r requirements.txt

# 启动 Flask 开发服务器（debug 模式，端口 5000）
python app.py
```

需要 `DEEPSEEK_API_KEY` 环境变量（写在 `.env` 文件中，自动加载）。

## 架构概览

```
用户消息 → Flask /api/chat
           ├─ RAGPipeline.retrieve()   # 从向量库检索相关知识点
           └─ InterviewConversation.generate()  # 调用 DeepSeek 生成面试官回复
              └─ ConversationChain (LangChain)
                   ├─ ChatPromptTemplate (系统角色 + 历史 + 用户输入)
                   ├─ ConversationBufferWindowMemory (k=6, 仅内存)
                   └─ ChatOpenAI → DeepSeek API
```

### 三层核心模块

**`src/rag.py`** — RAG 检索管道。首次启动时加载 `data/*.txt` → `RecursiveCharacterTextSplitter` 切分（chunk_size=300, overlap=50）→ `HuggingFaceEmbeddings`（all-MiniLM-L6-v2, CPU）→ Chroma 向量库持久化到 `vector_store/`。后续启动直接加载已有向量库。`retrieve()` 根据 mode 用 Chroma metadata filter 限定检索的源文件。

**`src/prompts.py`** — System prompt 模板引擎。`build_prompt()` 将面试模式配置 + RAG 检索结果注入 `SYSTEM_TEMPLATE`，返回 `ChatPromptTemplate`。Prompt 结构：角色定义 → 面试模式描述 → 目标岗位背景 → RAG 参考知识 → 7 条行为规则 → 模式特定规则。

**`src/conversation.py`** — 对话管理器。封装 `ConversationChain`，切换面试模式时重建 chain（新的 prompt + 清空的 memory）。`memory.clear()` 只清空当前会话，不做持久化。

### 数据流

- `data/` — 知识库源文件（`python_basics.txt`, `python_advanced.txt`, `ml_ai.txt`, `behavioral.txt`, `job_description.txt`）
- `vector_store/` — Chroma 持久化向量库，首次启动自动构建，之后复用
- 前端通过 `POST /api/chat` 发送 `{message, mode}`，`POST /api/reset` 清空记忆

### 前端

单页面聊天 UI（`templates/index.html` + `static/js/app.js`），无框架。模式选择框切换时后续请求会带新的 `mode` 参数，后端据此切换 RAG 过滤器和重建 prompt。重置按钮调用 `/api/reset` 清空后端记忆并清空聊天区。
