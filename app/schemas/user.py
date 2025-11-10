from pydantic import BaseModel, EmailStr

# Response schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_superuser: bool

    class Config:
        orm_mode = True

# Input schemas
class UserCreate(UserBase):
    password: str
