import numpy as np
from pydub import AudioSegment

def bytes_to_float_array(audio_bytes: bytes, sample_rate: int = 16000) -> np.ndarray:
    audio = AudioSegment.from_raw(audio_bytes, sample_rate=sample_rate, channels=1, sample_width=2)
    return np.array(audio.get_array_of_samples(), dtype=np.float32) / 32768.0
