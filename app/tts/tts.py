from fastapi import APIRouter
from pydantic import BaseModel
from .tts_deps import tts

router = APIRouter(prefix="/tts")

class TTSResponse(BaseModel):
    text: str

#swagger에서는 안됨 postman 사용
@router.post("/get-tts")
def get_tts(request : TTSResponse):
    return tts(request.text)
