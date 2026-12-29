import dotenv
import os
from pytest import fixture

from src.app import create_app
from src.database import create_db_pool, close_db_pool, run_sql_file, write_query

dotenv.load_dotenv("config/.env.test")


@fixture(scope="session")
def app():
    app = create_app("testing")

    with app.app_context():
        yield app


@fixture(scope="session", autouse=True)
def database():
    create_db_pool(os.environ.get("DATABASE_URL"))
    run_sql_file("schema")
    write_query("TRUNCATE TABLE apply_questions, users RESTART IDENTITY CASCADE;")
    yield
    close_db_pool()
