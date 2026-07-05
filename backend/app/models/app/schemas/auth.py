import traceback
from pydantic import BaseModel, EmailStr, ConfigDict
from uuid import UUID


class UserRegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: EmailStr