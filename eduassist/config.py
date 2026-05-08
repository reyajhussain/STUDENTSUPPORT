import os

from dotenv import load_dotenv


load_dotenv()


def _get_database_uri():
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url or database_url == "postgresql://username:password@localhost/eduassist":
        return "sqlite:///eduassist.db"
    return database_url


class Config:
    SQLALCHEMY_DATABASE_URI = _get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY", "your_secret_key_here")
    HF_API_KEY = os.getenv("HF_API_KEY", "")
    DEBUG = os.getenv("FLASK_ENV", "").lower() == "development"
