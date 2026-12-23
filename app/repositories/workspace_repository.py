import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Workspace

class WorkspaceRepository:

    def __init__(self, session: Session):

        self.session = session

    def create(
    self,
    name: str,
    owner_id: uuid.UUID,
    description: str | None = None
    ):
        workspace = Workspace(
            name=name,
            description=description,
            owner_id=owner_id
        )

        self.session.add(workspace)
        self.session.flush()

        return workspace

    def get_by_id(
        self,
        workspace_id: uuid.UUID
    ) -> Workspace | None:

        return self.session.get(
            Workspace,
            workspace_id
        )

    def list_all(
        self,
        offset: int = 0,
        limit: int = 20
    ) -> list[Workspace]:

        statement = (
            select(Workspace)
            .order_by(
                Workspace.created_at.desc(),
                Workspace.id
            )
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.session.scalars(statement).all()
        )

    def update(
        self,
        workspace: Workspace,
        name: str,
        description: str | None = None
    ) -> Workspace:

        workspace.name = name

        workspace.description = description

        self.session.flush()

        return workspace

    def delete(
        self,
        workspace: Workspace
    ) -> None:

        self.session.delete(workspace)

        self.session.flush()

    def get_owned_workspace(
    self,
    workspace_id: uuid.UUID,
    owner_id: uuid.UUID
    ):
        statement = select(Workspace).where(
            Workspace.id == workspace_id,
            Workspace.owner_id == owner_id
        )

        return self.session.scalar(statement)


    def list_by_owner(self, owner_id: uuid.UUID):

        statement = (
            select(Workspace)
            .where(Workspace.owner_id == owner_id)
            .order_by(Workspace.created_at.desc())
        )

        return list(self.session.scalars(statement).all())