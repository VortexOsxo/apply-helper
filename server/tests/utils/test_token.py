import pytest
from flask import Flask

from src.utils.token import encode_auth_token, decode_auth_token


@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test-secret-key-with-at-least-32-chars"
    return app


def test_decode_token_returns_token(app):
    with app.app_context():
        user_id, exp = decode_auth_token(encode_auth_token(123))

    assert exp is not None
    assert user_id == 123


@pytest.mark.parametrize("token", ["", "not-a-token"])
def test_decode_token_rejects_invalid_token(app, token):
    with app.app_context():
        user_id, exp = decode_auth_token(token)
    assert user_id is None
    assert exp is None
