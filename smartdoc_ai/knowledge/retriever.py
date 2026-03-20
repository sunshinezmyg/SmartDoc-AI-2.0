from typing import List
from langchain_core.documents import Document
from smartdoc_ai.integrations.vectorstore.store import vector_db

class Retriever:
    """
    负责从 VectorStore 检索相关文档片段。
    """
    def __init__(self):
        self.vector_store = vector_db

    def retrieve(self, query: str, top_k: int = 3) -> List[Document]:
        """
        检索相关文档。
        """
        return self.vector_store.similarity_search(query, k=top_k)
        
    def get_context_string(self, query: str, top_k: int = 3) -> str:
        """
        检索并格式化为字符串上下文。
        """
        docs = self.retrieve(query, top_k)
        if not docs:
            return "无相关历史文档内容。"
            
        context_parts = []
        for i, doc in enumerate(docs):
            source = doc.metadata.get("source", "Unknown")
            context_parts.append(f"[来源 {i+1} - {source}]: {doc.page_content}")
            
        return "\n".join(context_parts)
