from fastapi import APIRouter, HTTPException

from app.databases.schemas.user import (
    UserUpdateId, UserUpdateName, UserUpdateProfileImg,
    UserUpdateCreatableNum, UserUpdatePassword, UserUpdateFCMToken,
    UserUpdateAlarmTime, UserUpdateSpecialCategory, UserAlarm,
    UserProfileResponse
)
from app.databases.repository.user import (
    update_user_id, update_user_name, update_user_profile_img,
    update_user_creatable_num, update_user_password, update_user_fcm_token,
    update_user_alarm_time, update_user_special_category, update_user_alarm
)

router = APIRouter(prefix="/user")


@router.put("/update-id/{user_id}", response_model=UserProfileResponse)
async def update_id(user_id: int, update_data: UserUpdateId):
    """
    사용자 ID(로그인 ID)를 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 ID 정보

    Returns:
        UserProfileResponse: 변경된 사용자 프로필 정보
    """
    try:
        return update_user_id(user_id, update_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ID 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-name/{user_id}", response_model=UserProfileResponse)
async def update_name(user_id: int, update_data: UserUpdateName):
    """
    사용자 이름을 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 이름 정보

    Returns:
        UserProfileResponse: 변경된 사용자 프로필 정보
    """
    try:
        return update_user_name(user_id, update_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"이름 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-profile-img/{user_id}", response_model=UserProfileResponse)
async def update_profile_img(user_id: int, update_data: UserUpdateProfileImg):
    """
    사용자 프로필 이미지를 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 프로필 이미지 URL

    Returns:
        UserProfileResponse: 변경된 사용자 프로필 정보
    """
    try:
        return update_user_profile_img(user_id, update_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"프로필 이미지 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-creatable-num/{user_id}")
async def update_creatable_num(user_id: int, update_data: UserUpdateCreatableNum):
    """
    사용자의 생성 가능한 항목 수를 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 생성 가능 수

    Returns:
        dict: 성공 메시지
    """
    try:
        result = update_user_creatable_num(user_id, update_data)
        return {
            "message": "생성 가능 수가 변경되었습니다.",
            "success": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"생성 가능 수 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-password/{user_id}")
async def update_password(user_id: int, update_data: UserUpdatePassword):
    """
    사용자 비밀번호를 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 비밀번호

    Returns:
        dict: 성공 메시지
    """
    try:
        result = update_user_password(user_id, update_data)
        return {
            "message": "비밀번호가 변경되었습니다.",
            "success": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"비밀번호 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-fcm-token/{user_id}")
async def update_fcm_token(user_id: int, update_data: UserUpdateFCMToken):
    """
    사용자 FCM 토큰을 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 FCM 토큰

    Returns:
        dict: 성공 메시지
    """
    try:
        result = update_user_fcm_token(user_id, update_data)
        return {
            "message": "FCM 토큰이 변경되었습니다.",
            "success": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"FCM 토큰 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-alarm-time/{user_id}")
async def update_alarm_time(user_id: int, update_data: UserUpdateAlarmTime):
    """
    사용자 알람 시간을 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 알람 시간

    Returns:
        dict: 성공 메시지
    """
    try:
        result = update_user_alarm_time(user_id, update_data)
        return {
            "message": "알람 시간이 변경되었습니다.",
            "success": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"알람 시간 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-special-category/{user_id}")
async def update_special_category(user_id: int, update_data: UserUpdateSpecialCategory):
    """
    사용자 특별 카테고리를 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 특별 카테고리 ID

    Returns:
        dict: 성공 메시지
    """
    try:
        result = update_user_special_category(user_id, update_data)
        return {
            "message": "특별 카테고리가 변경되었습니다.",
            "success": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"특별 카테고리 변경 중 오류가 발생했습니다: {str(e)}")


@router.put("/update-alarm/{user_id}")
async def update_alarm(user_id: int, update_data: UserAlarm):
    """
    사용자 알람 설정(알람 시간 및 특별 카테고리)을 변경합니다.

    Args:
        user_id: 사용자 고유 번호 (경로 파라미터)
        update_data: 변경할 알람 시간 및/또는 특별 카테고리

    Returns:
        dict: 성공 메시지
    """
    try:
        result = update_user_alarm(user_id, update_data)
        return {
            "message": "알람 설정이 변경되었습니다.",
            "success": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"알람 설정 변경 중 오류가 발생했습니다: {str(e)}")
