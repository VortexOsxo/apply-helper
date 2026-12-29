from src.model.apply_question import ApplyQuestion

from ..database import read_many_query, read_single_query


class ApplyQuestionDataHandler:
    @classmethod
    def create_apply_question(cls, user_id: int, statement: str, answer: str) -> ApplyQuestion:
        query = (
            "INSERT INTO apply_questions (user_id, statement, answer) VALUES (%s, %s, %s) "
            "RETURNING id, user_id, statement, answer, date_answered;"
        )
        result = read_single_query(query, (user_id, statement, answer))
        return ApplyQuestion(**result)

    @classmethod
    def update_apply_question_answer(cls, user_id: int, question_id: int, answer: str) -> ApplyQuestion | None:
        query = (
            "UPDATE apply_questions SET answer = %s WHERE id = %s AND user_id = %s "
            "RETURNING id, user_id, statement, answer, date_answered;"
        )
        result = read_single_query(query, (answer, question_id, user_id))
        return ApplyQuestion(**result) if result else None

    @classmethod
    def delete_apply_question(cls, user_id: int, question_id: int):
        query = "DELETE FROM apply_questions WHERE id = %s AND user_id = %s RETURNING id;"
        read_single_query(query, (question_id, user_id))

    @classmethod
    def get_user_apply_questions(cls, user_id: int) -> list[ApplyQuestion]:
        query = (
            "SELECT id, user_id, statement, answer, date_answered "
            "FROM apply_questions WHERE user_id = %s;"
        )
        return [ApplyQuestion(**result) for result in read_many_query(query, (user_id,))]
