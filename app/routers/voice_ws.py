import asyncio
import numpy as np
from fastapi import WebSocket, WebSocketDisconnect
from app.services import VADService, STTService, LLMService, TTSService
from app.config import Config

CHUNK_BYTES = Config.VAD_CHUNK_SAMPLES * 2  # 512 samples × 2 bytes = 1024

class VoiceWS:
    def __init__(self):
        self.vad = VADService()
        self.stt = STTService()
        self.llm = LLMService()
        self.tts = TTSService()
        self.current_tts_task = None

    async def handle(self, websocket: WebSocket):
        await websocket.accept()
        print("Echo Negotiator connected")

        audio_buffer = bytearray()
        try:
            while True:
                data = await websocket.receive_bytes()
                audio_buffer.extend(data)

                if len(audio_buffer) >= CHUNK_BYTES:
                    chunk = np.frombuffer(audio_buffer[-CHUNK_BYTES:], dtype=np.int16).astype(np.float32) / 32768.0
                    vad_result = self.vad.process_chunk(chunk)

                    if vad_result["end_of_speech"]:
                        if self.current_tts_task and not self.current_tts_task.done():
                            self.current_tts_task.cancel()

                        transcript = await self.stt.transcribe(bytes(audio_buffer))
                        audio_buffer.clear()

                        if transcript.strip():
                            print(f"User: {transcript}")
                            response_text = await self.llm.generate(transcript)
                            self.current_tts_task = asyncio.create_task(
                                self.stream_tts(websocket, response_text)
                            )

                await asyncio.sleep(0.03)

        except WebSocketDisconnect:
            print("Client disconnected")
        except asyncio.CancelledError:
            pass

    async def stream_tts(self, websocket: WebSocket, text: str):
        audio_bytes = await self.tts.synthesize(text)
        chunk_size = 4096
        for i in range(0, len(audio_bytes), chunk_size):
            await websocket.send_bytes(audio_bytes[i:i + chunk_size])
            await asyncio.sleep(0.01)
