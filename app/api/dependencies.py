import jwt

from fastapi import Depends
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.core.security import decode_access_token
from app.core.exceptions import AuthenticationError
from app.services.auth_service import AuthService
import uuid

from app.services.workspace_service import WorkspaceService

bearer_scheme = HTTPBearer(auto_error=False)

auth_service = AuthService()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    )
):

    if credentials is None:
        raise AuthenticationError(
            "Authentication required."
        )

    try:
        user_id = decode_access_token(
            credentials.credentials
        )

    except (jwt.InvalidTokenError, ValueError):
        raise AuthenticationError(
            "Invalid or expired access token."
        )

    return auth_service.get_user(user_id)

workspace_service = WorkspaceService()


def get_authorized_workspace(
    workspace_id: uuid.UUID,
    user=Depends(get_current_user)
):
    return workspace_service.get_owned_workspace(
        workspace_id=workspace_id,
        owner_id=user.id
    )