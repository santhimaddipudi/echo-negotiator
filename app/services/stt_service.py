import asyncio
import numpy as np
from faster_whisper import WhisperModel

class STTService:
    def __init__(self):
        self.model = WhisperModel("small", device="cpu", compute_type="int8")

    def _transcribe_sync(self, audio: np.ndarray) -> str:
        segments, _ = self.model.transcribe(audio, beam_size=5, vad_filter=True)
        return " ".join(seg.text for seg in segments).strip()

    async def transcribe(self, audio_bytes: bytes) -> str:
        audio = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        return await asyncio.to_thread(self._transcribe_sync, audio)
