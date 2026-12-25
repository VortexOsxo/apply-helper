import argparse
from dotenv import load_dotenv
from os import environ

from src.database import run_sql_file, create_db_pool, close_db_pool


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("env", help="Environment name, e.g. dev or prod")
    args = parser.parse_args()

    load_dotenv(f"config/.env.{args.env}")
    create_db_pool(environ.get("DATABASE_URL"))
    run_sql_file("schema")
    close_db_pool()


if __name__ == "__main__":
    main()