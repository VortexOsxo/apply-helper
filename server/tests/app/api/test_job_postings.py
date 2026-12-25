from uuid import uuid4

import pytest

from src.app.inputs import InputError
from src.database import write_query
from src.database.handlers import CompanyDataHandler, JobPostingDataHandler


@pytest.fixture()
def clear_company_and_posting_tables():
    write_query("TRUNCATE TABLE job_postings, companies RESTART IDENTITY CASCADE;")
    yield
    write_query("TRUNCATE TABLE job_postings, companies RESTART IDENTITY CASCADE;")


def test_get_companies_lists_created_company(client, clear_company_and_posting_tables):
    company = CompanyDataHandler.create_company("Example Inc.")

    response = client.get("/companies")

    assert response.status_code == 200
    assert response.get_json() == [{"id": company.id, "name": "Example Inc."}]


def test_get_companies_empty(client, clear_company_and_posting_tables):
    response = client.get("/companies")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_job_postings_lists_created_posting(client, clear_company_and_posting_tables):
    company = CompanyDataHandler.create_company("Example Inc.")
    posting = JobPostingDataHandler.create_job_posting(
        company.id, "Build useful software", "Engineer", "https://example.com/job", "$100k-$120k"
    )

    response = client.get("/job-postings")

    assert response.status_code == 200
    assert response.get_json() == [
        {
            "id": posting.id,
            "company_id": company.id,
            "description": "Build useful software",
            "role": "Engineer",
            "source_link": "https://example.com/job",
            "salary_range": "$100k-$120k",
            "date_logged": posting.date_logged.isoformat(),
        }
    ]


def test_get_job_postings_empty(client, clear_company_and_posting_tables):
    response = client.get("/job-postings")

    assert response.status_code == 200
    assert response.get_json() == []


@pytest.mark.parametrize(
    ("payload", "field", "error"),
    [
        ({"description": "Job"}, "company_name", InputError.RequiredField),
        ({"company_name": " ", "description": "Job"}, "company_name", InputError.RequiredField),
        ({"company_name": 123, "description": "Job"}, "company_name", InputError.InvalidType),
        ({"company_name": "Example"}, "description", InputError.RequiredField),
        ({"company_name": "Example", "description": 123}, "description", InputError.InvalidType),
        ({"company_name": "Example", "description": "Job"}, "role", InputError.RequiredField),
        ({"company_name": "Example", "description": "Job", "role": " "}, "role", InputError.RequiredField),
        ({"company_name": "Example", "description": "Job", "role": 123}, "role", InputError.InvalidType),
        ({"company_name": "Example", "description": "Job", "role": "Engineer"}, "source_link", InputError.RequiredField),
        ({"company_name": "Example", "description": "Job", "role": "Engineer", "source_link": None}, "source_link", InputError.RequiredField),
        ({"company_name": "Example", "description": "Job", "role": "Engineer", "source_link": " "}, "source_link", InputError.RequiredField),
        ({"company_name": "Example", "description": "Job", "role": "Engineer", "source_link": 123}, "source_link", InputError.InvalidType),
        ({"company_name": "Example", "description": "Job", "role": "Engineer", "salary_range": 123}, "salary_range", InputError.InvalidType),
    ],
)
def test_create_posting_rejects_invalid_input(
    client, clear_company_and_posting_tables, payload, field, error
):
    response = client.post("/job-postings", json=payload)

    assert response.status_code == 400
    assert response.get_json()[field] == error.value


@pytest.mark.parametrize("salary_range", ["$100k-$120k", None])
def test_create_posting(client, clear_company_and_posting_tables, salary_range):
    name = f"Company {uuid4()}"

    response = client.post(
        "/job-postings",
        json={"company_name": name, "description": "Build useful software",
              "role": "Engineer", "source_link": "https://example.com/job",
              "salary_range": salary_range},
    )

    assert response.status_code == 201
    posting = response.get_json()
    assert posting["role"] == "Engineer"
    assert posting["source_link"] == "https://example.com/job"
    assert posting["salary_range"] == salary_range
    assert JobPostingDataHandler.get_job_posting(posting["id"]).to_dict() == posting
    assert client.get(f"/job-postings/{posting['id']}").get_json() == posting


def test_create_posting_without_salary_range(client, clear_company_and_posting_tables):
    response = client.post(
        "/job-postings",
        json={"company_name": "Example", "description": "Job", "role": "Engineer",
              "source_link": "https://example.com/job"},
    )

    assert response.status_code == 201
    assert response.get_json()["salary_range"] is None
