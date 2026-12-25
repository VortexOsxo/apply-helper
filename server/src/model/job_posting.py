from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True, frozen=True)
class JobPosting:
    id: int
    company_id: int
    description: str
    role: str
    source_link: str
    salary_range: str | None
    date_logged: datetime

    def to_dict(self):
        return {
            "id": self.id,
            "company_id": self.company_id,
            "description": self.description,
            "role": self.role,
            "source_link": self.source_link,
            "salary_range": self.salary_range,
            "date_logged": self.date_logged.isoformat()
        }
