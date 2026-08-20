import hashlib
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Assignment:
    title: str
    course: str
    due_date: date

    @property
    def id(self) -> str:
        raw = f"{self.title}|{self.course}|{self.due_date.isoformat()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]
