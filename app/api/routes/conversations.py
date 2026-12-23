import uuid

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_authorized_workspace

from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    MessageRequest,
    MessageResponse,
    AgentResponse
)

from app.services.conversation_service import ConversationService
from app.core.conversation_lock import conversation_lock
import json
import logging

from fastapi.responses import StreamingResponse

from app.core.exceptions import ConflictError, ValidationError
router = APIRouter(
    prefix="/workspaces/{workspace_id}/conversations",
    tags=["Conversations"]
)

conversation_service = ConversationService()

@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_conversation(
    data: ConversationCreate,
    workspace=Depends(get_authorized_workspace)
):
    return conversation_service.create_conversation(
        workspace_id=workspace.id,
        title=data.title
    )

@router.get(
    "",
    response_model=list[ConversationResponse]
)
def list_conversations(
    workspace=Depends(get_authorized_workspace)
):
    return conversation_service.list_conversations(
        workspace_id=workspace.id
    )

@router.post(
    "/{conversation_id}/messages",
    response_model=AgentResponse
)
def send_message(
    conversation_id: uuid.UUID,
    data: MessageRequest,
    workspace=Depends(get_authorized_workspace)
):
    with conversation_lock(conversation_id):

        return conversation_service.send_multi_agent_message(
            workspace_id=workspace.id,
            conversation_id=conversation_id,
            message=data.message,
            strategy=data.strategy
        )

@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
def get_messages(
    conversation_id: uuid.UUID,
    workspace=Depends(get_authorized_workspace)
):
    messages = conversation_service.get_multi_agent_history(
        workspace_id=workspace.id,
        conversation_id=conversation_id
    )

    return [
        {
            "role": message.type,
            "content": message.content
        }
        for message in messages
        if message.type in ("human", "ai")
    ]

@router.get("/{conversation_id}/status")
def get_execution_status(
    conversation_id: uuid.UUID,
    workspace=Depends(get_authorized_workspace)
):
    return conversation_service.get_multi_agent_status(
        workspace_id=workspace.id,
        conversation_id=conversation_id
    )

logger = logging.getLogger(__name__)


@router.post("/{conversation_id}/stream")
def stream_message(
    conversation_id: uuid.UUID,
    data: MessageRequest,
    workspace=Depends(get_authorized_workspace)
):
    conversation_service.get_conversation(
        workspace.id,
        conversation_id
    )

    if not data.message.strip():
        raise ValidationError("Message cannot be empty.")

    def format_event(event, data):
        return (
            f"event: {event}\n"
            f"data: {json.dumps(data)}\n\n"
        )

    def event_generator():

        try:
            for event in conversation_service.stream_multi_agent_message(
                workspace_id=workspace.id,
                conversation_id=conversation_id,
                message=data.message,
                strategy=data.strategy
            ):
                yield format_event(
                    event["event"],
                    event["data"]
                )

        except ConflictError as exc:
            yield format_event(
                "error",
                {"message": str(exc)}
            )

        except Exception:
            logger.exception("Agent streaming failed.")

            yield format_event(
                "error",
                {"message": "Unable to complete the request."}
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

