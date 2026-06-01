from sqlalchemy import Column, BigInteger, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class SubCategory(Base):
    __tablename__ = "sub_category"

    user_id = Column(BigInteger, ForeignKey("user.user_id"), primary_key=True)
    category_id = Column(BigInteger, ForeignKey("category.category_id"), primary_key=True)

    user = relationship("User", back_populates="subscribed_categories")
    category = relationship("Category", back_populates="subscribers")
