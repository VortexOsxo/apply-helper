from datetime import datetime, timezone

from src.model import User


def test_create_user_object():
    user = User(id=1, pseudonym="name", password_hash="hash", email='a@b.c', date_added=datetime.now(tz=timezone.utc))
    assert user is not None

def test_password_hash_not_in_dict():
    user = User(id=1, pseudonym="name", password_hash="hash", email='a@b.c', date_added=datetime.now(tz=timezone.utc))
    dict = user.to_dict()
    assert 'password' not in dict
    assert 'password_hash' not in dict