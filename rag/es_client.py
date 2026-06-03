from typing import Any

from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk

from rag.config import ES_HOST, ES_INDEX, EMBEDDING_DIMS, TOP_K


class ESClient:
    def __init__(self, host: str = ES_HOST, index: str = ES_INDEX):
        self.index = index
        self.es = Elasticsearch(host)

    def ping(self) -> bool:
        try:
            return bool(self.es.ping())
        except Exception:
            return False

    def count(self) -> int:
        if not self.es.indices.exists(index=self.index):
            return 0
        return int(self.es.count(index=self.index)["count"])

    def create_index(self, recreate: bool = False) -> None:
        if self.es.indices.exists(index=self.index):
            if recreate:
                self.es.indices.delete(index=self.index)
            else:
                return

        mapping = {
            "mappings": {
                "properties": {
                    "doc_id": {"type": "keyword"},
                    "chunk_id": {"type": "keyword"},
                    "source": {"type": "keyword"},
                    "text": {"type": "text"},
                    "embedding": {
                        "type": "dense_vector",
                        "dims": EMBEDDING_DIMS,
                        "index": True,
                        "similarity": "cosine",
                    },
                }
            }
        }
        self.es.indices.create(index=self.index, body=mapping)

    def bulk_index(self, documents: list[dict[str, Any]]) -> int:
        if not documents:
            return 0

        actions = [
            {
                "_index": self.index,
                "_id": doc["chunk_id"],
                "_source": doc,
            }
            for doc in documents
        ]
        success, _ = bulk(self.es, actions, raise_on_error=True)
        self.es.indices.refresh(index=self.index)
        return success

    def knn_search(
        self,
        query_vector: list[float],
        k: int = TOP_K,
        num_candidates: int | None = None,
    ) -> list[dict[str, Any]]:
        if num_candidates is None:
            num_candidates = max(k * 10, 50)

        response = self.es.search(
            index=self.index,
            knn={
                "field": "embedding",
                "query_vector": query_vector,
                "k": k,
                "num_candidates": num_candidates,
            },
            _source=["text", "source", "chunk_id", "doc_id"],
        )

        hits = []
        for hit in response["hits"]["hits"]:
            hits.append(
                {
                    "chunk_id": hit["_source"].get("chunk_id"),
                    "doc_id": hit["_source"].get("doc_id"),
                    "source": hit["_source"].get("source"),
                    "text": hit["_source"].get("text"),
                    "score": hit.get("_score"),
                }
            )
        return hits
