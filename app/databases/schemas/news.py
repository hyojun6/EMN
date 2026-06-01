from pydantic import BaseModel
from datetime import time, datetime
from typing import Optional

from sqlalchemy import BigInteger


class NewsResponse(BaseModel):
    title: str
    article: str
    score : int
    news_url : str
    news_thumbnail : Optional[str] = None
    upload_date: datetime

    model_config = {
        "from_attributes": True
    }

# class save_news(BaseModel):
#     id: int
#     article: str

class NewsCreate(BaseModel):
    title: str
    url: str
    article: str
    thumbnail: Optional[str] = None
    score: int
    upload_date: datetime
    category_id: int
