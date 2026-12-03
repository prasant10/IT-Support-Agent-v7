from pathlib import Path
from config import KNOWLEDGE_BASE_PATH


def load_markdown_documents() -> list[dict]:
    root = Path(KNOWLEDGE_BASE_PATH)
    if not root.exists():
        raise FileNotFoundError(f"Knowledge base folder not found: {root}")
    docs = []
    for path in sorted(root.rglob("*.md")):
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        if text:
            docs.append({"source": path.name, "path": str(path), "text": text})
    if not docs:
        raise ValueError(f"No Markdown documents found in {root}")
    return docs
