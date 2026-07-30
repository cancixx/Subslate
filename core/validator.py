from typing import List
import logging

logger = logging.getLogger("Subslate")

def validate_translation(original_lines: List[str], translated_lines: List[str]) -> bool:
    """Checks if ai changed the timeline or line count."""
    if len(original_lines) != len(translated_lines):
        logger.warning(f"Validation Error:Input {len(original_lines)} line, Output {len(translated_lines)} line.")
        return False
        

    return True