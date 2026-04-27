import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "phi3.5:latest")
    WHISPER_MODEL = "small"          # base, small, medium – small is fastest on M1
    SAMPLE_RATE = 16000
    VAD_CHUNK_SAMPLES = 512          # silero-vad requires 512 samples at 16kHz
    VAD_THRESHOLD = 0.5
    SILENCE_DURATION_MS = 700        # end of utterance
    MAX_RESPONSE_TIME_MS = 500
    # Download piper voice: venv/bin/python -m piper.download_voices en_US-ryan-medium ~/.local/share/piper
    PIPER_MODEL_PATH = os.getenv("PIPER_MODEL_PATH", os.path.expanduser("~/.local/share/piper/en_US-ryan-medium.onnx"))
