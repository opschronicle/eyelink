import uuid
from app.extensions import db
from app.models.chat_session import ChatSession
from app.repositories import chat_session_repository
from app.utils.time import now_iso


def create(user_id, title="New Chat"):
    title = (title or "New Chat").strip()[:120] or "New Chat"
    ts = now_iso()
    session = ChatSession(id=str(uuid.uuid4()), user_id=user_id, title=title, created_at=ts, updated_at=ts)
    chat_session_repository.add(session)
    db.session.commit()
    return session


def list_for_user(user_id):
    return chat_session_repository.get_sessions_for_user(user_id)


def get(session_id, user_id):
    return chat_session_repository.get_session(session_id, user_id)
