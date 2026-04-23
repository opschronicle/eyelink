from flask import Blueprint, jsonify, request
from flask_security import auth_required, current_user
from app.services import session_service, message_service

messages_bp = Blueprint("messages", __name__)


@messages_bp.route("/api/sessions/<session_id>/messages", methods=["GET"])
@auth_required()
def get_messages(session_id):
    session = session_service.get(session_id, current_user.id)
    if not session:
        return jsonify({"error": {"code": "SESSION_NOT_FOUND", "message": "Chat session not found"}}), 404
    msgs = message_service.get_for_session(session_id)
    return jsonify({
        "data": {
            "session": {"id": session.id, "title": session.title},
            "messages": [m.to_dict() for m in msgs],
        }
    })


@messages_bp.route("/api/sessions/<session_id>/messages", methods=["POST"])
@auth_required()
def send_message(session_id):
    session = session_service.get(session_id, current_user.id)
    if not session:
        return jsonify({"error": {"code": "SESSION_NOT_FOUND", "message": "Chat session not found"}}), 404

    body = request.get_json(silent=True) or {}
    content = (body.get("content") or "").strip()

    if not content:
        return jsonify({"error": {"code": "INVALID_INPUT", "message": "Message content is required"}}), 400
    if len(content) > 4000:
        return jsonify({"error": {"code": "INVALID_INPUT", "message": "Message content exceeds 4000 characters"}}), 400

    msgs = message_service.send(session, current_user.id, content)
    return jsonify({"data": {"messages": [m.to_dict() for m in msgs]}}), 201
