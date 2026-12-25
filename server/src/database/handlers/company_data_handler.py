from src.model.company import Company

from ..database import get_db_access, read_many_query, read_single_query


class CompanyDataHandler:
    @classmethod
    def create_company(cls, name: str) -> Company:
        with get_db_access() as conn:
            cur = conn.cursor()
            query = "INSERT INTO companies (name) VALUES (%s) RETURNING id;"
            cur.execute(query, (name,))
            (company_id,) = cur.fetchone()

            return Company(company_id, name)

    @classmethod
    def get_company(cls, id: int) -> Company | None:
        query = "SELECT id, name FROM companies WHERE id = %s;"
        result = read_single_query(query, (id,))
        return Company(**result) if result else None


    @classmethod
    def create_company_if_not_exists(cls, name: str) -> Company:
        with get_db_access() as conn:
            cur = conn.cursor()
            # Serialize concurrent requests for the same name until the transaction ends.
            cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0));", (name,))
            cur.execute("SELECT id FROM companies WHERE name = %s;", (name,),)
            result = cur.fetchone()
            if result is None:
                cur.execute("INSERT INTO companies (name) VALUES (%s) RETURNING id;", (name,))
                result = cur.fetchone()
            return Company(result[0], name)


    @classmethod
    def get_companies(cls) -> list[Company]:
        results = read_many_query("SELECT id, name FROM companies ORDER BY id;")
        return [Company(**result) for result in results]
