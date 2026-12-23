import uuid

from app.db.session import SessionLocal

from app.models import Workspace

from app.repositories.workspace_repository import (
    WorkspaceRepository
)

from app.core.exceptions import (
    NotFoundError,
    ValidationError
)

class WorkspaceService:

    @staticmethod
    def validate_name(name: str) -> str:

        name = name.strip()

        if not name:

            raise ValidationError(
                "Workspace name is required."
            )

        if len(name) > 100:

            raise ValidationError(
                "Workspace name cannot exceed 100 characters."
            )

        return name

    def create_workspace(
    self,
    name: str,
    owner_id: uuid.UUID,
    description: str | None = None
    ):
        name = name.strip()

        if not name or len(name) > 100:
            raise ValidationError("Invalid workspace name.")

        with SessionLocal.begin() as session:

            repository = WorkspaceRepository(session)

            return repository.create(
                name=name,
                description=description,
                owner_id=owner_id
            )
    def get_workspace(
        self,
        workspace_id: uuid.UUID
    ) -> Workspace:

        with SessionLocal() as session:

            repository = WorkspaceRepository(
                session
            )

            workspace = repository.get_by_id(
                workspace_id
            )

            if workspace is None:

                raise NotFoundError(
                    "Workspace not found."
                )

            return workspace

    def list_workspaces(
        self,
        offset: int = 0,
        limit: int = 20
    ) -> list[Workspace]:

        if offset < 0:

            raise ValidationError(
                "Offset cannot be negative."
            )

        if not 1 <= limit <= 100:

            raise ValidationError(
                "Limit must be between 1 and 100."
            )

        with SessionLocal() as session:

            repository = WorkspaceRepository(
                session
            )

            return repository.list_all(
                offset=offset,
                limit=limit
            )

    def update_workspace(
        self,
        workspace_id: uuid.UUID,
        name: str,
        description: str | None = None
    ) -> Workspace:

        name = self.validate_name(name)

        with SessionLocal.begin() as session:

            repository = WorkspaceRepository(
                session
            )

            workspace = repository.get_by_id(
                workspace_id
            )

            if workspace is None:

                raise NotFoundError(
                    "Workspace not found."
                )

            return repository.update(
                workspace=workspace,
                name=name,
                description=description
            )

    def get_owned_workspace(
        self,
        workspace_id: uuid.UUID,
        owner_id: uuid.UUID
    ):
        with SessionLocal() as session:

            repository = WorkspaceRepository(session)

            workspace = repository.get_owned_workspace(
                workspace_id,
                owner_id
            )

            if workspace is None:
                raise NotFoundError("Workspace not found.")

            return workspace


    def list_owned_workspaces(self, owner_id: uuid.UUID):

        with SessionLocal() as session:

            repository = WorkspaceRepository(session)

            return repository.list_by_owner(owner_id)