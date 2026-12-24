import dotenv
import os
from pytest import fixture

from src.database import create_db_pool, close_db_pool, run_sql_file

dotenv.load_dotenv("config/.env.test")


@fixture(scope="session", autouse=True)
def database():
    create_db_pool(os.environ.get("DATABASE_URL"))
    run_sql_file("schema")
    yield
    close_db_pool()
