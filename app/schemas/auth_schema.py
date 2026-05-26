from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    email: EmailStr = Field(..., description="User's email address")
    name: str = Field(..., min_length=3)
    password: str = Field(..., min_length=3, limits=128)
    tenantname: str = Field(..., min_length=3)
    username: str = Field(..., min_length=3)
        
class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=3)
    
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    