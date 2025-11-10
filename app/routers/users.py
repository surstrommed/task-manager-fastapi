from fastapi import APIRouter, Depends
from app.core.security import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/")
async def get_users():
    return {"message": "List of users"}

@router.get("/me")
async def read_current_user(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}
