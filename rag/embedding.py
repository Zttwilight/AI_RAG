from sentence_transformers import SentenceTransformer

from rag.config import EMBEDDING_MODEL

QUERY_PREFIX = "为这个句子生成表示以用于检索相关文章："


class EmbeddingService:
    _instance: "EmbeddingService | None" = None

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model = SentenceTransformer(model_name)

    @classmethod
    def get_instance(cls) -> "EmbeddingService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def encode_documents(self, texts: list[str], batch_size: int = 32) -> list[list[float]]:
        vectors = self.model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=len(texts) > 10,
        )
        return [v.tolist() for v in vectors]

    def encode_query(self, question: str) -> list[float]:
        vector = self.model.encode(
            QUERY_PREFIX + question,
            normalize_embeddings=True,
        )
        return vector.tolist()
