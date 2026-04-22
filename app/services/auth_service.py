from sqlalchemy.orm import Session
from app.schemas.auth import UserCreateRequest, LoginRequest, TokenResponse
from app.models.user import User
from fastapi import HTTPException, status
from app.utils.password import hash_pwd

class AuthService:
    def register(self, data: UserCreateRequest,db: Session):
        """
        1. 이메일 중복 체크
        2. 비밀번호 확인 검증
        3. 비밀번호 해싱
        4. 유저 저장
        """
        # 1. 유저가 입력한 정보와 db에 저장된 이메일 비교
        existing_user = db.query(User).filter(User.email == data.email).first()
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="이미 존재하는 사용자입니다.")

        if (data.password != data.password_confirm):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="비밀번호와 비밀번호 확인이 일치하지 않습니다.")

        new_user = User(
            email=data.email,
            password=hash_pwd(data.password),
            slack_webhook_url=data.slack_webhook_url,
            discord_webhook_url=data.discord_webhook_url
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {"message":"회원가입 성공", "user": {"id":new_user.id,"email":new_user.email}}

    def login(self, data: LoginRequest, db: Session):
        """
        1. 이메일 및 비밀번호 체크
        2. Jwt token 생성 및 반환
        """
        return {"message": "로그인 성공"}

auth_service = AuthService()