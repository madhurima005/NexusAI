from fastapi import APIRouter, Depends, status

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse
)

from app.services.auth_service import AuthService
from app.api.dependencies import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

auth_service = AuthService()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(data: RegisterRequest):

    return auth_service.register(
        name=data.name,
        email=data.email,
        password=data.password
    )


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(data: LoginRequest):

    token = auth_service.login(
        email=data.email,
        password=data.password
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(user=Depends(get_current_user)):

    return user


@router.post("/logout")
def logout(user=Depends(get_current_user)):

    return {
        "message": "Discard the access token to log out."
    }