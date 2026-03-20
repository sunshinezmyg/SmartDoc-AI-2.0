import os
from typing import List
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# 定义本地向量库存储路径
CHROMA_DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chroma_db")

class VectorStoreManager:
    """
    基于 ChromaDB 的本地向量库管理器。
    使用 HuggingFaceEmbeddings (本地模型，轻量级) 进行向量化。
    """
    def __init__(self):
        # 也可以换成 OpenAIEmbeddings() 但需要 api_key 并且会产生费用，
        # 本地部署通常推荐使用 HuggingFace 的 sentence-transformers 模型
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # 初始化 Chroma 向量库，持久化到本地文件系统
        self.vector_store = Chroma(
            collection_name="smartdoc_knowledge",
            embedding_function=self.embeddings,
            persist_directory=CHROMA_DB_DIR
        )

    def add_documents(self, documents: List[Document]):
        """
        添加文档片段到 ChromaDB 向量库并持久化。
        """
        if documents:
            self.vector_store.add_documents(documents)
            print(f"[VectorStore] Successfully added {len(documents)} documents to ChromaDB.")

    def similarity_search(self, query: str, k: int = 3) -> List[Document]:
        """
        基于向量相似度检索最相关的 k 个文档片段。
        """
        print(f"[VectorStore] Performing similarity search for: {query}")
        results = self.vector_store.similarity_search(query, k=k)
        return results

    def get_collection_info(self) -> dict:
        """
        返回知识库基本信息：文档总数、元数据字段、样例内容。
        """
        try:
            result = self.vector_store._collection.get(include=["documents", "metadatas"])
            docs = result.get("documents", []) or []
            metas = result.get("metadatas", []) or []
            ids = result.get("ids", []) or []

            all_keys = set()
            for m in metas:
                if m:
                    all_keys.update(m.keys())

            return {
                "total": len(docs),
                "metadata_fields": list(all_keys),
                "sample": [
                    {"id": ids[i], "content": docs[i][:200] if docs[i] else "", "metadata": metas[i]}
                    for i in range(min(5, len(docs)))
                ]
            }
        except Exception as e:
            return {"error": str(e), "total": 0, "metadata_fields": [], "sample": []}

# 导出一个全局单例供应用调用
vector_db = VectorStoreManager()
