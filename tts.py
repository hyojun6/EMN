# body에 {"text":"동해물과 백두산이 마르고 닳도록"} 넣어서 요청
# tts 반환

from fastapi import FastAPI, Response
from pydantic import BaseModel
import requests
from app.config.setttings import settings

app = FastAPI()

SUPERTONE_API_URL = settings.supertone_api_url
SUPERTONE_API_KEY = settings.supertone_api_key

class TTSRequest(BaseModel):
    text: str

@app.post("/tts")
def text_to_speech(request: TTSRequest):
    payload = {
        "model": "sona_speech_1",
        "output_format": "mp3",
        "voice_settings": {"speed": 1},
        "text": request.text,
        "language": "ko",
        "style": "neutral"
    }

    headers = {
        "Content-Type": "application/json",
        "x-sup-api-key": SUPERTONE_API_KEY
    }

    response = requests.post(SUPERTONE_API_URL, json=payload, headers=headers)

    if response.status_code != 200:
        return {"error": response.text}

    # mp3 그대로 반환
    return Response(content=response.content, media_type="audio/mpeg")
