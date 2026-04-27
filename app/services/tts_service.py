import asyncio
import wave
import warnings
from io import BytesIO
import torch
import torchaudio
from piper import PiperVoice
from app.config import Config

class TTSService:
    def __init__(self):
        self.voice = PiperVoice.load(Config.PIPER_MODEL_PATH)

    def _synthesize_sync(self, text: str) -> bytes:
        wav_io = BytesIO()
        with wave.open(wav_io, "wb") as wav_file:
            self.voice.synthesize_wav(text, wav_file)
        wav_io.seek(0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            waveform, sr = torchaudio.load(wav_io, format="wav")
        if sr != Config.SAMPLE_RATE:
            waveform = torchaudio.functional.resample(waveform, sr, Config.SAMPLE_RATE)
        int16 = (waveform.squeeze(0).clamp(-1.0, 1.0) * 32767).short()
        return int16.numpy().tobytes()

    async def synthesize(self, text: str) -> bytes:
        return await asyncio.to_thread(self._synthesize_sync, text)
