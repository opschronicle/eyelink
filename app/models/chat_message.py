from app.extensions import db
from app.utils.time import now_iso


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"
    id = db.Column(db.String(36), primary_key=True)
    session_id = db.Column(db.String(36), db.ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    role = db.Column(db.String(16), nullable=False)
    content = db.Column(db.Text, nullable=False)
    sequence_no = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.String(32), nullable=False, default=now_iso)

    __table_args__ = (db.UniqueConstraint("session_id", "sequence_no"),)

    def to_dict(self):
        return {
            "id": self.id,
            "role": self.role,
            "content": self.content,
            "sequence_no": self.sequence_no,
            "created_at": self.created_at,
        }
