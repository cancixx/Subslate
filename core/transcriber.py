from faster_whisper import WhisperModel
import pysubs2
from pathlib import Path
import logging

logger = logging.getLogger("Subslate")

class AudioTranscriber:
    def __init__(self, model_size="large-v3-turbo", device="cuda"):
        self.model_size = model_size
        self.device = device
        self.model = None

    def _load_model(self):
        if not self.model:
            logger.info("Loading Faster-Whisper (Turbo & VAD) model...")
            try:
                self.model = WhisperModel(self.model_size, device="cuda", compute_type="float16")
            except Exception as e:
                logger.warning(f"GPU/CUDA could not be initialized ({e}). Switching to CPU (int8) mode...")
                self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

    def generate_subtitle(self, video_path: Path):
        self._load_model()
        logger.info(f"Extracting audio and generating subtitles: {video_path.name}")
        
        segments, info = self.model.transcribe(
            str(video_path), 
            beam_size=2,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500, speech_pad_ms=200)
        )
        logger.info(f"Detected source language: {info.language}")
        
        subs = pysubs2.SSAFile()
        for segment in segments:
            text = segment.text.strip()
            if text:
                subs.append(pysubs2.SSAEvent(
                    start=int(segment.start * 1000), 
                    end=int(segment.end * 1000), 
                    text=text
                ))
        
        output_srt_path = video_path.with_name(f"{video_path.stem}.{info.language}.srt")
        subs.save(str(output_srt_path), encoding="utf-8")
        
        return output_srt_path, info.language