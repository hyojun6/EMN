from fastapi import APIRouter
from .auth_deps import EmailModel, VerifyModel, create_auth_code, verify_auth_code, send_email
from ..databases.repository.user import create_user, login_user
from ..databases.schemas.user import UserCreate, UserLogin, UserProfileResponse

router = APIRouter(prefix="/auth")

@router.post("/send")
async def send_code(data: EmailModel):
    code = await create_auth_code(data.email)
    send_email(data.email,
               "EMN 인증 코드입니다.",
               "인증코드 : " + str(code)
               )
    return {"message": "인증코드 생성 완료", "code": code}

@router.post("/verify")
async def verify_code(data: VerifyModel):
    result, msg = await verify_auth_code(data.email, data.code)
    return {"result": result, "message": msg}

@router.post("/signup")
async def signup(user_info: UserCreate):
    create_user(user_info)
    return user_info

@router.post("/login", response_model=UserProfileResponse)
async def login(user_info: UserLogin):
    user = login_user(user_info)
    return user