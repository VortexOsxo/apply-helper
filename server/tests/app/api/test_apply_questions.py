import pytest

from src.app.inputs import InputError
from src.database import write_query
from src.database.handlers import ApplyQuestionDataHandler, UserDataHandler
from tests.app.api.utils import create_auth_header


@pytest.fixture
def users():
    write_query("TRUNCATE TABLE apply_questions, users RESTART IDENTITY CASCADE;")
    user = UserDataHandler.create_user("first", "hash", "first@example.com")
    other_user = UserDataHandler.create_user("second", "hash", "second@example.com")
    yield user, other_user
    write_query("TRUNCATE TABLE apply_questions, users RESTART IDENTITY CASCADE;")


@pytest.mark.parametrize(
    ("method", "url"),
    [
        ("get", "/apply-questions"),
        ("post", "/apply-questions"),
        ("patch", "/apply-questions/1"),
        ("delete", "/apply-questions/1"),
    ],
)
def test_apply_questions_require_authentication(client, method, url):
    response = getattr(client, method)(url)

    assert response.status_code == 401


def test_create_and_list_apply_questions(client, users):
    user, other_user = users
    headers = create_auth_header(user.id)
    assert client.get("/apply-questions", headers=headers).get_json() == []

    response = client.post(
        "/apply-questions",
        json={"statement": "Why apply?", "answer": "I'm interested"},
        headers=headers,
    )

    assert response.status_code == 201
    question = response.get_json()
    assert question["statement"] == "Why apply?"
    assert question["answer"] == "I'm interested"
    assert question["date_answered"]
    assert client.get("/apply-questions", headers=headers).get_json() == [question]
    assert client.get("/apply-questions", headers=create_auth_header(other_user.id)).get_json() == []
    assert ApplyQuestionDataHandler.get_user_apply_questions(user.id)[0].to_dict() == question


@pytest.mark.parametrize(
    ("payload", "field", "error"),
    [
        ({"answer": "Answer"}, "statement", InputError.RequiredField),
        ({"statement": " "}, "statement", InputError.RequiredField),
        ({"statement": 1}, "statement", InputError.InvalidType),
        ({"statement": "Question"}, "answer", InputError.RequiredField),
        ({"statement": "Question", "answer": " "}, "answer", InputError.RequiredField),
        ({"statement": "Question", "answer": 1}, "answer", InputError.InvalidType),
    ],
)
def test_create_rejects_invalid_input(client, users, payload, field, error):
    user, _ = users

    response = client.post("/apply-questions", json=payload, headers=create_auth_header(user.id))

    assert response.status_code == 400
    assert response.get_json()[field] == error.value
    assert ApplyQuestionDataHandler.get_user_apply_questions(user.id) == []


def test_update_apply_question_answer(client, users):
    user, other_user = users
    headers = create_auth_header(user.id)
    question = ApplyQuestionDataHandler.create_apply_question(user.id, "Why apply?", "Original")
    url = f"/apply-questions/{question.id}"

    unauthorized = client.patch(
        url, json={"answer": "Hijacked"}, headers=create_auth_header(other_user.id)
    )
    assert unauthorized.status_code == 404
    assert ApplyQuestionDataHandler.get_user_apply_questions(user.id) == [question]

    response = client.patch(url, json={"answer": "Updated"}, headers=headers)

    assert response.status_code == 200
    assert response.get_json() == {**question.to_dict(), "answer": "Updated"}
    assert ApplyQuestionDataHandler.get_user_apply_questions(user.id)[0].to_dict() == response.get_json()
    missing = client.patch("/apply-questions/999", json={"answer": "Updated"}, headers=headers)
    assert missing.status_code == 404


@pytest.mark.parametrize(
    ("payload", "error"),
    [
        ({}, InputError.RequiredField),
        ({"answer": " "}, InputError.RequiredField),
        ({"answer": 1}, InputError.InvalidType),
    ],
)
def test_update_rejects_invalid_answer(client, users, payload, error):
    user, _ = users
    question = ApplyQuestionDataHandler.create_apply_question(user.id, "Why apply?", "Original")

    response = client.patch(
        f"/apply-questions/{question.id}", json=payload, headers=create_auth_header(user.id)
    )

    assert response.status_code == 400
    assert response.get_json()["answer"] == error.value
    assert ApplyQuestionDataHandler.get_user_apply_questions(user.id) == [question]


def test_delete_apply_question(client, users):
    user, other_user = users
    headers = create_auth_header(user.id)
    question = ApplyQuestionDataHandler.create_apply_question(user.id, "Why apply?", "Answer")
    other = ApplyQuestionDataHandler.create_apply_question(user.id, "Another?", "Other")
    url = f"/apply-questions/{question.id}"

    assert client.delete(url, headers=create_auth_header(other_user.id)).status_code == 204
    assert len(ApplyQuestionDataHandler.get_user_apply_questions(user.id)) == 2

    response = client.delete(url, headers=headers)

    assert response.status_code == 204
    assert response.data == b""
    assert ApplyQuestionDataHandler.get_user_apply_questions(user.id) == [other]
    assert client.delete(url, headers=headers).status_code == 204
