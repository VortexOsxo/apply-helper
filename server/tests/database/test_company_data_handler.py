from concurrent.futures import ThreadPoolExecutor

from pytest import fixture

from src.database import write_query
from src.database.handlers import CompanyDataHandler


@fixture
def clear_company_table():
    write_query("TRUNCATE TABLE companies RESTART IDENTITY CASCADE;")
    yield


def test_company_creation_returns_company(clear_company_table):
    company = CompanyDataHandler.create_company("Example Inc.")

    assert company.id == 1
    assert company.name == "Example Inc."


def test_get_company(clear_company_table):
    company_by_creation = CompanyDataHandler.create_company("Example Inc.")

    company_by_read = CompanyDataHandler.get_company(id=1)

    assert company_by_read == company_by_creation


def test_get_company_not_found(clear_company_table):
    assert CompanyDataHandler.get_company(id=1) is None


def test_create_company_if_not_exists_creates_and_reuses_company(clear_company_table):
    company = CompanyDataHandler.create_company_if_not_exists("Example Inc.")
    existing = CompanyDataHandler.create_company_if_not_exists("Example Inc.")

    assert company.name == "Example Inc."
    assert company.id == 1
    assert existing == company
    assert CompanyDataHandler.get_companies() == [company]


def test_create_company_if_not_exists_reuses_preexisting_company(clear_company_table):
    company = CompanyDataHandler.create_company("Example Inc.")

    assert CompanyDataHandler.create_company_if_not_exists("Example Inc.") == company


def test_create_company_if_not_exists_concurrently(clear_company_table):
    with ThreadPoolExecutor(max_workers=4) as executor:
        companies = list(executor.map(
            CompanyDataHandler.create_company_if_not_exists, ["Example Inc."] * 4
        ))

    assert all(company == companies[0] for company in companies)
    assert CompanyDataHandler.get_companies() == [companies[0]]
