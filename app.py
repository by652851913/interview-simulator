"""
智能招聘面试模拟系统 - Flask 主入口
"""
import os
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

from src.rag import RAGPipeline
from src.conversation import InterviewConversation

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "interview-sim-secret-key")

# 全局实例（服务启动时初始化一次）
rag = None
interview = None

# 面试模式对应的知识库文件
MODE_FILES = {
    "tech_python": ["python_basics.txt", "python_advanced.txt"],
    "tech_ai": ["ml_ai.txt"],
    "behavioral": ["behavioral.txt"],
    "comprehensive": None,  # 检索所有文件
}


def get_rag():
    global rag
    if rag is None:
        rag = RAGPipeline(data_dir="data")
    return rag


def get_interview():
    global interview
    if interview is None:
        interview = InterviewConversation()
    return interview


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()
    mode = data.get("mode", "tech_python")

    if not user_message:
        return jsonify({"error": "消息不能为空"}), 400

    # 1. RAG 检索相关知识
    rag_pipeline = get_rag()
    docs = rag_pipeline.retrieve(user_message, mode=mode)

    # 2. 生成面试官回复
    interview_chain = get_interview()
    reply = interview_chain.generate(user_message, context_docs=docs, mode=mode)

    return jsonify({"reply": reply})


@app.route("/api/reset", methods=["POST"])
def reset():
    global interview
    if interview:
        interview.reset()
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
