from flask import Blueprint, jsonify
from psycopg.errors import UniqueViolation
from werkzeug.security import check_password_hash, generate_password_hash

from src.database.handlers import UserDataHandler
from src.utils.token import create_auth_token

from ..inputs import validate, InputError, validators
from ..middlewares import on_exception


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/signup")
@validate({
    ("pseudonym", validators.StringValidator(max_length=50)),
    ("password", validators.PasswordValidator()),
    ("email", validators.EmailValidator()),
})
@on_exception(status_code=400)
def signup(pseudonym, password, email):
    password_hash = generate_password_hash(password)
    try:
        user = UserDataHandler.create_user(pseudonym, password_hash, email)
    except UniqueViolation as error:
        errors = {}
        if error.diag.constraint_name == "users_pseudonym_key":
            errors["pseudonym"] = InputError.MustBeUnique
        if error.diag.constraint_name == "users_email_key":
            errors["email"] = InputError.MustBeUnique
        return jsonify(errors), 400
    return jsonify({"token": create_auth_token(user.id), "user": user.to_dict()}), 200


@auth_bp.post("/login")
@on_exception(status_code=401)
@validate({
    ("pseudonym", validators.StringValidator(max_length=50)),
    ("password", validators.PasswordValidator()),
})
def login(pseudonym, password):
    user = UserDataHandler.get_user_by_pseudonym(pseudonym)
    if user is None or not check_password_hash(user.password_hash, password):
        return "", 401

    return jsonify({"token": create_auth_token(user.id), "user": user.to_dict()}), 200
