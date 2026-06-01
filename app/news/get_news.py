from typing import Any, Coroutine

from fastapi import FastAPI, APIRouter, HTTPException

from app.databases.schemas.news import NewsResponse
from .news_deps import fetch_news, extract_full_text_and_thumbnail
from summa.summarizer import summarize
from ..ai.ai_deps import generate
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from typing import List

from ..databases.repository.news import get_news_by_category_page, get_news_by_news_ids, get_news_by_score
from ..databases.schemas.news import NewsResponse
from ..elasticSearch.es_deps import and_search_content

router = APIRouter(prefix="/news")

@router.get("/get-news")
async def get_news(category_id: int, page_num: int = 1) -> list[NewsResponse]:
    result = get_news_by_category_page(category_id, page_num)
    return result

@router.get("/naver-news-images")
def naver_news_images(url: str):
    try:
        response = requests.get(url, timeout=5, headers={
            "User-Agent": "Mozilla/5.0"
        })
        response.raise_for_status()
    except requests.RequestException:
        raise HTTPException(status_code=400, detail="URL 요청 오류")

    soup = BeautifulSoup(response.text, "lxml")

    # 네이버 뉴스 본문 영역
    content = soup.find(id="dic_area")
    if not content:
        return {"count": 0, "images": []}

    img_tags = content.find_all("img")

    VALID_EXT = [".jpg", ".jpeg", ".png", ".webp"]

    result = []

    for img in img_tags:
        src = img.get("src") or img.get("data-src") or img.get("data-original")
        if not src:
            continue

        full_src = urljoin(url, src).lower()

        # 확장자 체크
        if not any(full_src.split("?")[0].endswith(ext) for ext in VALID_EXT):
            continue

        result.append(full_src)

    return {"count": len(result), "images": result}

@router.get("/get-search-news", response_model=List[NewsResponse])
async def get_search_news(query: str) -> List[NewsResponse]:
    ids = and_search_content(query)
    results = get_news_by_news_ids(ids)
    return results

@router.get("/get-score-news", response_model=List[NewsResponse])
async def get_score_news() -> List[NewsResponse]:
    results = get_news_by_score()
    return results