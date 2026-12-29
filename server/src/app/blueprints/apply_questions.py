from flask import Blueprint, g

from src.database.handlers import ApplyQuestionDataHandler

from ..inputs import validate, validators
from ..middlewares.auth import login_required
from ..utils import jsonify_object, jsonify_objects


apply_questions_bp = Blueprint("apply_questions", __name__, url_prefix="/apply-questions")


@apply_questions_bp.get("")
@login_required
def get_apply_questions():
    return jsonify_objects(ApplyQuestionDataHandler.get_user_apply_questions(user_id=g.user_id))


@apply_questions_bp.post("")
@login_required
@validate({
    ("statement", validators.StringValidator()),
    ("answer", validators.StringValidator()),
})
def create_apply_question(statement, answer):
    question = ApplyQuestionDataHandler.create_apply_question(g.user_id, statement, answer)
    return jsonify_object(question, status_code=201)


@apply_questions_bp.patch("/<int:question_id>")
@login_required
@validate({
    ("answer", validators.StringValidator()),
})
def update_apply_question_answer(question_id, answer):
    question = ApplyQuestionDataHandler.update_apply_question_answer(g.user_id, question_id, answer)
    return jsonify_object(question)


@apply_questions_bp.delete("/<int:question_id>")
@login_required
def delete_apply_question(question_id):
    ApplyQuestionDataHandler.delete_apply_question(g.user_id, question_id)
    return "", 204
