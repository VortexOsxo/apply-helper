from pytest import fixture

from src.database import write_query
from src.database.handlers import CompanyDataHandler, JobPostingDataHandler


@fixture
def clear_job_posting_tables():
    write_query("TRUNCATE TABLE job_postings, companies RESTART IDENTITY CASCADE;")
    yield


def test_job_posting_creation_returns_job_posting(clear_job_posting_tables):
    company = CompanyDataHandler.create_company("Example Inc.")

    job_posting = JobPostingDataHandler.create_job_posting(
        company.id, "Build useful software", "Engineer", "https://example.com/job", "$100k-$120k"
    )

    assert job_posting.id == 1
    assert job_posting.company_id == company.id
    assert job_posting.description == "Build useful software"
    assert job_posting.role == "Engineer"
    assert job_posting.source_link == "https://example.com/job"
    assert job_posting.salary_range == "$100k-$120k"
    assert job_posting.date_logged is not None


def test_get_job_posting(clear_job_posting_tables):
    company = CompanyDataHandler.create_company("Example Inc.")
    posting_by_creation = JobPostingDataHandler.create_job_posting(
        company.id, "Build useful software", "Engineer", "https://example.com/job"
    )

    posting_by_read = JobPostingDataHandler.get_job_posting(id=1)

    assert posting_by_read == posting_by_creation
    assert posting_by_read.salary_range is None


def test_get_job_postings_preserves_fields(clear_job_posting_tables):
    company = CompanyDataHandler.create_company("Example Inc.")
    posting = JobPostingDataHandler.create_job_posting(
        company.id, "Build useful software", "Engineer", "https://example.com/job", "$100k-$120k"
    )

    assert JobPostingDataHandler.get_job_postings() == [posting]
    assert JobPostingDataHandler.get_job_posting(posting.id) == posting


def test_get_job_posting_not_found(clear_job_posting_tables):
    assert JobPostingDataHandler.get_job_posting(id=1) is None
