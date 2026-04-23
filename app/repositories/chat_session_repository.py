from app.extensions import db
from app.models.chat_session import ChatSession


def get_sessions_for_user(user_id):
    return ChatSession.query.filter_by(user_id=user_id).order_by(ChatSession.updated_at.desc()).all()


def get_session(session_id, user_id):
    return ChatSession.query.filter_by(id=session_id, user_id=user_id).first()


def add(session):
    db.session.add(session)
