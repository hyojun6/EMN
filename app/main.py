from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .auth import auth
from .scheduler import scheduler
from .tts import tts
from .category import search_category, subscribe_category
from .user import change_userInfo
from .databases.repository.category import get_all_categories
from .news import get_news
from .scheduler.scheduler import scheduler as news_scheduler, setup_scheduler
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from gtts import gTTS
import edge_tts
import pyttsx3
import os
import io

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_scheduler()

    if not news_scheduler.running:
        news_scheduler.start()
        print(">> 스케쥴러가 lifespan을 통해 비동기로 시작되었습니다.")

    yield

    if news_scheduler.running:
        news_scheduler.shutdown(wait=False)
        print(">> 스케쥴러가 lifespan을 통해 안전하게 종료되었습니다.")

app = FastAPI(lifespan=lifespan)

app.include_router(get_news.router)
app.include_router(scheduler.router)
app.include_router(search_category.router)
app.include_router(tts.router)
app.include_router(auth.router)
app.include_router(subscribe_category.router)
app.include_router(change_userInfo.router)

@app.get("/")
def health_check_handler():
    return {"ping": "pong"}

OUTPUT_DIR = "tts_output" #


# 2. 요청 본문(Body)의 데이터 모델 정의
# 클라이언트가 POST 요청으로 전송할 데이터 구조를 정의합니다.
class TextRequest(BaseModel):
    # 음성으로 변환할 텍스트. 필수 필드입니다.
    text: str
    # 언어 코드 (예: 'ko' 한국어, 'en' 영어). 기본값은 'ko'
    lang: str = "ko"
    # 속도 (False=보통, True=느리게). 기본값은 보통 속도(False)
    slow: bool = False


# 3. 텍스트-음성 변환 및 MP3 스트리밍 API 엔드포인트
@app.post(
    "/text-to-speech",
    # 응답 미디어 타입을 audio/mpeg (MP3)로 지정
    response_class=StreamingResponse,
    responses={
        200: {
            "content": {"audio/mpeg": {}},
            "description": "MP3 오디오 파일",
        }
    }
)
async def text_to_speech_gtts(request: TextRequest):
    """
    요청 본문의 텍스트를 gTTS를 사용하여 MP3로 변환하고,
    MP3 바이너리 데이터를 스트리밍으로 반환합니다.
    """

    # gTTS 객체 생성
    try:
        tts = gTTS(
            text=request.text,
            lang=request.lang,
            slow=request.slow
        )
    except Exception as e:
        # gTTS에서 지원하지 않는 언어 코드 등 오류 처리
        return {"error": f"gTTS 오류: {e}"}, 400

    # MP3 데이터를 저장할 인메모리 파일 객체 (BytesIO) 생성
    mp3_fp = io.BytesIO()

    # MP3 데이터를 인메모리 파일에 저장
    tts.write_to_fp(mp3_fp)

    # 파일 포인터를 맨 처음으로 이동
    mp3_fp.seek(0)

    # 4. 스트리밍 응답을 위한 제너레이터 함수 정의
    # BytesIO 객체에서 데이터를 청크(chunk) 단위로 읽어와 yield합니다.
    def iterfile():
        # 파일 전체를 한 번에 yield하거나, 큰 파일의 경우 청크 단위로 읽어올 수 있습니다.
        # gTTS로 생성된 파일은 보통 크지 않으므로 전체를 반환해도 무방합니다.
        yield mp3_fp.read()

    # 5. StreamingResponse를 사용하여 응답 반환
    # media_type을 'audio/mpeg' (MP3의 표준 MIME 타입)으로 설정합니다.
    # filename을 설정하면 클라이언트가 파일을 다운로드할 때 사용될 파일 이름이 지정됩니다.
    filename = "speech.mp3"
    headers = {
        'Content-Disposition': f'attachment; filename="{filename}"'
    }

    return StreamingResponse(
        iterfile(),
        media_type="audio/mpeg",
        headers=headers
    )



# 2. 요청 본문(Body) 데이터 모델 정의
class TTSRequest(BaseModel):
    # 음성으로 변환할 텍스트.
    text: str
    # 사용할 목소리 (예: 'ko-KR-SunHiNeural', 'en-US-JennyNeural')
    # 기본값은 한국어 여성 목소리입니다.
    voice: str = "ko-KR-SunHiNeural"

# 3. 텍스트-음성 변환 및 MP3 스트리밍 API 엔드포인트
@app.post(
    "/tts-mp3",
    response_class=StreamingResponse,
    responses={
        200: {
            "content": {"audio/mpeg": {}},
            "description": "MP3 오디오 파일",
        }
    }
)
async def text_to_speech_edge(request: TTSRequest):
    """
    요청 본문의 텍스트와 목소리 설정을 받아 Edge-TTS를 사용하여 MP3로 변환 후 스트리밍합니다.
    """
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="텍스트를 제공해야 합니다.")

    print(f"[Edge-TTS] 요청 받음 - 텍스트 길이: {len(request.text)}, 목소리: {request.voice}")

    try:
        # 임시 파일로 저장하는 방식 사용 (edge-tts 7.2.3 버그 우회)
        import tempfile

        # 임시 파일 생성
        with tempfile.NamedTemporaryFile(mode='w+b', suffix='.mp3', delete=False) as tmp_file:
            tmp_path = tmp_file.name

        # Edge-TTS Communicate 객체 생성 및 저장
        communicate = edge_tts.Communicate(request.text, request.voice)
        await communicate.save(tmp_path)

        # 파일이 생성되었는지 확인
        if not os.path.exists(tmp_path) or os.path.getsize(tmp_path) == 0:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            print(f"[Edge-TTS] 오디오 파일 생성 실패 - 목소리: {request.voice}")
            raise HTTPException(
                status_code=400,
                detail=f"오디오가 생성되지 않았습니다. 목소리 매개변수를 확인해주세요. (현재 목소리: {request.voice})"
            )

        file_size = os.path.getsize(tmp_path)
        print(f"[Edge-TTS] 오디오 생성 완료 - 크기: {file_size} bytes")

        # 파일을 읽어서 메모리에 로드
        with open(tmp_path, 'rb') as f:
            audio_data = f.read()

        # 임시 파일 삭제
        os.unlink(tmp_path)

        # 스트리밍 응답을 위한 제너레이터 함수 정의
        def iterfile():
            yield audio_data

        # StreamingResponse를 사용하여 응답 반환
        headers = {
            "Content-Disposition": 'attachment; filename="speech.mp3"'
        }

        return StreamingResponse(
            iterfile(),
            media_type="audio/mpeg",
            headers=headers
        )

    except HTTPException:
        raise
    except Exception as e:
        # TTS 변환 중 발생할 수 있는 오류 처리 (예: 잘못된 목소리 코드, 네트워크 오류)
        print(f"[Edge-TTS] 예외 발생: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"TTS 변환 중 오류 발생: {str(e)}. 네트워크 연결과 목소리 매개변수를 확인해주세요."
        )


@app.get("/getAllCategories", tags=["Info"])
def get_categories():
    result = get_all_categories()
    print(f"Type: {type(result)}")
    print(f"First item type: {type(result[0]) if result else 'empty'}")
    print(f"First item: {result[0] if result else 'empty'}")
    print(result[0].category_id)
    return result