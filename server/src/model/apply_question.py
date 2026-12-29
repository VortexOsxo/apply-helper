from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True, frozen=True)
class ApplyQuestion:
    id: int
    user_id: int
    statement: str
    answer: str
    date_answered: datetime

    def to_dict(self):
        return {
            "id": self.id,
            "statement": self.statement,
            "answer": self.answer,
            "date_answered": self.date_answered.isoformat(),
        }
