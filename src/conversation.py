"""
LangChain 对话链 — ChatOpenAI + ConversationBufferWindowMemory
"""
import os
from langchain_openai import ChatOpenAI
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_classic.chains import ConversationChain

from src.prompts import build_prompt, get_mode_config


class InterviewConversation:
    """面试对话管理器：封装 LangChain 对话链和记忆"""

    def __init__(self):
        # DeepSeek API（OpenAI 兼容格式）
        self.llm = ChatOpenAI(
            model="deepseek-chat",
            openai_api_key=os.environ.get("DEEPSEEK_API_KEY"),
            openai_api_base="https://api.deepseek.com/v1",
            temperature=0.8,
            max_tokens=512,
        )

        self.memory = ConversationBufferWindowMemory(
            k=6,  # 保留最近 6 轮对话
            return_messages=True,
        )
        self.chain = None
        self.current_mode = "tech_python"

    def generate(
        self, user_input: str, context_docs: list[str], mode: str = "tech_python"
    ) -> str:
        """生成面试官回复"""
        # 如果切换了模式或首次调用，重建 chain
        if self.chain is None or mode != self.current_mode:
            self.current_mode = mode
            prompt = build_prompt(mode, context_docs)
            self.chain = ConversationChain(
                llm=self.llm,
                prompt=prompt,
                memory=self.memory,
                verbose=False,
            )

        response = self.chain.invoke({"input": user_input})
        return response.get("response", "")

    def reset(self):
        """重置对话记忆"""
        self.memory.clear()
        self.chain = None
