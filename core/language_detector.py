import re
import html
from pathlib import Path
from langdetect import detect, DetectorFactory
import pysubs2

DetectorFactory.seed = 0

LANG_MAP = {
    "tr": "tr", "tur": "tr", "turkish": "tr", "turkce": "tr", "türkçe": "tr",
    "en": "en", "eng": "en", "english": "en", "ingilizce": "en",
    "ru": "ru", "rus": "ru", "russian": "ru", "rusca": "ru", "rusça": "ru",
    "es": "es", "spa": "es", "spanish": "es", "ispanyolca": "es",
    "de": "de", "ger": "de", "deu": "de", "german": "de", "almanca": "de",
    "fr": "fr", "fra": "fr", "fre": "fr", "french": "fr", "fransizca": "fr",
    "it": "it", "ita": "it", "italian": "it", "italyanca": "it",
    "pt": "pt", "por": "pt", "portuguese": "pt", "portekizce": "pt",
    "zh": "zh", "chi": "zh", "zho": "zh", "chinese": "zh", "cince": "zh",
    "ja": "ja", "jpn": "ja", "japanese": "ja", "japonca": "ja",
    "ko": "ko", "kor": "ko", "korean": "ko", "korece": "ko",
    "ar": "ar", "ara": "ar", "arabic": "ar", "arapca": "ar",
    "fa": "fa", "fas": "fa", "persian": "fa", "farsca": "fa",
    "ku": "ku", "kur": "ku", "kurdish": "ku", "kurtce": "ku"
}

def detect_language(file_path: Path) -> str:
    filename_clean = file_path.name.lower()
    tokens = re.split(r'[\._\-\s]+', filename_clean)
    for token in tokens:
        token_str = token.strip().lower()
        if token_str in LANG_MAP:
            return LANG_MAP[token_str]

    try:
        subs = pysubs2.load(str(file_path), encoding="utf-8")
        lines = [html.unescape(s.text) for s in subs if s.text.strip()]
        
        if not lines: return "unknown"
        first_10 = lines[:10]
        last_10 = lines[-10:] if len(lines) >= 20 else lines[10:]
        combined_text = " ".join(first_10 + last_10)

        clean_text = re.sub(r'<[^>]+>|\{[^}]+\}', '', combined_text).strip()
        if not clean_text: return "unknown"

        detected = detect(clean_text).lower()
        return LANG_MAP.get(detected, detected)
    except Exception:
        return "unknown"