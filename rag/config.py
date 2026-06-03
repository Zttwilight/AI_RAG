import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
_ENV_FILE = PROJECT_ROOT / ".env"
# utf-8-sig 自动去除 Windows 记事本保存的 BOM，避免读不到 DASHSCOPE_API_KEY
load_dotenv(_ENV_FILE, encoding="utf-8-sig")

DASHSCOPE_API_KEY = (
    os.getenv("DASHSCOPE_API_KEY", "").strip()
    or os.getenv("\ufeffDASHSCOPE_API_KEY", "").strip()
)
ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ES_INDEX = os.getenv("ES_INDEX", "rag_chunks")
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen-turbo")
TOP_K = int(os.getenv("TOP_K", "5"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-large-zh-v1.5")
EMBEDDING_DIMS = 1024
DATA_DIR = PROJECT_ROOT / "data"
