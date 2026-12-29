import argparse
from pathlib import Path

from dotenv import dotenv_values
from werkzeug.security import generate_password_hash

from src.database import close_db_pool, create_db_pool
from src.database.database import get_db_access


MOCK_USER = "bobby"
MOCK_PASSWORD = "Password1234!"
MOCK_EMAIL = "bobby@example.com"

COMPANIES = (
    ("Northstar Analytics", "Data Analyst", "Analyze product metrics and build dashboards.",
     "https://example.com/jobs/data-analyst", "$75,000-$95,000"),
    ("Maple Grove Software", "Software Engineer", "Build and maintain web applications.",
     "https://example.com/jobs/software-engineer", "$100,000-$130,000"),
    ("Bright Harbor Design", "Product Designer", "Design accessible user experiences.",
     "https://example.com/jobs/product-designer", None),
)

QUESTIONS = (
    ("Tell us about yourself.", "I enjoy solving problems and working with collaborative teams."),
    ("Why are you interested in this role?", "I would like to apply my skills while learning from the team."),
    ("Describe a challenge you overcame.", "I broke a complex project into smaller milestones and delivered it on time."),
)


def seed_database() -> bool:
    with get_db_access() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (pseudonym, password_hash, email) VALUES (%s, %s, %s) "
                "ON CONFLICT (pseudonym) DO NOTHING RETURNING id;",
                (MOCK_USER, generate_password_hash(MOCK_PASSWORD), MOCK_EMAIL),
            )
            result = cur.fetchone()
            if result is None:
                return False
            user_id = result[0]

            for name, role, description, source_link, salary_range in COMPANIES:
                cur.execute("INSERT INTO companies (name) VALUES (%s) RETURNING id;", (name,))
                company_id = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO job_postings (company_id, description, role, source_link, salary_range) "
                    "VALUES (%s, %s, %s, %s, %s);",
                    (company_id, description, role, source_link, salary_range),
                )

            for statement, answer in QUESTIONS:
                cur.execute(
                    "INSERT INTO apply_questions (user_id, statement, answer) VALUES (%s, %s, %s);",
                    (user_id, statement, answer),
                )
    return True


def main():
    parser = argparse.ArgumentParser(description="Add mock data to a development or test database.")
    parser.add_argument("env", choices=("dev", "test"), help="Configuration environment")
    args = parser.parse_args()

    config_path = Path("config") / f".env.{args.env}"
    if not config_path.is_file():
        parser.error(f"Configuration file not found: {config_path}")
    database_url = dotenv_values(config_path).get("DATABASE_URL")
    if not database_url:
        parser.error(f"DATABASE_URL is missing from {config_path}")

    create_db_pool(database_url)
    try:
        if seed_database():
            print(f"Mock data added. Login: {MOCK_USER} / {MOCK_PASSWORD}")
        else:
            print(f"Mock data skipped: user {MOCK_USER!r} already exists.")
    finally:
        close_db_pool()


if __name__ == "__main__":
    main()