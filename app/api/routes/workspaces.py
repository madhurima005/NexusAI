from fastapi import APIRouter, Depends, status

from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceResponse
)

from app.services.workspace_service import WorkspaceService

from app.api.dependencies import (
    get_current_user,
    get_authorized_workspace
)


router = APIRouter(
    prefix="/workspaces",
    tags=["Workspaces"]
)

workspace_service = WorkspaceService()


@router.post(
    "",
    response_model=WorkspaceResponse,
    status_code=status.HTTP_201_CREATED
)
def create_workspace(
    data: WorkspaceCreate,
    user=Depends(get_current_user)
):
    return workspace_service.create_workspace(
        name=data.name,
        description=data.description,
        owner_id=user.id
    )


@router.get("", response_model=list[WorkspaceResponse])
def list_workspaces(user=Depends(get_current_user)):
    return workspace_service.list_owned_workspaces(
        owner_id=user.id
    )


@router.get(
    "/{workspace_id}",
    response_model=WorkspaceResponse
)
def get_workspace(
    workspace=Depends(get_authorized_workspace)
):
    return workspace