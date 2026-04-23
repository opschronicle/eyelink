from flask import Blueprint, jsonify
from flask_security import auth_required, current_user

me_bp = Blueprint("me", __name__)


@me_bp.route("/api/me")
@auth_required()
def get_me():
    return jsonify({
        "data": {
            "user": {
                "id": current_user.id,
                "name": current_user.name,
                "email": current_user.email,
                "roles": [r.name for r in current_user.roles],
            }
        }
    })
