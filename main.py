from fastapi import FastAPI
from app.database import engine, Base
from app.routers import auth
# 앱 시작 시 테이블 자동생성
Base.metadata.create_all(bind=engine)

app = FastAPI(title="GapRadar API", version="1.0.0")

app.include_router(auth.router, prefix="/auth",tags=["auth"])

@app.get("/")
def read_root():
    return {"message": "GapRadar is running"}
