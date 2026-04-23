from app.extensions import db
from app.models.chat_message import ChatMessage


def get_messages_for_session(session_id):
    return ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.sequence_no).all()


def next_sequence_no(session_id):
    result = db.session.query(db.func.max(ChatMessage.sequence_no)).filter_by(session_id=session_id).scalar()
    return (result or 0) + 1


def add(message):
    db.session.add(message)
