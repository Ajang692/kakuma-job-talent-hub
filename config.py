import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # CHANGE THIS before going live. Set a real value in the environment.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # Relative sqlite path is created inside the "instance" folder.
    # For PostgreSQL later: "postgresql://user:pass@host/dbname"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///kakuma.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Private uploads: NOT inside the static folder.
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "instance", "uploads")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB per upload
    ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # Set to True when the site runs on HTTPS
    SESSION_COOKIE_SECURE = False
