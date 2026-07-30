import json
from pathlib import Path
from typing import Dict, Any, List

class ResumeManager:
    def __init__(self, state_file: str = "resume_state.json"):
        self.state_file = Path(state_file)
        self.data: Dict[str, Any] = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        if self.state_file.exists():
            try: return json.loads(self.state_file.read_text(encoding="utf-8"))
            except Exception: return {}
        return {}

    def _save_state(self):
        try: self.state_file.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception: pass

    def get_folder_key(self, root_folder: Path) -> str:
        return str(root_folder.resolve()).lower()

    def can_resume(self, root_folder: Path) -> bool:
        key = self.get_folder_key(root_folder)
        if key in self.data: return self.data[key].get("status") == "in_progress"
        return False

    def start_job(self, root_folder: Path, targets: List[str]):
        key = self.get_folder_key(root_folder)
        self.data[key] = {
            "status": "in_progress",
            "targets": targets,
            "completed_files": self.data.get(key, {}).get("completed_files", [])
        }
        self._save_state()

    def mark_file_done(self, root_folder: Path, file_path: Path):
        key = self.get_folder_key(root_folder)
        if key in self.data:
            files = set(self.data[key].get("completed_files", []))
            files.add(str(file_path.resolve()))
            self.data[key]["completed_files"] = list(files)
            self._save_state()

    def is_file_done(self, root_folder: Path, file_path: Path) -> bool:
        key = self.get_folder_key(root_folder)
        if key in self.data: return str(file_path.resolve()) in self.data[key].get("completed_files", [])
        return False

    def mark_completed(self, root_folder: Path):
        key = self.get_folder_key(root_folder)
        if key in self.data:
            self.data[key]["status"] = "completed"
            self._save_state()

    def get_saved_targets(self, root_folder: Path) -> List[str]:
        key = self.get_folder_key(root_folder)
        if key in self.data: return self.data[key].get("targets", [])
        return []