import uuid
from app.extensions import db
from app.models.chat_message import ChatMessage
from app.repositories import chat_message_repository
from app.utils.time import now_iso

ASSISTANT_REPLY = "Message received"


def send(session, user_id, content):
    ts = now_iso()
    seq = chat_message_repository.next_sequence_no(session.id)

    user_msg = ChatMessage(
        id=str(uuid.uuid4()),
        session_id=session.id,
        user_id=user_id,
        role="user",
        content=content,
        sequence_no=seq,
        created_at=ts,
    )
    assistant_msg = ChatMessage(
        id=str(uuid.uuid4()),
        session_id=session.id,
        user_id=user_id,
        role="assistant",
        content=ASSISTANT_REPLY,
        sequence_no=seq + 1,
        created_at=ts,
    )

    chat_message_repository.add(user_msg)
    chat_message_repository.add(assistant_msg)

    session.updated_at = ts
    if session.title == "New Chat":
        session.title = content[:50]

    db.session.commit()
    return [user_msg, assistant_msg]


def get_for_session(session_id):
    return chat_message_repository.get_messages_for_session(session_id)
