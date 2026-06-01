from pydantic import BaseModel
from datetime import time
from typing import Optional

from sqlalchemy.dialects.mysql import BIGINT


# user_id와 id구분

class UserCreate(BaseModel):
    id: str
    name: str
    email: str
    password: str
    creatable_num: int

class UserLogin(BaseModel):
    id: str
    password: str

class UserUpdateId(BaseModel):
    id: str

class UserUpdateName(BaseModel):
    name: str

class UserUpdateProfileImg(BaseModel):
    profile_img: str

class UserUpdateCreatableNum(BaseModel):
    creatable_num: int

class UserUpdatePassword(BaseModel):
    password: str

class UserUpdateFCMToken(BaseModel):
    fcm_token: Optional[str] = None

class UserUpdateAlarmTime(BaseModel):
    alarm_time: Optional[time] = None

class UserUpdateSpecialCategory(BaseModel):
    special_category: Optional[int] = None

class UserAlarm(BaseModel):
    alarm_time: Optional[time] = None
    special_category: Optional[int] = None

class UserProfileResponse(BaseModel):
    user_id: int
    id: str
    name: str
    email: str
    profile_img: str | None

    model_config = {
        "from_attributes": True
    }
