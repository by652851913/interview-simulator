# 智能招聘面试模拟系统

基于 RAG + DeepSeek 大模型的 AI 面试模拟平台，支持多种面试模式，帮助求职者进行针对性的模拟面试练习。

## 功能特性

- **四种面试模式**：Python 技术面、AI/机器学习技术面、HR 行为面、综合面试
- **RAG 知识检索**：基于 Chroma 向量数据库，从知识库中检索相关内容辅助提问
- **上下文记忆**：保留最近 6 轮对话，模拟真实面试的连续追问体验
- **流式对话**：口语化中文交流，像真人面试官一样自然
- **一键重置**：随时重新开始面试

## 技术架构

```
用户消息 → Flask /api/chat
           ├─ RAGPipeline.retrieve()     # Chroma 向量检索相关知识点
           └─ InterviewConversation.generate()  # 调用 DeepSeek 生成面试官回复
              └─ ConversationChain (LangChain)
                   ├─ ChatPromptTemplate（系统角色 + 历史 + 用户输入）
                   ├─ ConversationBufferWindowMemory（k=6）
                   └─ ChatOpenAI → DeepSeek API
```

### 核心模块

| 模块 | 文件 | 说明 |
|------|------|------|
| Flask 入口 | `app.py` | 路由控制、RAG 与对话实例管理 |
| RAG 管道 | `src/rag.py` | 文档加载 → 文本切分 → 向量化 → 相似度检索 |
| Prompt 引擎 | `src/prompts.py` | 面试官 System Prompt 模板，注入角色、背景、规则 |
| 对话管理 | `src/conversation.py` | LangChain 对话链封装，模式切换与记忆管理 |

### 知识库

`data/` 目录下的知识库源文件：

- `python_basics.txt` — Python 基础知识
- `python_advanced.txt` — Python 进阶知识
- `ml_ai.txt` — 机器学习与 AI 知识
- `behavioral.txt` — 行为面试题库
- `job_description.txt` — 目标岗位描述（用于 Prompt 背景注入）

## 快速开始

### 环境要求

- Python 3.10+
- DeepSeek API Key

### 安装与运行

```bash
# 1. 克隆项目
git clone https://github.com/by652851913/interview-simulator.git
cd interview-simulator

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API Key
echo 'DEEPSEEK_API_KEY=your-api-key-here' > .env

# 4. 启动服务
python app.py
```

访问 `http://localhost:5000` 即可使用。

### 依赖项

```
langchain >= 0.3.0
langchain-openai >= 0.3.0
langchain-chroma >= 0.2.0
chromadb >= 0.5.0
flask >= 3.0.0
python-dotenv >= 1.0.0
sentence-transformers >= 3.0.0
langchain-huggingface >= 1.0.0
```

首次启动时会自动从 `data/` 目录构建向量索引并持久化到 `vector_store/`，后续启动直接加载。

## API 接口

### `POST /api/chat`

发送消息并与 AI 面试官对话。

**请求体：**

```json
{
  "message": "我熟悉 Python 的装饰器和生成器",
  "mode": "tech_python"
}
```

**响应：**

```json
{
  "reply": "好的，那请你说说装饰器的实现原理，以及它在实际项目中有哪些应用场景？"
}
```

`mode` 可选值：`tech_python` | `tech_ai` | `behavioral` | `comprehensive`

### `POST /api/reset`

重置当前会话，清空对话记忆。

## 项目结构

```
interview-simulator/
├── app.py                  # Flask 主入口
├── requirements.txt        # Python 依赖
├── src/
│   ├── __init__.py
│   ├── rag.py              # RAG 检索管道
│   ├── prompts.py          # System Prompt 模板
│   └── conversation.py     # 对话管理器
├── data/                   # 知识库源文件
├── templates/
│   └── index.html          # 聊天界面
├── static/
│   └── js/app.js           # 前端逻辑
└── vector_store/           # Chroma 向量库（自动生成）
```

## License

MIT
