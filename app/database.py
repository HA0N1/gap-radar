"""
이 파일은 SQLAlchemy를 사용하여 데이터베이스 연결을 하는 함.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# pool_pre_ping => 연결 체크 , echo => sql 로그출력 (개발 환경)
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, echo=True)

# 세션 팩토리
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 모든 모델이 상속받을 기본 클래스
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
