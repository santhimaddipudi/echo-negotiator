import asyncio
import ollama
from app.config import Config

class LLMService:
    async def generate(self, transcript: str) -> str:
        response = await asyncio.to_thread(
            ollama.chat,
            model=Config.OLLAMA_MODEL,
            messages=[{
                "role": "system",
                "content": "You are Echo Negotiator – a high-speed AI negotiator. Be concise, professional, persuasive. Handle interruptions naturally. Keep responses under 15 seconds."
            }, {
                "role": "user",
                "content": transcript
            }]
        )
        return response.message.content
