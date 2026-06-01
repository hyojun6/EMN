from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional

from ..models import User
from ..schemas.user import (
    UserCreate, UserLogin, UserProfileResponse,
    UserUpdateId, UserUpdateName, UserUpdateProfileImg,
    UserUpdateCreatableNum, UserUpdatePassword, UserUpdateFCMToken,
    UserUpdateAlarmTime, UserUpdateSpecialCategory, UserAlarm
)
from ..mysql import SessionLocal


def create_user(user: UserCreate) -> bool:
    """사용자를 생성합니다."""
    db: Session = SessionLocal()
    try:
        db_user = User(
            id=user.id,
            name=user.name,
            email=user.email,
            password=user.password,
            creatable_num=user.creatable_num
        )
        db.add(db_user)
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="이미 존재하는 사용자 ID 또는 이메일입니다.")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"사용자 생성 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def login_user(user: UserLogin) -> UserProfileResponse:
    """사용자 로그인을 처리합니다."""
    db: Session = SessionLocal()
    try:
        checkUser = db.query(User).filter(User.id == user.id).one_or_none()
        if not checkUser:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")
        if not checkUser.password == user.password:
            raise HTTPException(status_code=401, detail="비밀번호가 일치하지 않습니다.")

        return UserProfileResponse.model_validate(checkUser)
    finally:
        db.close()


def update_user_id(user_id: int, update_data: UserUpdateId) -> UserProfileResponse:
    """사용자 ID를 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.id = update_data.id
        db.commit()
        db.refresh(user)

        return UserProfileResponse.model_validate(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="이미 사용 중인 ID입니다.")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"ID 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_name(user_id: int, update_data: UserUpdateName) -> UserProfileResponse:
    """사용자 이름을 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.name = update_data.name
        db.commit()
        db.refresh(user)

        return UserProfileResponse.model_validate(user)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"이름 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_profile_img(user_id: int, update_data: UserUpdateProfileImg) -> UserProfileResponse:
    """사용자 프로필 이미지를 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.profile_img = update_data.profile_img
        db.commit()
        db.refresh(user)

        return UserProfileResponse.model_validate(user)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"프로필 이미지 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_creatable_num(user_id: int, update_data: UserUpdateCreatableNum) -> bool:
    """사용자의 생성 가능한 항목 수를 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.creatable_num = update_data.creatable_num
        db.commit()

        return True
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"생성 가능 수 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_password(user_id: int, update_data: UserUpdatePassword) -> bool:
    """사용자 비밀번호를 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.password = update_data.password
        db.commit()

        return True
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"비밀번호 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_fcm_token(user_id: int, update_data: UserUpdateFCMToken) -> bool:
    """사용자 FCM 토큰을 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.fcm_token = update_data.fcm_token
        db.commit()

        return True
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"FCM 토큰 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_alarm_time(user_id: int, update_data: UserUpdateAlarmTime) -> bool:
    """사용자 알람 시간을 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.alarm_time = update_data.alarm_time
        db.commit()

        return True
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"알람 시간 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_special_category(user_id: int, update_data: UserUpdateSpecialCategory) -> bool:
    """사용자 특별 카테고리를 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        user.special_category = update_data.special_category
        db.commit()

        return True
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"특별 카테고리 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()


def update_user_alarm(user_id: int, update_data: UserAlarm) -> bool:
    """사용자 알람 설정(알람 시간 및 특별 카테고리)을 변경합니다."""
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

        if update_data.alarm_time is not None:
            user.alarm_time = update_data.alarm_time
        if update_data.special_category is not None:
            user.special_category = update_data.special_category

        db.commit()

        return True
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"알람 설정 변경 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()

