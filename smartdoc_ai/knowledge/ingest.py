from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from smartdoc_ai.integrations.vectorstore.store import vector_db

class KnowledgeIngestor:
    """
    负责将文档切块并向量化存入 VectorStore
    """
    def __init__(self):
        self.vector_store = vector_db
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""]
        )

    def ingest_text(self, text: str, metadata: dict = None) -> int:
        """
        使用递归字符分块切分文本并摄入。返回写入的 chunk 数量。
        """
        chunks = [c for c in self.splitter.split_text(text) if c.strip()]

        docs = [
            Document(page_content=chunk, metadata=metadata or {})
            for chunk in chunks
        ]

        if docs:
            self.vector_store.add_documents(docs)
            print(f"[Knowledge Ingestor] Ingested {len(docs)} chunks.")

        return len(docs)
        
    def ingest_file(self, file_path: str):
        """
        读取文件并摄入。
        """
        # MVP 仅演示读取 txt 文件
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.ingest_text(content, metadata={"source": file_path})
        except Exception as e:
            print(f"[Knowledge Ingestor] Failed to ingest file {file_path}: {e}")
