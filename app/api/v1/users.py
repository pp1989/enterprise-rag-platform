from fastapi import APIRouter, Depends, HTTPException
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/users", tags=["users"])
@router.get("/me", response_model=User)
def read_current_user(current_user: dict = Depends(get_current_user)):
    # Placeholder for fetching user details from the database
    return {"id": "ddfsfsdf45345fds", "name": "John Doe", "email": "test@example.com"}
    return {"id": current_user["user_id"], "name": "John Doe", "email": ""}
