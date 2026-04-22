from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import UserCreateRequest, LoginRequest, TokenResponse
from app.services.auth_service import auth_service

router = APIRouter()

@router.post("/register")
def register(data: UserCreateRequest, db: Session = Depends(get_db)):
    return auth_service.register(data, db)

@router.post("/login")
def login(data:LoginRequest, db: Session = Depends(get_db)):
    return auth_service.login(data, db)
