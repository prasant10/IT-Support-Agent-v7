import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini")
OPENAI_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
OPENAI_EMBEDDING_DIMENSIONS = int(os.getenv("OPENAI_EMBEDDING_DIMENSIONS", "1536"))

DATABASE_PATH = Path(os.getenv("DATABASE_PATH", str(ROOT_DIR / "database" / "it_support.db")))
CHECKPOINT_PATH = Path(os.getenv("CHECKPOINT_PATH", str(ROOT_DIR / "database" / "checkpoints.db")))
KNOWLEDGE_BASE_PATH = Path(os.getenv("KNOWLEDGE_BASE_PATH", str(ROOT_DIR / "knowledge_base")))
VECTOR_STORE_PATH = Path(os.getenv("VECTOR_STORE_PATH", str(ROOT_DIR / "database" / "faiss_openai")))

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "900"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "140"))
RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", "4"))
