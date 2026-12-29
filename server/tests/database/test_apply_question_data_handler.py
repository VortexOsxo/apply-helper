from datetime import datetime

import pytest

from src.database import write_query
from src.database.handlers import ApplyQuestionDataHandler, UserDataHandler


@pytest.fixture
def users():
    write_query("TRUNCATE TABLE apply_questions, users RESTART IDENTITY CASCADE;")
    first_user = UserDataHandler.create_user("first", "hash", "first@example.com")
    second_user = UserDataHandler.create_user("second", "hash", "second@example.com")
    yield first_user, second_user
    write_query("TRUNCATE TABLE apply_questions, users RESTART IDENTITY CASCADE;")


def test_create_and_get_user_apply_questions(users):
    first_user, second_user = users
    first = ApplyQuestionDataHandler.create_apply_question(
        first_user.id, "What's your strength?", "Problem-solving"
    )
    second = ApplyQuestionDataHandler.create_apply_question(
        second_user.id, "Why apply?", "I'm interested"
    )

    assert first.id == 1
    assert first.user_id == first_user.id
    assert second.user_id == second_user.id
    assert isinstance(first.date_answered, datetime)
    assert first.to_dict() == {
        "id": first.id,
        "statement": "What's your strength?",
        "answer": "Problem-solving",
        "date_answered": first.date_answered.isoformat(),
    }
    assert ApplyQuestionDataHandler.get_user_apply_questions(first_user.id) == [first]
    assert ApplyQuestionDataHandler.get_user_apply_questions(second_user.id) == [second]


def test_update_apply_question_answer_is_limited_to_owner(users):
    first_user, second_user = users
    question = ApplyQuestionDataHandler.create_apply_question(
        first_user.id, "Why apply?", "First answer"
    )
    other = ApplyQuestionDataHandler.create_apply_question(
        second_user.id, "Another question?", "Other answer"
    )

    assert ApplyQuestionDataHandler.update_apply_question_answer(
        second_user.id, question.id, "Unauthorized update"
    ) is None

    updated = ApplyQuestionDataHandler.update_apply_question_answer(
        first_user.id, question.id, "Updated answer"
    )

    assert updated.id == question.id
    assert updated.statement == question.statement
    assert updated.answer == "Updated answer"
    assert updated.date_answered == question.date_answered
    assert ApplyQuestionDataHandler.get_user_apply_questions(first_user.id) == [updated]
    assert ApplyQuestionDataHandler.get_user_apply_questions(second_user.id) == [other]
    assert ApplyQuestionDataHandler.update_apply_question_answer(
        first_user.id, 999, "Missing"
    ) is None


def test_delete_apply_question_is_limited_to_owner(users):
    first_user, second_user = users
    question = ApplyQuestionDataHandler.create_apply_question(
        first_user.id, "Why apply?", "Answer"
    )
    other = ApplyQuestionDataHandler.create_apply_question(
        second_user.id, "Another question?", "Other answer"
    )

    ApplyQuestionDataHandler.delete_apply_question(second_user.id, question.id)
    assert ApplyQuestionDataHandler.get_user_apply_questions(first_user.id) == [question]
    assert ApplyQuestionDataHandler.get_user_apply_questions(second_user.id) == [other]

    ApplyQuestionDataHandler.delete_apply_question(first_user.id, question.id)
    assert ApplyQuestionDataHandler.get_user_apply_questions(first_user.id) == []
    assert ApplyQuestionDataHandler.get_user_apply_questions(second_user.id) == [other]
