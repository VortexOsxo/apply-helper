from datetime import datetime, timezone
from flask import request, g
from functools import wraps

from src.utils.token import decode_auth_token

def get_token_data():
    token = None
    if "Authorization" in request.headers:
        header_parts = request.headers.get("Authorization", "").split()
        token = (
            header_parts[1]
            if len(header_parts) == 2 and header_parts[0] == "Bearer"
            else None
        )

    if token is None:
        return None, None

    return decode_auth_token(token)
    

def login_required(func):
    @wraps(func)
    def middleware(*args, **kwargs):
        user_id, exp = get_token_data()
        if user_id is None:
            return "", 401
        if exp <= datetime.now(timezone.utc):
            return "", 401

        g.user_id = user_id
        return func(*args, **kwargs)
    return middleware