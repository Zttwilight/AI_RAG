from rag.config import TOP_K
from rag.embedding import EmbeddingService
from rag.es_client import ESClient
from rag.llm import QwenLLM


class RAGPipeline:
    def __init__(self):
        self.embedding = EmbeddingService.get_instance()
        self.es = ESClient()
        self.llm = QwenLLM()

    def ask(self, question: str, top_k: int = TOP_K) -> dict:
        query_vector = self.embedding.encode_query(question)
        hits = self.es.knn_search(query_vector, k=top_k)

        if not hits:
            return {
                "answer": "知识库中暂无相关内容，请先运行建库脚本 ingest.py。",
                "sources": [],
                "context": "",
            }

        context = "\n\n---\n\n".join(
            f"[来源: {h['source']}]\n{h['text']}" for h in hits
        )
        answer = self.llm.generate(context, question)

        return {
            "answer": answer,
            "sources": hits,
            "context": context,
        }
