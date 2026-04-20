from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# ===요청===
class UserCreateRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    password_confirm: str = Field(..., min_length=8)
    slack_webhook_url: Optional[str] = None
    discord_webhook_url: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)


# ===응답===
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
