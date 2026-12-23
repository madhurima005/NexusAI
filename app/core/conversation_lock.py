from threading import Lock
from contextlib import contextmanager

from app.core.exceptions import ConflictError


active_conversations = set()
registry_lock = Lock()


@contextmanager
def conversation_lock(conversation_id):

    with registry_lock:
        if conversation_id in active_conversations:
            raise ConflictError(
                "Conversation is already processing a message."
            )

        active_conversations.add(conversation_id)

    try:
        yield

    finally:
        with registry_lock:
            active_conversations.discard(conversation_id)