import os
import secrets
import string
from urllib.parse import urlparse
from datetime import datetime, timedelta
import qrcode

from models import URL, db

ALPHABET = string.ascii_letters + string.digits

def normalize_url(u: str) -> str:
    # Prepend scheme if missing
    parsed = urlparse(u)
    if not parsed.scheme:
        return "http://" + u
    return u

def generate_short_code(length: int = 6) -> str:
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))

def unique_code(length: int = 6) -> str:
    code = generate_short_code(length)
    while URL.query.filter_by(short_code=code).first() is not None:
        code = generate_short_code(length)
    return code

def expiry_from_choice(choice: str):
    if choice == "7":
        return datetime.utcnow() + timedelta(days=7)
    if choice == "30":
        return datetime.utcnow() + timedelta(days=30)
    return None

def save_qr_image(target_url: str, out_folder: str, filename: str) -> str:
    os.makedirs(out_folder, exist_ok=True)
    path = os.path.join(out_folder, f"{filename}.png")
    img = qrcode.make(target_url)
    img.save(path)
    return path
