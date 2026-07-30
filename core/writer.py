from pathlib import Path
import pysubs2

def save_subtitle(subs: pysubs2.SSAFile, original_path: Path, output_dir: str, target_lang: str) -> Path:
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    
    stem = original_path.stem
    for tag in [".en", ".eng", ".tr", ".tur", ".turkish", ".english", ".embedded_tr", ".embedded_en"]:
        stem = stem.replace(tag, "")
        
    new_filename = f"{stem}.{target_lang}.srt"
    destination = out_path / new_filename
    
    subs.save(str(destination), encoding="utf-8")
    return destination