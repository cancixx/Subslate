from pathlib import Path
from typing import List, Callable, Optional
import ctranslate2
from transformers import AutoTokenizer
from huggingface_hub import snapshot_download
import logging

logger = logging.getLogger("Subslate")

FLORES_MAP = {
    "tr": "tur_Latn", "en": "eng_Latn", "ru": "rus_Cyrl",
    "es": "spa_Latn", "de": "deu_Latn", "fr": "fra_Latn",
    "it": "ita_Latn", "pt": "por_Latn", "zh": "zho_Hans",
    "ja": "jpn_Jpan", "ko": "kor_Hang", "ar": "arb_Arab"
}

class TranslationError(Exception):
    pass

class NLLBTranslator:
    def __init__(self, model_repo: str, log_callback: Optional[Callable[[str, str], None]] = None):
        self.model_repo = model_repo
        self.log_callback = log_callback
        self.tokenizer = None
        self.translator = None
        self.models_dir = Path("models")
        self.models_dir.mkdir(exist_ok=True)

    def _log(self, msg: str, level: str = "info"):
        if self.log_callback: self.log_callback(msg, level)
        logger.info(msg)

    def load_model(self):
        if self.translator is not None: return

        folder_name = self.model_repo.replace("/", "_")
        local_model_path = self.models_dir / folder_name

        if not local_model_path.exists() or not any(local_model_path.iterdir()):
            self._log(f"Model ({self.model_repo}) not found in local storage.", level="warning")
            self._log("Starting automatic download via HuggingFace (Please wait)...", level="warning")
            
            try:
                snapshot_download(repo_id=self.model_repo, local_dir=str(local_model_path), resume_download=True)
                self._log("Model download completed successfully!", level="success")
            except Exception as e:
                self._log(f"Model download error: {str(e)}", level="error")
                raise TranslationError(f"Failed to download model: {e}")

        self._log("Loading NLLB-200 Engine into memory...")
        
        try: self.tokenizer = AutoTokenizer.from_pretrained(str(local_model_path), src_lang="eng_Latn")
        except Exception: self.tokenizer = AutoTokenizer.from_pretrained("facebook/nllb-200-distilled-600M", src_lang="eng_Latn")

        try:
            self.translator = ctranslate2.Translator(str(local_model_path), device="cuda", compute_type="float16")
            self._log("CTranslate2 Hardware Acceleration: CUDA (GPU) Active.", level="success")
        except Exception as e:
            self._log(f"CUDA failed to initialize ({e}). Falling back to CPU (int8/AVX2) mode...", level="warning")
            self.translator = ctranslate2.Translator(str(local_model_path), device="cuda", compute_type="float16")

    def translate_chunk(self, lines: List[str], src_lang_code: str, tgt_lang_code: str) -> List[str]:
        if not lines: return []
        self.load_model()
        src_flores = FLORES_MAP.get(src_lang_code, "eng_Latn")
        tgt_flores = FLORES_MAP.get(tgt_lang_code, "tur_Latn")

        self.tokenizer.src_lang = src_flores
        processed_lines = [line if line.strip() else "." for line in lines]
        
        source_tokens = [self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(text)) for text in processed_lines]
        target_prefix = [[tgt_flores]] * len(lines)

        try:
            results = self.translator.translate_batch(
                source_tokens, target_prefix=target_prefix,
                batch_type="tokens", max_batch_size=1024, beam_size=2
            )
            translated_lines = []
            for res in results:
                tokens = res.hypotheses[0][1:]
                decoded_text = self.tokenizer.decode(self.tokenizer.convert_tokens_to_ids(tokens))
                translated_lines.append(decoded_text)
            return translated_lines
        except Exception as e:
            raise TranslationError(f"NLLB Translation Error: {str(e)}")