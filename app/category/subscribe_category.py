from fastapi import APIRouter, HTTPException
from typing import List

from app.databases.repository.sub_category import get_category_by_subscribe
from app.databases.repository.category import get_category_by_word, create_category
from app.databases.schemas.category import (
    CategorySubscribe, CategoryUnsubscribe, CategoryResponse,
    CategorySubscribeByWord, CategoryUnsubscribeByWord,
    CategoryCreateAndSubscribe, CategoryCreate
)
from app.databases.schemas.sub_category import SubCategoryCreate, SubCategoryDelete
from app.databases.repository.sub_category import insert_sub_category, delete_sub_category

router = APIRouter(prefix="/category")

@router.post("/subscribe-category")
async def subscribe_category(info: CategorySubscribeByWord):
    """
    카테고리를 구독합니다.

    Args:
        info: 구독 정보 (user_id, word)

    Returns:
        dict: 구독 성공 메시지와 구독 정보
    """
    try:
        # word로 category 조회
        category = get_category_by_word(info.word)

        # SubCategoryCreate로 변환
        sub_category = SubCategoryCreate(
            user_id=info.user_id,
            category_id=category.category_id
        )

        # 구독 추가
        result = insert_sub_category(sub_category)

        return {
            "message": "카테고리 구독이 완료되었습니다.",
            "user_id": result.user_id,
            "category_id": result.category_id,
            "word": category.word
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"구독 처리 중 오류가 발생했습니다: {str(e)}")


@router.post("/unsubscribe-category")
async def unsubscribe_category(info: CategoryUnsubscribeByWord):
    """
    카테고리 구독을 취소합니다.

    Args:
        info: 구독 취소 정보 (user_id, word)

    Returns:
        dict: 구독 취소 성공 메시지
    """
    try:
        # word로 category 조회
        category = get_category_by_word(info.word)

        # SubCategoryDelete로 변환
        sub_category = SubCategoryDelete(
            user_id=info.user_id,
            category_id=category.category_id
        )

        # 구독 취소
        delete_sub_category(sub_category)

        return {
            "message": "카테고리 구독이 취소되었습니다.",
            "user_id": info.user_id,
            "category_id": category.category_id,
            "word": category.word
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"구독 취소 처리 중 오류가 발생했습니다: {str(e)}")

@router.get("/get-sub-categories", response_model=List[CategoryResponse])
async def get_sub_categories(user_id: int):
    """
    사용자가 구독 중인 카테고리 목록을 반환합니다.

    Args:
        user_id: 사용자 ID (쿼리 파라미터)

    Returns:
        List[CategoryResponse]: 카테고리 ID와 단어를 포함하는 리스트
            예: [{"category_id": 1, "word": "경제"}, {"category_id": 2, "word": "정치"}]
    """
    return get_category_by_subscribe(user_id)


@router.post("/create-and-subscribe-category")
async def create_and_subscribe_category(info: CategoryCreateAndSubscribe):
    """
    새로운 카테고리를 생성하고 바로 구독합니다.

    Args:
        info: 카테고리 생성 및 구독 정보 (user_id, word)

    Returns:
        dict: 카테고리 생성 및 구독 성공 메시지와 정보
    """
    try:
        # 새로운 카테고리 생성
        category_create = CategoryCreate(word=info.word)
        new_category = create_category(category_create)

        # 생성된 카테고리를 바로 구독
        sub_category = SubCategoryCreate(
            user_id=info.user_id,
            category_id=new_category.category_id
        )
        result = insert_sub_category(sub_category)

        return {
            "message": "카테고리가 생성되고 구독이 완료되었습니다.",
            "user_id": result.user_id,
            "category_id": result.category_id,
            "word": new_category.word
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"카테고리 생성 및 구독 처리 중 오류가 발생했습니다: {str(e)}")