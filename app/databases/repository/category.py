from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Optional
from datetime import date
from ..models.category import Category
from ..schemas.category import CategoryResponse, CategoryCreate
from ..mysql import SessionLocal


def get_all_categories() -> List[CategoryResponse]:
    """모든 카테고리를 조회합니다."""
    db: Session = SessionLocal()
    try:
        categories = db.query(Category).all()
        return [CategoryResponse.model_validate(category) for category in categories]
    finally:
        db.close()


def get_all_categories_with_session(db: Session) -> List[CategoryResponse]:
    """세션을 사용하여 모든 카테고리를 조회합니다."""
    categories = db.query(Category).all()
    return [CategoryResponse.model_validate(category) for category in categories]


def get_category_by_word(word: str) -> Category:
    """
    카테고리 단어로 카테고리를 조회합니다.

    Args:
        word: 카테고리 단어

    Returns:
        Category: 조회된 카테고리 객체

    Raises:
        HTTPException: 카테고리를 찾을 수 없는 경우
    """
    db: Session = SessionLocal()
    try:
        category = db.query(Category).filter(Category.word == word).first()
        if not category:
            raise HTTPException(status_code=404, detail=f"'{word}' 카테고리를 찾을 수 없습니다.")
        return category
    finally:
        db.close()


def create_category(category_data: CategoryCreate) -> Category:
    """
    새로운 카테고리를 생성합니다.

    Args:
        category_data: 생성할 카테고리 정보 (word)

    Returns:
        Category: 생성된 카테고리 객체

    Raises:
        HTTPException: 이미 존재하는 카테고리이거나 생성 중 오류가 발생한 경우
    """
    db: Session = SessionLocal()
    try:
        # 이미 존재하는 카테고리인지 확인
        existing_category = db.query(Category).filter(Category.word == category_data.word).first()
        if existing_category:
            raise HTTPException(status_code=400, detail=f"'{category_data.word}' 카테고리가 이미 존재합니다.")

        # 새로운 카테고리 생성
        new_category = Category(
            word=category_data.word,
            use_count=1,
            last_used=date.today()
        )
        db.add(new_category)
        db.commit()
        db.refresh(new_category)

        return new_category

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="카테고리 생성 중 데이터베이스 오류가 발생했습니다.")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"카테고리 생성 중 오류가 발생했습니다: {str(e)}")
    finally:
        db.close()