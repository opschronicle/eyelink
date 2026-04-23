from flask import Blueprint, jsonify, request
from flask_security import auth_required, current_user
from app.services import session_service

sessions_bp = Blueprint("sessions", __name__)


@sessions_bp.route("/api/sessions", methods=["GET"])
@auth_required()
def list_sessions():
    sessions = session_service.list_for_user(current_user.id)
    return jsonify({"data": {"sessions": [s.to_dict() for s in sessions]}})


@sessions_bp.route("/api/sessions", methods=["POST"])
@auth_required()
def create_session():
    body = request.get_json(silent=True) or {}
    title = (body.get("title") or "New Chat").strip()[:120]
    session = session_service.create(current_user.id, title)
    return jsonify({"data": {"session": session.to_dict()}}), 201
