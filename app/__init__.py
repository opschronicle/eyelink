import os
from flask import Flask, redirect, url_for, render_template
from dotenv import load_dotenv
from flask_security import SQLAlchemyUserDatastore, current_user

load_dotenv()


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
    app.config["SECURITY_PASSWORD_SALT"] = os.environ["SECURITY_PASSWORD_SALT"]
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///instance/app.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}

    app.config["SECURITY_REGISTERABLE"] = True
    app.config["SECURITY_SEND_REGISTER_EMAIL"] = False
    app.config["SECURITY_POST_LOGIN_VIEW"] = "/chat"
    app.config["SECURITY_POST_LOGOUT_VIEW"] = "/login"
    app.config["SECURITY_POST_REGISTER_VIEW"] = "/chat"
    app.config["SECURITY_LOGIN_USER_TEMPLATE"] = "security/login_user.html"
    app.config["SECURITY_REGISTER_USER_TEMPLATE"] = "security/register_user.html"

    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["REMEMBER_COOKIE_SAMESITE"] = "Lax"

    # Disable WTF CSRF for JSON API endpoints; Flask-Security handles CSRF for its own forms
    app.config["WTF_CSRF_CHECK_DEFAULT"] = False

    from app.extensions import db, security, csrf
    db.init_app(app)
    csrf.init_app(app)

    from app.models.user import User, Role
    from app.models.chat_session import ChatSession  # noqa: F401
    from app.models.chat_message import ChatMessage  # noqa: F401
    from app.utils.validators import ExtendedRegisterForm

    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, user_datastore, register_form=ExtendedRegisterForm)

    from app.blueprints.me import me_bp
    from app.blueprints.sessions import sessions_bp
    from app.blueprints.messages import messages_bp
    app.register_blueprint(me_bp)
    app.register_blueprint(sessions_bp)
    app.register_blueprint(messages_bp)

    @app.route("/")
    def index():
        return redirect(url_for("security.login"))

    @app.route("/chat")
    def chat():
        if not current_user.is_authenticated:
            return redirect(url_for("security.login"))
        return render_template("chat.html", user=current_user)

    with app.app_context():
        db.create_all()
        _seed_roles(user_datastore, db)

    return app


def _seed_roles(user_datastore, db):
    changed = False
    for role_name in ("Admin", "User"):
        if not user_datastore.find_role(role_name):
            user_datastore.create_role(name=role_name)
            changed = True
    if changed:
        db.session.commit()
