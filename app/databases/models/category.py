from sqlalchemy import Column, BigInteger, String, Integer, Date
from sqlalchemy.orm import relationship
from .base import Base

class Category(Base):
    __tablename__ = "category"

    category_id = Column(BigInteger, primary_key=True, autoincrement=True)
    word = Column(String(50), nullable=False)
    use_count = Column(Integer, nullable=False)
    last_used = Column(Date, nullable=True)

    subscribers = relationship(
        "SubCategory",
        cascade="all, delete-orphan",
        back_populates="category"
    )
    news_list = relationship(
        "News",
        cascade="all, delete-orphan",
        back_populates="category"
    )
