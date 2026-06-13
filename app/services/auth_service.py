from jose import JWTError, jwt
from datetime import datetime, timedelta
from app.core.config import settings

SECURITY_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
class AuthService:
    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(datetime.timezone.utc) + expires_delta
        else:
            expire = datetime.now(datetime.timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECURITY_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def verify_token(token: str):
        try:
            payload = jwt.decode(token, SECURITY_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError:
            return None    