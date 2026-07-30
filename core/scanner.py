from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple
import subprocess
import json
import logging
from core.language_detector import detect_language

logger = logging.getLogger("Subslate")

VIDEO_EXTENSIONS = {".mkv", ".mp4", ".avi", ".mov", ".wmv", ".m4v", ".ts", ".webm"}
SUBTITLE_EXTENSIONS = {
    ".srt", ".ass", ".ssa", ".vtt", ".ttml", ".dfxp", 
    ".sbv", ".sub", ".smi", ".rt", ".stl", ".usf", ".idx"
}
SPECIAL_TAGS = {"forced", "commentary", "sdh", "cc"}

@dataclass
class SubtitleFile:
    path: Path
    language: Optional[str] = None
    special: Optional[str] = None

@dataclass
class MovieEntry:
    folder: Path
    video: Optional[Path] = None
    subtitles: List[SubtitleFile] = field(default_factory=list)

    def has_language(self, lang_code: str) -> bool:
        return any(s.language == lang_code and s.special is None for s in self.subtitles)

def detect_special(filename: str) -> Optional[str]:
    name = filename.lower()
    for tag in SPECIAL_TAGS:
        if tag in name: return tag
    return None

def check_ffmpeg_status() -> Tuple[bool, str]:
    try:
        res1 = subprocess.run(["ffprobe", "-version"], capture_output=True, text=True, timeout=3)
        if res1.returncode != 0: return False, "ffprobe returned non-zero code."
        
        res2 = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, timeout=3)
        if res2.returncode != 0: return False, "ffmpeg returned non-zero code."
            
        return True, "FFmpeg and FFprobe active."
    except FileNotFoundError:
        return False, "FFmpeg/FFprobe (.exe) executables not found."
    except Exception as e:
        return False, f"FFmpeg error: {str(e)}"

def extract_embedded_subtitles(video_path: Path) -> List[Path]:
    extracted_files = []
    try:
        cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", str(video_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if result.returncode != 0: return extracted_files
        
        data = json.loads(result.stdout)
        sub_index = 0
        for stream in data.get("streams", []):
            if stream.get("codec_type") == "subtitle":
                tags = stream.get("tags", {})
                lang = tags.get("language", f"track{sub_index}")
                
                out_srt = video_path.with_name(f"{video_path.stem}.embedded_{lang}.srt")
                if not out_srt.exists():
                    logger.info(f"Extracting embedded subtitle: {video_path.name} -> {lang}")
                    extract_cmd = ["ffmpeg", "-y", "-i", str(video_path), "-map", f"0:{stream['index']}", str(out_srt)]
                    subprocess.run(extract_cmd, capture_output=True, timeout=10)
                
                if out_srt.exists(): extracted_files.append(out_srt)
                sub_index += 1
    except Exception as e:
        logger.debug(f"Embedded subtitle extraction error ({video_path.name}): {e}")
        
    return extracted_files

class MovieScanner:
    def __init__(self, root_folder: str):
        self.root = Path(root_folder)

    def scan(self) -> List[MovieEntry]:
        movies: Dict[Path, MovieEntry] = {}
        
        for file in self.root.rglob("*"):
            if not file.is_file(): continue
            folder = file.parent
            if folder not in movies: movies[folder] = MovieEntry(folder=folder)
            ext = file.suffix.lower()

            if ext in VIDEO_EXTENSIONS:
                if movies[folder].video is None: movies[folder].video = file
            elif ext in SUBTITLE_EXTENSIONS:
                subtitle = SubtitleFile(
                    path=file,
                    language=detect_language(file),
                    special=detect_special(file.name)
                )
                movies[folder].subtitles.append(subtitle)
        return list(movies.values())