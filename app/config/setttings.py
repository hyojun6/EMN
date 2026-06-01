from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    smtp_server: str
    smtp_port: int
    smtp_user: str
    smtp_password: str
    redis_password: str
    supertone_api_url: str
    supertone_api_key: str
    naver_api_id: str
    naver_api_secret: str
    google_application_credentials_url: str
    google_application_project_name: str
    json_mapping_file_name: str
    json_news_img: str
    database_url: str

    class Config:
        env_file = ".env"

settings = Settings()
