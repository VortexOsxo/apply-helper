from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class Company:
    id: int
    name: str

    def to_dict(self):
        return {"id": self.id, "name": self.name}
