"""_summary_
이 파일은 .env를 읽어서 Python 객체로 만들어줍니다.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_PORT: int
    SECRET_KEY: str

    class Config:
        env_file = ".env"
        # 모델에 정의되지 않은 필드가 .env 파일에 있어도 무시하도록 설정
        extra = "ignore"


settings = Settings()
