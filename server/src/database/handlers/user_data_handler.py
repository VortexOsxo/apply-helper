from src.model import User

from ..database import get_db_access, read_single_query

class UserDataHandler:
    @classmethod
    def create_user(cls, pseudonym: str, password_hash: str,  email: str) -> User:
        with get_db_access() as conn:
            cur = conn.cursor()

            query = f"INSERT INTO users (pseudonym, password_hash, email) values (%s, %s, %s) RETURNING id, date_added;"
            params = (pseudonym, password_hash, email)
            cur.execute(query, params)
            user_id, date_added = cur.fetchone()

            return User(user_id, *params, date_added=date_added)

    @classmethod
    def get_user(cls, id: int) -> User:
        query = "SELECT id, pseudonym, password_hash, email, date_added FROM users WHERE id = %s;"
        result = read_single_query(query, (id,))
        return User(**result) if result else None

    @classmethod
    def get_user_by_pseudonym(cls, pseudonym: str) -> User:
        query = "SELECT id, pseudonym, password_hash, email, date_added FROM users WHERE pseudonym = %s;"
        result = read_single_query(query, (pseudonym,))
        return User(**result) if result else None