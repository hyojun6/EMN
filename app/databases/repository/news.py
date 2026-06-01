from sqlalchemy.orm import Session
from typing import List
from ..models.news import News
from ..schemas.news import NewsCreate, NewsResponse
from ..mysql import SessionLocal
from sqlalchemy import select


def create_news(news_data: NewsCreate) -> News:
    """
    뉴스를 데이터베이스에 저장합니다.

    Args:
        news_data (NewsCreate): 저장할 뉴스 데이터

    Returns:
        News: 저장된 뉴스 객체
    """
    db: Session = SessionLocal()
    try:
        news = News(
            title=news_data.title,
            article=news_data.article,
            score=news_data.score,
            news_url=news_data.url,
            news_thumbnail=news_data.thumbnail,
            upload_date=news_data.upload_date,
            category_id=news_data.category_id
        )
        db.add(news)
        db.commit()
        db.refresh(news)
        return news
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def create_news_with_session(db: Session, news_data: NewsCreate) -> News:
    """
    주어진 세션으로 뉴스를 데이터베이스에 저장합니다.

    Args:
        db (Session): SQLAlchemy 데이터베이스 세션
        news_data (NewsCreate): 저장할 뉴스 데이터

    Returns:
        News: 저장된 뉴스 객체
    """
    news = News(
        title=news_data.title,
        article=news_data.article,
        score=news_data.score,
        news_url=news_data.url,
        news_thumbnail=news_data.thumbnail,
        upload_date=news_data.upload_date,
        category_id=news_data.category_id
    )
    db.add(news)
    db.commit()
    db.refresh(news)
    return news


def create_news_batch(news_list: List[NewsCreate]) -> List[News]:
    """
    여러 뉴스를 한 번에 데이터베이스에 저장합니다.

    Args:
        news_list (List[NewsCreate]): 저장할 뉴스 리스트

    Returns:
        List[News]: 저장된 뉴스 객체 리스트
    """
    db: Session = SessionLocal()
    try:
        news_objects = [
            News(
                title=news_data.title,
                article=news_data.article,
                score=news_data.score,
                news_url=news_data.url,
                news_thumbnail=news_data.thumbnail,
                upload_date=news_data.upload_date,
                category_id=news_data.category_id
            )
            for news_data in news_list
        ]
        db.add_all(news_objects)
        db.commit()
        for news in news_objects:
            db.refresh(news)
        return news_objects
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def create_news_batch_with_session(db: Session, news_list: List[NewsCreate]) -> List[News]:
    """
    주어진 세션으로 여러 뉴스를 한 번에 데이터베이스에 저장합니다.

    Args:
        db (Session): SQLAlchemy 데이터베이스 세션
        news_list (List[NewsCreate]): 저장할 뉴스 리스트

    Returns:
        List[News]: 저장된 뉴스 객체 리스트
    """
    news_objects = [
        News(
            title=news_data.title,
            article=news_data.article,
            score=news_data.score,
            news_url=news_data.url,
            news_thumbnail=news_data.thumbnail,
            upload_date=news_data.upload_date,
            category_id=news_data.category_id
        )
        for news_data in news_list
    ]
    db.add_all(news_objects)
    db.commit()
    for news in news_objects:
        db.refresh(news)
    return news_objects


def get_news_by_category_page(category_id: int, page: int) -> List[NewsResponse]:
    """
    특정 카테고리의 뉴스를 페이지별로 가져옵니다.
    news_id가 높은 순서대로 정렬하며, 한 페이지에 5개씩 반환합니다.

    Args:
        category_id (int): 카테고리 ID
        page (int): 페이지 번호 (1부터 시작)

    Returns:
        List[NewsResponse]: 해당 페이지의 뉴스 리스트 (최대 5개)
    """
    db: Session = SessionLocal()
    try:
        offset = (page - 1) * 5
        news_list = db.query(News)\
            .filter(News.category_id == category_id)\
            .order_by(News.news_id.desc())\
            .offset(offset)\
            .limit(5)\
            .all()
        return [NewsResponse.model_validate(news) for news in news_list]
    finally:
        db.close()


def get_news_by_category_page_with_session(db: Session, category_id: int, page: int) -> List[NewsResponse]:
    """
    주어진 세션으로 특정 카테고리의 뉴스를 페이지별로 가져옵니다.
    news_id가 높은 순서대로 정렬하며, 한 페이지에 5개씩 반환합니다.

    Args:
        db (Session): SQLAlchemy 데이터베이스 세션
        category_id (int): 카테고리 ID
        page (int): 페이지 번호 (1부터 시작)

    Returns:
        List[NewsResponse]: 해당 페이지의 뉴스 리스트 (최대 5개)
    """
    offset = (page - 1) * 5
    news_list = db.query(News)\
        .filter(News.category_id == category_id)\
        .order_by(News.news_id.desc())\
        .offset(offset)\
        .limit(5)\
        .all()
    return [NewsResponse.model_validate(news) for news in news_list]


def get_all_news() -> List[News]:
    """
    데이터베이스에 저장된 모든 뉴스를 가져옵니다.

    Returns:
        List[News]: 모든 뉴스 객체 리스트
    """
    db: Session = SessionLocal()
    try:
        news_list = db.query(News).all()
        return news_list
    finally:
        db.close()


def get_news_by_news_ids(news_ids: List[str]) -> List[NewsResponse]:
    db: Session = SessionLocal()
    try:
        stmt = select(News).where(News.news_id.in_(news_ids))
        results = db.scalars(stmt).all()
        return [NewsResponse.model_validate(result) for result in results]

    finally:
        db.close()

def get_news_by_score() -> List[NewsResponse]:
    db: Session = SessionLocal()
    try:
        # 1. db.query(News) : News 모델을 쿼리합니다.
        # 2. .order_by(News.score.desc()) : News.score 필드를 기준으로 내림차순(높은 순서) 정렬합니다.
        # 3. .limit(50) : 결과를 최대 50개로 제한합니다.
        # 4. .all() : 쿼리를 실행하고 모든 결과를 리스트로 가져옵니다.
        news_list = db.query(News) \
            .order_by(News.score.desc(), News.upload_date.desc()) \
            .limit(50) \
            .all()

        return [NewsResponse.model_validate(news) for news in news_list]
    finally:
        db.close()