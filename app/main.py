from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from app.routers.voice_ws import VoiceWS
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Echo Negotiator - Local Voice Bot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ws_handler = VoiceWS()

@app.websocket("/ws/voice")
async def voice_endpoint(websocket: WebSocket):
    await ws_handler.handle(websocket)

app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
