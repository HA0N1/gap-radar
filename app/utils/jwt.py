from datetime import datetime, timedelta
import jwt
from typing import Optional
from app.config import settings

ALGORITHM = "HS256"
EXPIRES_IN = timedelta(minutes=30)

def generate_token(data: dict) -> str:
    to_encode = data.copy()
    expire_date = datetime.utcnow() + EXPIRES_IN
    to_encode.update({"exp": expire_date}) # Token에 만료시간 추가

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None