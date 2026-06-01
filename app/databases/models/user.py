from sqlalchemy import Column, BigInteger, String, Integer, Time, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class User(Base):
    __tablename__ = "user"

    user_id = Column(BigInteger, primary_key=True, autoincrement=True)
    id = Column(String(50), nullable=False)  # 사용자 아이디
    name = Column(String(10), nullable=False)
    email = Column(String(254), nullable=False)
    profile_img = Column(String(254), nullable=True)
    password = Column(String(254), nullable=False)
    creatable_num = Column(Integer, nullable=False)
    fcm_token = Column(String(254), nullable=True)
    alarm_time = Column(Time, nullable=True)
    special_category = Column(BigInteger, ForeignKey("category.category_id"), nullable=True)

    subscribed_categories = relationship(
        "SubCategory",
        cascade="all, delete-orphan",
        back_populates="user"
    )
