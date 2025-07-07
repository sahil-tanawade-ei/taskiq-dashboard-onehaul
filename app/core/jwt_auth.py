from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings

SECRET_KEY = settings.jwt.SECRET_KEY
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 24 * 60  # 24 hours in minutes


class JwtAuthToken:
    def __init__(self):
        self.secret_key = settings.jwt.SECRET_KEY
        self.algorithm = settings.jwt.ALGORITHM
        self.access_token_expire_minutes = settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES

    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
        to_encode = data.copy()
        expire = datetime.now(tz=timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def decode_access_token(token: str) -> dict | None:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except jwt.PyJWTError:
            return None