from silero_vad import load_silero_vad, VADIterator
import numpy as np

class VADService:
    def __init__(self):
        self.model = load_silero_vad()
        self.vad_iterator = VADIterator(
            self.model,
            threshold=0.5,
            sampling_rate=16000,
            min_silence_duration_ms=700,
        )

    def process_chunk(self, audio_chunk: np.ndarray) -> dict:
        """Returns {'speech': bool, 'end_of_speech': bool}"""
        result = self.vad_iterator(audio_chunk)
        if result is None:
            return {"speech": False, "end_of_speech": False}
        if "end" in result:
            return {"speech": False, "end_of_speech": True}
        # 'start' key — speech just began
        return {"speech": True, "end_of_speech": False}
