import random
from pydantic import BaseModel, EmailStr
from ..databases.redis import redis_client

import smtplib
from email.mime.text import MIMEText
from ..config.setttings import settings

class EmailModel(BaseModel):
    email: EmailStr

class VerifyModel(BaseModel):
    email: EmailStr
    code: str

async def create_auth_code(email: EmailStr):
    code = str(random.randint(100000, 999999))
    await redis_client.set(f"auth:{email}", code, ex=300)
    return code

async def verify_auth_code(email: EmailStr, code: str):
    saved = await redis_client.get(f"auth:{email}")

    if saved is None:
        return False, "redis.get 에러"
    elif saved == code:
        return True, "인증 성공"
    else:
        return False, "인증코드 없음"


def send_email(to_email: EmailStr, subject: str, body: str):
    smtp_server = settings.smtp_server
    smtp_port = settings.smtp_port
    sender_email = settings.smtp_user
    sender_password = settings.smtp_password

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.set_debuglevel(1)
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, str(to_email), msg.as_string())
            print("[DEBUG] 이메일 전송 성공")

    except Exception as e:
        print("이메일 발송 에러: ", e)
        raise
