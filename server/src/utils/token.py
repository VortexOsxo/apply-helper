from flask import current_app
from datetime import datetime, timedelta, timezone
import jwt

def create_auth_token(user_id):
    return encode_token({
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
    })

def decode_token(token):
    return jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])


def encode_token(data):
    return jwt.encode(data, current_app.config["SECRET_KEY"], algorithm="HS256")
