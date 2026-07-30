import pysubs2
import html
from pathlib import Path

def parse_subtitle(file_path: Path) -> pysubs2.SSAFile:
    subs = pysubs2.load(str(file_path), encoding="utf-8")
    for line in subs:
        line.text = html.unescape(line.text)
    return subs