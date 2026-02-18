from dataclasses import dataclass
from datetime import date

@dataclass
class Book:
    id: int | None
    title: str
    author: str
    genre: str
    inventory_number: str
    total_count: int
    available_count: int
    status: str  # 'available', 'lost', 'written_off'

@dataclass
class Reader:
    id: int | None
    full_name: str
    card_number: str
    phone: str
    email: str
    is_blocked: bool

@dataclass
class Loan:
    id: int | None
    book_id: int
    reader_id: int
    loan_date: date
    planned_return_date: date
    actual_return_date: date | None
