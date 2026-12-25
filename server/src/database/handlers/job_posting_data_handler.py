from src.model.job_posting import JobPosting

from ..database import get_db_access, read_many_query, read_single_query


class JobPostingDataHandler:
    @classmethod
    def create_job_posting(cls, company_id, description, role, source_link, salary_range = None) -> JobPosting:
        with get_db_access() as conn:
            cur = conn.cursor()
            query = (
                "INSERT INTO job_postings (company_id, description, role, source_link, salary_range) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id, date_logged;"
            )
            cur.execute(query, (company_id, description, role, source_link, salary_range))
            posting_id, date_logged = cur.fetchone()
            return JobPosting(posting_id, company_id, description, role, source_link, salary_range, date_logged)

    @classmethod
    def get_job_posting(cls, id: int) -> JobPosting | None:
        query = (
            "SELECT id, company_id, description, role, source_link, salary_range, date_logged "
            "FROM job_postings WHERE id = %s;"
        )
        result = read_single_query(query, (id,))
        return JobPosting(**result) if result else None

    @classmethod
    def get_job_postings(cls) -> list[JobPosting]:
        query = (
            "SELECT id, company_id, description, role, source_link, salary_range, date_logged "
            "FROM job_postings ORDER BY id;"
        )
        return [JobPosting(**result) for result in read_many_query(query)]
