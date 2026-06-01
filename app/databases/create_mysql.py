# create_tables.py

from sqlalchemy import create_engine
from .models.base import Base   # Base + 모든 모델 import되어 있어야 함

from app.config.setttings import settings

engine = create_engine(
    settings.database_url,
    echo=True,       # SQL 실행 로그 출력
)

def create_tables():
    print("=== Creating tables... ===")
    Base.metadata.create_all(bind=engine)
    print("=== Done. All tables created successfully. ===")


if __name__ == "__main__":
    create_tables()
