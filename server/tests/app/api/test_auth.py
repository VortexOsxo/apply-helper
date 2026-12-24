import pytest

from src.app.inputs import InputError


def test_signup_success(client):
    response = client.post(
        "/auth/signup",
        json={"pseudonym": "bobby", "email": "abc@example.com", "password": "Password1234!"},
    )
    assert response.status_code == 200
    body = response.get_json()

    assert body["token"] is not None
    assert body["user"]["email"] == "abc@example.com"
    assert body["user"]["pseudonym"] == "bobby"


@pytest.mark.parametrize(
    ("payload", "field", "error"),
    [
        ({}, "pseudonym", InputError.RequiredField),
        ({"pseudonym": "bobby", "email": "abc@example.com"}, "password", InputError.RequiredField),
        ({"pseudonym": "bobby", "password": "Password1234!"}, "email", InputError.RequiredField),
        ({"pseudonym": "", "email": "abc@example.com", "password": "Password1234!"}, "pseudonym", InputError.RequiredField),
        ({"pseudonym": " ", "email": "abc@example.com", "password": "Password1234!"}, "pseudonym", InputError.RequiredField),
        ({"pseudonym": 123, "email": "abc@example.com", "password": "Password1234!"}, "pseudonym", InputError.InvalidType),
        ({"pseudonym": "a" * 51, "email": "abc@example.com", "password": "Password1234!"}, "pseudonym", InputError.MaxLengthExceeded),
        ({"pseudonym": "bobby", "email": 123, "password": "Password1234!"}, "email", InputError.InvalidType),
        ({"pseudonym": "bobby", "email": "not-an-email", "password": "Password1234!"}, "email", InputError.InvalidFormat),
        ({"pseudonym": "bobby", "email": "abc@example.com", "password": 123}, "password", InputError.InvalidType),
        ({"pseudonym": "bobby", "email": "abc@example.com", "password": "short"}, "password", InputError.MinLengthExceeded),
        ({"pseudonym": "bobby", "email": "abc@example.com", "password": "abcdefgh"}, "password", InputError.InvalidFormat),
        ({"pseudonym": "bobby", "email": "abc@example.com", "password": "A1!" + "a" * 98}, "password", InputError.MaxLengthExceeded),
        ({"pseudonym": "bobby", "email": "abc@example.com", "password": "Passwordabcdefgh"}, "password", InputError.InvalidFormat),
    ],
)
def test_signup_rejects_invalid_input(client, payload, field, error):
    response = client.post("/auth/signup", json=payload)

    assert response.status_code == 400
    body = response.get_json()
    assert body[field] == error.value


def test_signup_rejects_duplicate_pseudonym(client):
    unique_email = "pseudonym-duplicate@example.com"
    created = client.post(
        "/auth/signup",
        json={"pseudonym": "duplicate-pseudonym", "email": unique_email, "password": "Password1234!"},
    )
    assert created.status_code == 200

    response = client.post(
        "/auth/signup",
        json={"pseudonym": "duplicate-pseudonym", "email": "another@example.com", "password": "Password1234!"},
    )

    assert response.status_code == 400
    assert response.get_json()["pseudonym"] == InputError.MustBeUnique.value


def test_signup_rejects_duplicate_email(client):
    created = client.post(
        "/auth/signup",
        json={"pseudonym": "email-owner", "email": "duplicate@example.com", "password": "Password1234!"},
    )
    assert created.status_code == 200

    response = client.post(
        "/auth/signup",
        json={"pseudonym": "another-pseudonym", "email": "duplicate@example.com", "password": "Password1234!"},
    )

    assert response.status_code == 400
    assert response.get_json()["email"] == InputError.MustBeUnique.value


def test_login_success(client):
    created = client.post(
        "/auth/signup",
        json={"pseudonym": "login-user", "email": "login-user@example.com", "password": "Password1234!"},
    )
    assert created.status_code == 200

    response = client.post(
        "/auth/login",
        json={"pseudonym": "login-user", "password": "Password1234!"},
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["token"] is not None
    assert body["user"]["pseudonym"] == "login-user"
    assert body["user"]["email"] == "login-user@example.com"


def test_login_rejects_unknown_pseudonym(client):
    response = client.post(
        "/auth/login",
        json={"pseudonym": "unknown-login-user", "password": "Password1234!"},
    )

    assert response.status_code == 401
    assert response.data == b""


def test_login_rejects_wrong_password(client):
    created = client.post(
        "/auth/signup",
        json={"pseudonym": "wrong-password-user", "email": "wrong-password-user@example.com", "password": "Password1234!"},
    )
    assert created.status_code == 200

    response = client.post(
        "/auth/login",
        json={"pseudonym": "wrong-password-user", "password": "Different1234!"},
    )

    assert response.status_code == 401
    assert response.data == b""

