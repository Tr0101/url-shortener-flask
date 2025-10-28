import os
from pathlib import Path

class Config:
    # You should change this in production
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    # SQLite DB in instance folder
    BASE_DIR = Path(__file__).resolve().parent
    INSTANCE_DIR = BASE_DIR / "instance"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{INSTANCE_DIR / 'shortener.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Rate limit defaults
    RATELIMIT_DEFAULT = "50 per hour"
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")

    # App settings
    BASE_DOMAIN = os.environ.get("BASE_DOMAIN", "http://localhost:5000")
    QR_FOLDER = str(BASE_DIR / "static" / "qr_codes")
    ALIAS_MIN_LEN = 3
    ALIAS_MAX_LEN = 30
