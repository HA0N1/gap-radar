from sqlalchemy.orm import Session
from app.schemas.auth import UserCreateRequest, LoginRequest, TokenResponse
from app.models.user import User
from fastapi import HTTPException, status

class AuthService:
    def register(self, data: UserCreateRequest,db: Session):
        """
        1. 이메일 중복 체크
        2. 비밀번호 확인 검증
        3. 비밀번호 해싱
        4. 유저 저장
        """
        return {data: TokenResponse}

    def login(self, data: LoginRequest, db: Session):
        """
        1. 이메일 및 비밀번호 체크
        2. Jwt token 생성 및 반환
        """
        return {"message": "로그인 성공"}

auth_service = AuthService()