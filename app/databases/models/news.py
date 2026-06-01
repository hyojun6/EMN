from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class News(Base):
    __tablename__ = "news"

    news_id = Column(BigInteger, primary_key=True, autoincrement=True)
    category_id = Column(BigInteger, ForeignKey("category.category_id"), nullable=False)

    title = Column(String(200), nullable=False)
    article = Column(Text, nullable=False)
    score = Column(Integer, nullable=False)
    news_url = Column(String(254), nullable=False)
    news_thumbnail = Column(String(254), nullable=True)
    upload_date = Column(DateTime, nullable=False)

    category = relationship("Category", back_populates="news_list")