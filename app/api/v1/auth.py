from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.dependencies import get_db
from app.models.user import User
from app.models.tenant import Tenant
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import (LoginRequest, RegisterRequest, TokenResponse)
from app.core.config import settings
from datetime import timedelta

authrouter = APIRouter(prefix="/auth", tags=["auth"])

@authrouter.post("/register")
def register(register_request: RegisterRequest, db: Session = Depends(get_db)):
    print("Registering user:===>", register_request, flush=True)
    existing_user = db.query(User).filter(User.email == register_request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")
        
    name = Tenant(
        name=register_request.tenantname
    )
    db.add(name)
    db.commit()
    db.refresh(name)
    print("Created tenant:===>", name, flush=True)
    user = User(
        name=register_request.name,
        username=register_request.username,
        email=register_request.email,
        password=hash_password(register_request.password),
        tenant_id=name.id
    )
    user_repo = UserRepository(db)
    user_repo.create_user(
        name=user.name,
        email=user.email,
        username=user.username,
        password=user.password,
        tenant_id=str(user.tenant_id)
    )
    
    # Placeholder for registration logic
    return {"message": "Registration successful"}

@authrouter.post("/login", response_model=TokenResponse)
def login(login_request: LoginRequest, db: Session = Depends(get_db)):
    print("Logging in user:===>", login_request.email)
    user_repo = UserRepository(db)
    user = user_repo.get_user_by_email(login_request.email)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    # Placeholder for authentication logic
    # if login_request.email == "admin" and login_request.password == "password":
    if not verify_password(login_request.password,user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    else:
        token = create_access_token({
        "id": str(user.id),
        "tenant_id": str(user.tenant_id),
        "role": user.role,
        "name": str(user.name)
        },
        expires_delta = timedelta(minutes=59)
        )
        return {"message": "Login successful", "access_token": token}