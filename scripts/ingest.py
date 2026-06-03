import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rag.chunker import build_chunks, load_documents
from rag.config import DATA_DIR
from rag.embedding import EmbeddingService
from rag.es_client import ESClient


def main(recreate: bool = False) -> None:
    print("加载知识库文档...")
    documents = load_documents()
    if not documents:
        print(f"未在 {DATA_DIR} 找到 .txt 或 .md 文件，请先添加知识库文档。")
        sys.exit(1)

    print(f"共 {len(documents)} 篇文档")
    chunks = build_chunks(documents)
    print(f"切块完成，共 {len(chunks)} 个片段")

    print("加载 Embedding 模型（首次运行会下载模型，请耐心等待）...")
    embedding = EmbeddingService.get_instance()

    print("向量化中...")
    texts = [c["text"] for c in chunks]
    vectors = embedding.encode_documents(texts)

    for chunk, vector in zip(chunks, vectors):
        chunk["embedding"] = vector

    print("写入 Elasticsearch...")
    es = ESClient()
    if not es.ping():
        print("无法连接 Elasticsearch，请先运行: docker compose up -d")
        sys.exit(1)

    es.create_index(recreate=recreate)
    count = es.bulk_index(chunks)
    print(f"建库完成，成功写入 {count} 条记录，索引共 {es.count()} 条。")


if __name__ == "__main__":
    recreate_flag = "--recreate" in sys.argv
    main(recreate=recreate_flag)
