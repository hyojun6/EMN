import json
import aiohttp
from google.auth.transport._aiohttp_requests import Request
from google.oauth2 import _service_account_async

PROJECT_ID = 'early-morning-news'  # TODO: 실제 프로젝트 ID 입력
BASE_URL = 'https://fcm.googleapis.com'
FCM_ENDPOINT = f'v1/projects/{PROJECT_ID}/messages:send'
FCM_URL = f'{BASE_URL}/{FCM_ENDPOINT}'
SCOPES = ['https://www.googleapis.com/auth/firebase.messaging']


# -------------------------------
# 1. Access Token 가져오는 함수
# -------------------------------
async def _get_access_token():
    credentials = _service_account_async.Credentials.from_service_account_file(
        'service-account.json',
        scopes=SCOPES
    )
    request = Request()
    await credentials.refresh(request)
    return credentials.token


# -------------------------------
# 2. 실제 메시지 보내기 함수
# -------------------------------
async def send_fcm_message(token: str, title: str, body: str):
    access_token = await _get_access_token()

    message = {
        "message": {
            "token": token,
            "notification": {
                "title": title,
                "body": body
            }
        }
    }

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; UTF-8",
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(FCM_URL, headers=headers, data=json.dumps(message)) as response:
            result = await response.text()
            return response.status, result


# -------------------------------
# 3. 실행 예시
# -------------------------------
if __name__ == "__main__":
    import asyncio

    target_fcm_token = "YOUR_FCM_DEVICE_TOKEN"  # 클라이언트 앱에서 가져온 token 입력

    async def main():
        status, response = await send_fcm_message(
            token=target_fcm_token,
            title="속보소고뱓ㅈ뢔ㅑㅂ주패ㅑㅜㄴㅇ메ㅐㅑ",
            body="엔비디아가 슈퍼컴퓨팅 2025 콘퍼런스에서 양자 프로세서와 최첨단 가속 컴퓨팅을 연결하는 최초의 범용 인터커넥트인 엔비디아 NVQ링크를 공개했다. 아시아와 유럽의 12개 이상의 슈퍼컴퓨팅 센터 및 국가 연구기관이 NVQ링크를 도입하여 양자 및 고전 하드웨어 통합 연구를 강화하고 있다. NVQ링크는 개방형 시스템 아키텍처를 통해 양자 프로세서와 엔비디아 가속 컴퓨팅을 연결하며, 제어 및 오류 수정 문제를 해결하고 하이브리드 양자-고전 애플리케이션 개발을 지원한다. FP4 정밀도에서 40페타플롭의 AI 성능, 400Gb/s GPU-QPU 처리량, 4마이크로초 미만의 레이턴시를 제공한다. 또한 엔비디아 쿠다-Q 소프트웨어 플랫폼과의 통합으로 양자 프로세서와 GPU 간의 긴밀한 결합을 가능하게 한다. 엔비디아 CEO 젠슨 황은 NVQ링크와 쿠다-Q가 양자-GPU 시스템 기반의 미래 슈퍼컴퓨터 시대를 열 것이며, 이를 통해 컴퓨팅의 가능성을 확장하고 새로운 과학적 발견을 촉진할 것이라고 강조했다."
        )
        print("Status:", status)
        print("Response:", response)

    asyncio.run(main())