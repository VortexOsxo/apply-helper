from src.utils.token import encode_auth_token


def create_auth_header(user_id):
    return {"Authorization": f"Bearer {encode_auth_token(user_id)}"}
