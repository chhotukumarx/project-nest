import getpass
import os
import re
from datetime import datetime, timedelta, timezone
from functools import wraps
from urllib.parse import urlparse

import click
import jwt
from dotenv import load_dotenv
from flask import Flask, g, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()
db = SQLAlchemy()

REASONS = {"collaboration", "freelance", "mentorship", "feedback", "friendship", "question", "other"}
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(12), default="user", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    def as_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "role": self.role}


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    summary = db.Column(db.String(600), nullable=False)
    category = db.Column(db.String(80), nullable=False, default="Web application")
    stack = db.Column(db.JSON, nullable=False, default=list)
    year = db.Column(db.String(8), nullable=False, default="")
    live_url = db.Column(db.String(500), nullable=False, default="")
    repo_url = db.Column(db.String(500), nullable=False, default="")
    featured = db.Column(db.Boolean, nullable=False, default=False)
    published = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    def as_dict(self):
        return {key: getattr(self, key) for key in (
            "id", "title", "summary", "category", "stack", "year",
            "live_url", "repo_url", "featured", "published"
        )}


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    subject = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    reasons = db.Column(db.JSON, nullable=False, default=list)
    status = db.Column(db.String(20), nullable=False, default="new")
    hidden_by_user = db.Column(db.Boolean, nullable=False, default=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    author = db.relationship("User", lazy="joined")
    revisions = db.relationship("MessageRevision", back_populates="message", order_by="MessageRevision.version")

    def as_dict(self):
        return {
            "id": self.id, "user_id": self.user_id, "sender": self.author.name,
            "email": self.author.email, "subject": self.subject,
            "description": self.description, "reasons": self.reasons,
            "status": self.status, "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "hidden_by_user": self.hidden_by_user,
        }


class MessageRevision(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message_id = db.Column(db.Integer, db.ForeignKey("message.id"), nullable=False, index=True)
    version = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    reasons = db.Column(db.JSON, nullable=False)
    saved_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    message = db.relationship("Message", back_populates="revisions")
    __table_args__ = (db.UniqueConstraint("message_id", "version"),)

    def as_dict(self):
        return {
            "id": self.id, "message_id": self.message_id, "version": self.version,
            "subject": self.subject, "description": self.description,
            "reasons": self.reasons, "saved_at": self.saved_at.isoformat(),
        }


def validate_message_data(data):
    subject = str(data.get("subject", "")).strip()
    description = str(data.get("description", "")).strip()
    reasons = data.get("reasons", [])
    if not 3 <= len(subject) <= 160 or not 10 <= len(description) <= 3000:
        return None, "Subject must be 3–160 characters and description 10–3000 characters."
    if not isinstance(reasons, list) or not reasons or len(reasons) > len(REASONS) or any(not isinstance(r, str) or r not in REASONS for r in reasons):
        return None, "Select at least one valid contact reason."
    return {
        "subject": subject,
        "description": description,
        "reasons": list(dict.fromkeys(reasons)),
    }, None


def response_error(message, status=400):
    return jsonify({"error": message}), status


def token_for(user, secret):
    now = datetime.now(timezone.utc)
    return jwt.encode({
        "sub": str(user.id), "iat": now, "exp": now + timedelta(hours=24)
    }, secret, algorithm="HS256")


def authenticated(admin=False):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            if not header.startswith("Bearer "):
                return response_error("Sign in to continue.", 401)
            try:
                payload = jwt.decode(header[7:], g.app.config["SECRET_KEY"], algorithms=["HS256"])
                user = db.session.get(User, int(payload["sub"]))
            except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
                return response_error("Your session has expired. Please sign in again.", 401)
            if not user:
                return response_error("User not found.", 401)
            if admin and user.role != "admin":
                return response_error("Admin access required.", 403)
            g.current_user = user
            return fn(*args, **kwargs)
        return wrapped
    return decorator


def valid_url(value):
    if not value:
        return True
    parts = urlparse(value)
    return parts.scheme in {"https", "http"} and bool(parts.netloc)


def update_project(project, data):
    title = str(data.get("title", "")).strip()
    summary = str(data.get("summary", "")).strip()
    category = str(data.get("category", "Web application")).strip()
    stack = data.get("stack", [])
    if not title or len(title) > 120 or not summary or len(summary) > 600:
        return "Title (1–120 chars) and summary (1–600 chars) are required."
    if not category or len(category) > 80:
        return "Category must be 1–80 characters."
    if not isinstance(stack, list) or len(stack) > 12 or any(not isinstance(s, str) or len(s) > 30 for s in stack):
        return "Stack must be a list of at most 12 short labels."
    for key in ("live_url", "repo_url"):
        value = str(data.get(key, "")).strip()
        if len(value) > 500 or not valid_url(value):
            return f"{key} must be a valid http(s) URL."
        setattr(project, key, value)
    project.title = title
    project.summary = summary
    project.category = category
    project.stack = [s.strip() for s in stack if s.strip()]
    project.year = str(data.get("year", ""))[:8].strip()
    project.featured = data.get("featured") is True
    project.published = data.get("published") is not False
    return None


def create_app(test_config=None):
    app = Flask(__name__)
    environment = os.getenv("APP_ENV", "development")
    database_url = os.getenv("DATABASE_URL", "").strip()
    if environment == "production" and not database_url:
        raise RuntimeError("Set DATABASE_URL to a PostgreSQL connection string before deployment.")
    if environment == "production" and not database_url.startswith(("postgres://", "postgresql://", "postgresql+psycopg://")):
        raise RuntimeError("Production requires a PostgreSQL DATABASE_URL.")
    database_url = database_url or "sqlite:///project_nest.db"
    if database_url.startswith("postgres://"):
        database_url = "postgresql+psycopg://" + database_url[len("postgres://"):]
    elif database_url.startswith("postgresql://"):
        database_url = "postgresql+psycopg://" + database_url[len("postgresql://"):]
    secret = os.getenv("SECRET_KEY", "local-dev-secret-do-not-use-online")
    if os.getenv("APP_ENV") == "production" and secret == "local-dev-secret-do-not-use-online":
        raise RuntimeError("Set SECRET_KEY before deploying the backend.")
    app.config.update(
        SECRET_KEY=secret,
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )
    if environment == "production":
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "pool_size": 1,
            "max_overflow": 0,
            "pool_pre_ping": True,
            "pool_recycle": 180,
            "connect_args": {"prepare_threshold": None, "sslmode": "require"},
        }
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    allowed_origins = [s.strip() for s in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173").split(",") if s.strip()]
    CORS(app, resources={r"/api/*": {"origins": allowed_origins}})
    if environment != "production":
        with app.app_context():
            db.create_all()

    @app.before_request
    def bind_app():
        g.app = app

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "project-nest"})

    @app.get("/api/ready")
    def ready():
        try:
            db.session.execute(text("SELECT 1"))
        except SQLAlchemyError:
            return jsonify({"status": "unavailable", "database": "disconnected"}), 503
        return jsonify({"status": "ok", "database": "connected"})

    @app.post("/api/auth/register")
    def register():
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        email = str(data.get("email", "")).strip().lower()
        password = data.get("password", "")
        if not 2 <= len(name) <= 100 or not EMAIL_RE.fullmatch(email) or len(email) > 255:
            return response_error("Enter a valid name and email.")
        if not isinstance(password, str) or len(password) < 8 or len(password) > 128:
            return response_error("Password must be 8–128 characters.")
        if db.session.scalar(select(User).where(User.email == email)):
            return response_error("An account with that email already exists.", 409)
        user = User(name=name, email=email, password_hash=generate_password_hash(password), role="user")
        db.session.add(user)
        db.session.commit()
        return jsonify({"token": token_for(user, app.config["SECRET_KEY"]), "user": user.as_dict()}), 201

    @app.post("/api/auth/login")
    def login():
        data = request.get_json(silent=True) or {}
        email = str(data.get("email", "")).strip().lower()
        user = db.session.scalar(select(User).where(User.email == email))
        if not user or not check_password_hash(user.password_hash, str(data.get("password", ""))):
            return response_error("Invalid email or password.", 401)
        return jsonify({"token": token_for(user, app.config["SECRET_KEY"]), "user": user.as_dict()})

    @app.get("/api/auth/me")
    @authenticated()
    def me():
        return jsonify({"user": g.current_user.as_dict()})

    @app.get("/api/projects")
    def projects():
        query = select(Project).order_by(Project.id.desc())
        admin_view = request.args.get("all") == "1"
        if admin_view:
            header = request.headers.get("Authorization", "")
            try:
                payload = jwt.decode(header.removeprefix("Bearer "), app.config["SECRET_KEY"], algorithms=["HS256"])
                user = db.session.get(User, int(payload["sub"]))
                if not user or user.role != "admin":
                    return response_error("Admin access required.", 403)
            except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
                return response_error("Admin access required.", 403)
        else:
            query = query.where(Project.published.is_(True))
        rows = db.session.scalars(query).all()
        return jsonify({"projects": [row.as_dict() for row in rows]})

    @app.post("/api/projects")
    @authenticated(admin=True)
    def add_project():
        project = Project()
        error = update_project(project, request.get_json(silent=True) or {})
        if error:
            return response_error(error)
        db.session.add(project)
        db.session.commit()
        return jsonify({"project": project.as_dict()}), 201

    @app.put("/api/projects/<int:project_id>")
    @authenticated(admin=True)
    def edit_project(project_id):
        project = db.session.get(Project, project_id)
        if not project:
            return response_error("Project not found.", 404)
        error = update_project(project, request.get_json(silent=True) or {})
        if error:
            return response_error(error)
        db.session.commit()
        return jsonify({"project": project.as_dict()})

    @app.delete("/api/projects/<int:project_id>")
    @authenticated(admin=True)
    def delete_project(project_id):
        project = db.session.get(Project, project_id)
        if not project:
            return response_error("Project not found.", 404)
        db.session.delete(project)
        db.session.commit()
        return "", 204

    @app.route("/api/messages", methods=["GET", "POST"])
    @authenticated()
    def messages():
        user = g.current_user
        if request.method == "GET":
            query = select(Message).order_by(Message.id.desc())
            if user.role != "admin":
                query = query.where(Message.user_id == user.id, Message.hidden_by_user.is_(False))
            rows = db.session.scalars(query).all()
            return jsonify({"messages": [row.as_dict() for row in rows]})
        values, error = validate_message_data(request.get_json(silent=True) or {})
        if error:
            return response_error(error)
        message = Message(user_id=user.id, **values)
        db.session.add(message)
        db.session.flush()
        db.session.add(MessageRevision(message_id=message.id, version=1, **values))
        db.session.commit()
        return jsonify({"message": message.as_dict()}), 201

    @app.put("/api/messages/<int:message_id>")
    @authenticated()
    def update_message(message_id):
        message = db.session.get(Message, message_id)
        if not message:
            return response_error("Message not found.", 404)
        if message.user_id != g.current_user.id or message.hidden_by_user:
            return response_error("You cannot edit this message.", 403)
        values, error = validate_message_data(request.get_json(silent=True) or {})
        if error:
            return response_error(error)
        if all(getattr(message, key) == value for key, value in values.items()):
            return jsonify({"message": message.as_dict()})
        for key, value in values.items():
            setattr(message, key, value)
        message.updated_at = datetime.now(timezone.utc)
        current_version = db.session.scalar(
            select(db.func.max(MessageRevision.version)).where(MessageRevision.message_id == message.id)
        ) or 0
        db.session.add(MessageRevision(message_id=message.id, version=current_version + 1, **values))
        db.session.commit()
        return jsonify({"message": message.as_dict()})

    @app.delete("/api/messages/<int:message_id>")
    @authenticated()
    def hide_message(message_id):
        message = db.session.get(Message, message_id)
        if not message:
            return response_error("Message not found.", 404)
        if message.user_id != g.current_user.id:
            return response_error("You cannot delete this message.", 403)
        message.hidden_by_user = True
        message.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return "", 204

    @app.get("/api/messages/<int:message_id>/history")
    @authenticated(admin=True)
    def message_history(message_id):
        message = db.session.get(Message, message_id)
        if not message:
            return response_error("Message not found.", 404)
        return jsonify({
            "message_id": message.id,
            "revisions": [revision.as_dict() for revision in message.revisions],
        })

    @app.patch("/api/messages/<int:message_id>")
    @authenticated(admin=True)
    def edit_message_status(message_id):
        message = db.session.get(Message, message_id)
        if not message:
            return response_error("Message not found.", 404)
        status = (request.get_json(silent=True) or {}).get("status")
        if status not in {"new", "read", "replied"}:
            return response_error("Status must be new, read, or replied.")
        message.status = status
        db.session.commit()
        return jsonify({"message": message.as_dict()})

    @app.cli.command("create-admin")
    def create_admin():
        email = click.prompt("Admin email").strip().lower()
        if not EMAIL_RE.fullmatch(email):
            raise click.ClickException("Invalid email.")
        name = click.prompt("Display name")
        password = getpass.getpass("Admin password (8+ characters): ")
        if len(password) < 8:
            raise click.ClickException("Password must have at least 8 characters.")
        existing = db.session.scalar(select(User).where(User.email == email))
        if existing:
            raise click.ClickException("That email already has an account. Use a new admin email.")
        user = User(name=name, email=email, password_hash=generate_password_hash(password), role="admin")
        db.session.add(user)
        db.session.commit()
        click.echo(f"Created admin account: {email}")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
