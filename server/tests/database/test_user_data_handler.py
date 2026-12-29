from pytest import fixture, raises
from psycopg.errors import UniqueViolation

from src.database.handlers import UserDataHandler
from src.database import write_query

@fixture
def clear_user_table():
    write_query("TRUNCATE TABLE apply_questions, users RESTART IDENTITY CASCADE;")
    yield

def test_user_creation_returns_an_id(clear_user_table):
    user = UserDataHandler.create_user("pseudo", "hash", "a@b.c")
    assert user.id == 1

def test_user_creation_duplicated_username(clear_user_table):
    user = UserDataHandler.create_user("pseudo", "hash", "a@b.c")
    assert user.id == 1

    with raises(UniqueViolation) as error:
        UserDataHandler.create_user("pseudo", "hash", "other@b.c")

    assert error.value.diag.constraint_name == "users_pseudonym_key"
    assert "Key (pseudonym)" in error.value.diag.message_detail

def test_user_creation_duplicated_email(clear_user_table):
    user = UserDataHandler.create_user("pseudo", "hash", "a@b.c")
    assert user.id == 1

    with raises(UniqueViolation) as error:
        UserDataHandler.create_user("other", "hash", "a@b.c")

    assert error.value.diag.constraint_name == "users_email_key"
    assert "Key (email)" in error.value.diag.message_detail

def test_get_user(clear_user_table):
    user_by_creation = UserDataHandler.create_user("pseudo", "hash", "a@b.c")

    user_by_read = UserDataHandler.get_user(id=1)
    assert user_by_creation == user_by_read

def test_get_user_not_found(clear_user_table):
    assert UserDataHandler.get_user(id=1) is None