from pathlib import Path

from rag.config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR


def load_documents(data_dir: Path = DATA_DIR) -> list[dict[str, str]]:
    documents = []
    if not data_dir.exists():
        return documents

    for path in sorted(data_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".txt", ".md"}:
            continue
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        documents.append(
            {
                "doc_id": path.stem,
                "source": path.name,
                "text": text,
            }
        )
    return documents


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def build_chunks(documents: list[dict[str, str]]) -> list[dict[str, str]]:
    all_chunks = []
    for doc in documents:
        pieces = chunk_text(doc["text"])
        for i, piece in enumerate(pieces):
            all_chunks.append(
                {
                    "doc_id": doc["doc_id"],
                    "chunk_id": f"{doc['doc_id']}_{i}",
                    "source": doc["source"],
                    "text": piece,
                }
            )
    return all_chunks
