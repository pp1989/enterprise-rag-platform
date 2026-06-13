from app.core.database import SessionLocal
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.core.config import settings
from app.core.security import decode_access_token, verify_token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        print("===== AUTH CHECK =====", flush=True)
        print("TOKENsaddfasd:", token, flush=True)
        print(f"get token test: {token}")
        payload = decode_access_token(token)
        user_id: str = payload.get("id")
        name: str = payload.get("name")
        tenant_id: str = payload.get("tenant_id")
        print(f"Decoded token payload: {payload}")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"user_id": user_id, "name": name, "tenant_id": tenant_id}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        