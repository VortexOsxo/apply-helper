from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True, frozen=True)
class User:
    id: int
    pseudonym: str
    password_hash: str
    email: str
    date_added: datetime

    def to_dict(self):
        return {"id": self.id, "pseudonym": self.pseudonym, "email": self.email}
