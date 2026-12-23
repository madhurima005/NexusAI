import uuid

from sqlalchemy import select, func

from sqlalchemy.orm import Session

from app.models import Conversation


class ConversationRepository:

    def __init__(self, session: Session):

        self.session = session

    def create(
        self,
        workspace_id: uuid.UUID,
        title: str
    ) -> Conversation:

        conversation = Conversation(
            workspace_id=workspace_id,
            title=title
        )

        self.session.add(conversation)

        self.session.flush()

        return conversation

    def get_by_id(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID
    ) -> Conversation | None:

        statement = select(Conversation).where(

            Conversation.id == conversation_id,

            Conversation.workspace_id == workspace_id
        )

        return self.session.scalars(
            statement
        ).one_or_none()

    def list_by_workspace(
        self,
        workspace_id: uuid.UUID
    ) -> list[Conversation]:

        statement = (

            select(Conversation)

            .where(
                Conversation.workspace_id == workspace_id
            )

            .order_by(
                Conversation.updated_at.desc()
            )
        )

        return list(
            self.session.scalars(statement).all()
        )

    def touch(
        self,
        conversation: Conversation
    ) -> None:

        conversation.updated_at = func.now()

        self.session.flush()