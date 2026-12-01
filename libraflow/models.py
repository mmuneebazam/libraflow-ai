from dataclasses import dataclass, asdict
from typing import List, Dict, Any


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    year: int
    raw_description: str
    copies_available: int


@dataclass
class CatalogEntry:
    book: Book
    genre: str
    sub_genres: List[str]
    reading_level: str
    dewey_hint: str
    ai_summary: str


@dataclass
class LoanRecord:
    loan_id: str
    patron_name: str
    patron_email: str
    book_title: str
    due_date: str
    days_overdue: int
    past_genres: List[str]


@dataclass
class OverdueNotice:
    loan: LoanRecord
    fine_amount: float
    severity: str  # Gentle, Urgent, Hold
    email_subject: str
    email_body: str


@dataclass
class PatronRecommendation:
    patron_name: str
    patron_email: str
    recommended_titles: List[str]
    reasoning: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
