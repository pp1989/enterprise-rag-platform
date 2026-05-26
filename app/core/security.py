from fastapi.security import HTTPBearer
from fastapi import HTTPException, status
from passlib.context import CryptContext
from jose import jwt, JWTError
from app.core.config import settings

security = HTTPBearer()
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    print(f"Checking password: {plain_password} against hashed: {hashed_password}")
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return hash_password(password)

def create_access_token(data: dict) -> str:
    # Placeholder for JWT token creation logic
    jwt_token = jwt.encode(data, SECRET_KEY, ALGORITHM)
    return jwt_token

def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    # def get_current_user(token: str = Depends(security)) -> dict:
    #     try:
    #         payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    #         return payload
    #     except JWTError:
    #         raise HTTPException(
    #             status_code=status.HTTP_401_UNAUTHORIZED,
    #             detail="Invalid token",
    #             headers={"WWW-Authenticate": "Bearer"},
    #         )