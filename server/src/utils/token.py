from flask import current_app
from datetime import datetime, timedelta, timezone
import jwt

def encode_auth_token(user_id):
    return encode_token({
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
    })

def decode_auth_token(token):
    try:
        token_data = decode_token(token)
    except jwt.InvalidTokenError:
        return None, None

    user_id = token_data.get("user_id")
    exp = token_data.get("exp")
    if isinstance(user_id, bool) or not isinstance(user_id, int):
        return None, None
    if isinstance(exp, bool) or not isinstance(exp, (int, float)):
        return None, None

    return user_id, datetime.fromtimestamp(exp, timezone.utc)

def decode_token(token):
    return jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])

def encode_token(data):
    return jwt.encode(data, current_app.config["SECRET_KEY"], algorithm="HS256")
