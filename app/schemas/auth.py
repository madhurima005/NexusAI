import uuid

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class RegisterRequest(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr = Field(max_length=255)

    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):

    email: EmailStr = Field(max_length=255)

    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: EmailStr


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"