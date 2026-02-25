from datetime import date
from models import Book, Reader, Loan
from repositories import BookRepository, ReaderRepository, LoanRepository

class LibraryService:
    def __init__(self,
                 book_repo: BookRepository,
                 reader_repo: ReaderRepository,
                 loan_repo: LoanRepository):
        self.book_repo = book_repo
        self.reader_repo = reader_repo
        self.loan_repo = loan_repo

    # --- BOOKS ---

    def create_book(self, title: str, author: str,
                    genre: str, inventory_number: str,
                    total_count: int) -> int:
        # BUG FIX 1: Проверка на отрицательное количество
        if total_count < 0:
            raise ValueError("total_count must be >= 0")
        book = Book(
            id=None,
            title=title.strip(),
            author=author.strip(),
            genre=genre.strip(),
            inventory_number=inventory_number.strip(),
            total_count=total_count,
            available_count=total_count,
            status="available"
        )
        return self.book_repo.add(book)

    def update_book(self, book: Book):
        if book.available_count > book.total_count:
            raise ValueError("available_count cannot be > total_count")
        self.book_repo.update(book)

    def delete_book(self, book_id: int):
        self.book_repo.delete(book_id)

    def search_books(self, title: str, author: str) -> list[Book]:
        return self.book_repo.search(title, author)

    def get_all_books(self) -> list[Book]:
        return self.book_repo.get_all()

    def get_book_by_id(self, book_id: int) -> Book | None:
        return self.book_repo.get_by_id(book_id)

    # --- READERS ---

    def create_reader(self, full_name: str, card_number: str,
                      phone: str, email: str) -> int:
        reader = Reader(
            id=None,
            full_name=full_name.strip(),
            card_number=card_number.strip(),
            phone=phone.strip(),
            email=email.strip(),
            is_blocked=False
        )
        return self.reader_repo.add(reader)

    def update_reader(self, reader: Reader):
        self.reader_repo.update(reader)

    def delete_reader(self, reader_id: int):
        # В будущем можно добавить бизнес-правила:
        # например, запрет удаления при наличии активных выдач.
        self.reader_repo.delete(reader_id)

    def block_reader(self, reader_id: int):
        r = self.reader_repo.get_by_id(reader_id)
        if not r:
            raise ValueError("Reader not found")
        r.is_blocked = True
        self.reader_repo.update(r)

    def unblock_reader(self, reader_id: int):
        r = self.reader_repo.get_by_id(reader_id)
        if not r:
            raise ValueError("Reader not found")
        r.is_blocked = False
        self.reader_repo.update(r)

    def get_all_readers(self) -> list[Reader]:
        return self.reader_repo.get_all()

    def get_reader_by_id(self, reader_id: int) -> Reader | None:
        return self.reader_repo.get_by_id(reader_id)

    # --- LOANS (ISSUE / RETURN) ---

    def issue_book(self, book_id: int, reader_id: int,
                   planned_return_date: date):
        book = self.book_repo.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")
        reader = self.reader_repo.get_by_id(reader_id)
        if not reader:
            raise ValueError("Reader not found")

        # BUG FIX 3: Блокировка читателя
        if reader.is_blocked:
            raise ValueError("Читатель заблокирован")

        # BUG FIX 2: Проверка наличия
        if book.available_count <= 0:
            raise ValueError("Нет доступных экземпляров книги")

        book.available_count -= 1
        self.book_repo.update(book)

        loan = Loan(
            id=None,
            book_id=book.id,
            reader_id=reader.id,
            loan_date=date.today(),
            planned_return_date=planned_return_date,
            actual_return_date=None
        )
        self.loan_repo.add(loan)

    def return_book(self, loan_id: int):
        loan = self.loan_repo.get_by_id(loan_id)
        if not loan:
            raise ValueError("Loan not found")
        if loan.actual_return_date is not None:
            raise ValueError("Книга уже возвращена")

        book = self.book_repo.get_by_id(loan.book_id)
        if not book:
            raise ValueError("Book not found")

        # BUG FIX 4: Инкремент при возврате
        book.available_count += 1
        if book.available_count > book.total_count:
            book.available_count = book.total_count
        self.book_repo.update(book)

        loan.actual_return_date = date.today()
        self.loan_repo.update(loan)

    def get_active_loans(self) -> list[Loan]:
        return self.loan_repo.get_active_loans()

    def get_all_loans(self) -> list[Loan]:
        return self.loan_repo.get_all()

    def get_overdue_loans(self, today: date | None = None) -> list[Loan]:
        return self.loan_repo.get_overdue_loans(today=today)
