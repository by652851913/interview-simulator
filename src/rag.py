"""
RAG 知识检索管道 — 加载 → 切分 → 向量化 → 检索
"""
import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# 国内用户使用 HuggingFace 镜像站
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")


class RAGPipeline:
    """RAG 管道：管理文档加载、向量化和检索"""

    def __init__(self, data_dir: str = "data", persist_dir: str = "vector_store"):
        self.data_dir = data_dir
        self.persist_dir = persist_dir

        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )

        self.vector_store = None
        self._init_vector_store()

    def _init_vector_store(self):
        """初始化向量存储：如果已存在则加载，否则构建"""
        if os.path.exists(self.persist_dir) and os.listdir(self.persist_dir):
            self.vector_store = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings,
            )
        else:
            self._build_index()

    def _build_index(self):
        """从 data/ 目录加载文档，切分后构建向量索引"""
        documents = []
        for filename in os.listdir(self.data_dir):
            if filename.endswith(".txt"):
                filepath = os.path.join(self.data_dir, filename)
                loader = TextLoader(filepath, encoding="utf-8")
                documents.extend(loader.load())

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""],
        )
        chunks = text_splitter.split_documents(documents)

        self.vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_dir,
        )

    def retrieve(self, query: str, mode: str = "tech_python", k: int = 3) -> list[str]:
        """检索与查询最相关的文档片段"""
        if self.vector_store is None:
            return []

        search_filter = None
        if mode == "tech_python":
            search_filter = {"source": {"$in": [
                os.path.join(self.data_dir, "python_basics.txt"),
                os.path.join(self.data_dir, "python_advanced.txt"),
            ]}}
        elif mode == "tech_ai":
            search_filter = {"source": os.path.join(self.data_dir, "ml_ai.txt")}
        elif mode == "behavioral":
            search_filter = {"source": os.path.join(self.data_dir, "behavioral.txt")}

        results = self.vector_store.similarity_search(
            query, k=k, filter=search_filter
        )
        return [doc.page_content for doc in results]
