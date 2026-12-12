import json
from pathlib import Path


class DocumentStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.documents: dict[str, dict] = {}
        self.chunks: list[dict] = []
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            self.documents = data.get("documents", {})
            self.chunks = data.get("chunks", [])

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps({"documents": self.documents, "chunks": self.chunks}, ensure_ascii=False), encoding="utf-8")
        temp.replace(self.path)
