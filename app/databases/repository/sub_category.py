from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, List, Any

from ..models import SubCategory, User, Category
from ..mysql import SessionLocal
from ..schemas.sub_category import SubCategoryCreate, SubCategoryDelete, SubCategoryResponse


def insert_sub_category(sub_category: SubCategoryCreate) -> SubCategory:
    db: Session = SessionLocal()
    try:
        category = db.query(Category).filter(Category.category_id == sub_category.category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail="카테고리 없음")

        db_sub_category = SubCategory(
            user_id=sub_category.user_id,
            category_id=sub_category.category_id
        )
        db.add(db_sub_category)
        db.commit()
        db.refresh(db_sub_category)

        return db_sub_category

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="이상함")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"구독 하다가 오류뜸: {str(e)}")


def delete_sub_category(sub_category: SubCategoryDelete) -> bool:
    db: Session = SessionLocal()
    try:
        db_sub_category = db.query(SubCategory).filter(
            SubCategory.user_id == sub_category.user_id,
            SubCategory.category_id == sub_category.category_id
        ).first()

        if not db_sub_category:
            raise HTTPException(status_code=404, detail="구독 안하는 중인데?")

        db.delete(db_sub_category)
        db.commit()

        return True

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"구독 취소 중 오류가 발생했습니다: {str(e)}")


def get_category_by_subscribe(user_id: int) -> List[dict]:
    """
    사용자가 구독 중인 카테고리 목록을 반환합니다.

    Args:
        user_id: 사용자 ID

    Returns:
        List[dict]: 카테고리 ID와 단어를 포함하는 딕셔너리 리스트
            예: [{"category_id": 1, "word": "경제"}, {"category_id": 2, "word": "정치"}]
    """
    db: Session = SessionLocal()
    try:
        # SubCategory와 Category를 join하여 category_id와 word 가져오기
        results = db.query(
            Category.category_id,
            Category.word
        ).join(
            SubCategory,
            SubCategory.category_id == Category.category_id
        ).filter(
            SubCategory.user_id == user_id
        ).all()

        # 결과를 딕셔너리 리스트로 변환
        categories = [
            {
                "category_id": category_id,
                "word": word
            }
            for category_id, word in results
        ]

        return categories
    finally:
        db.close()