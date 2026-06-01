# body에 {"text":"동해물과 백두산이 마르고 닳도록"} 넣어서 요청
# tts 반환
from fastapi import Response
import requests
from ..config.setttings import settings

#a계정으로 회원가입함
SUPERTONE_API_URL = settings.supertone_api_url
SUPERTONE_API_KEY = settings.supertone_api_key

# 목소리, 속도 등 조절 가능하도록 추가.
def tts(request: str):
    payload = {
        "model": "sona_speech_1",
        "output_format": "mp3",
        "voice_settings": {"speed": 1},
        "text": request,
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
