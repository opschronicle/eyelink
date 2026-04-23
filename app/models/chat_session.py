from app.extensions import db
from app.utils.time import now_iso


class ChatSession(db.Model):
    __tablename__ = "chat_sessions"
    id = db.Column(db.String(36), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(120), nullable=False, default="New Chat")
    created_at = db.Column(db.String(32), nullable=False, default=now_iso)
    updated_at = db.Column(db.String(32), nullable=False, default=now_iso)

    messages = db.relationship("ChatMessage", backref="session", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
