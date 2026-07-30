import json
from pathlib import Path

class CacheManager:
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)

    def _get_key_path(self, file_path: Path) -> Path:
        safe_name = str(file_path).replace("\\", "_").replace("/", "_").replace(":", "")
        return self.cache_dir / f"{safe_name}.json"

    def is_processed(self, file_path: Path) -> bool:
        return self._get_key_path(file_path).exists()

    def mark_processed(self, file_path: Path):
        self._get_key_path(file_path).write_text(json.dumps({"status": "completed"}), encoding="utf-8")