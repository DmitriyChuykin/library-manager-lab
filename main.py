from database import Database
from repositories import BookRepository, ReaderRepository, LoanRepository
from services import LibraryService
from gui import LibraryApp

DB_FILE = "library.db"


def main():
    # 1. Инициализация инфраструктуры (БД)
    db = Database(DB_FILE)

    # 2. Инициализация репозиториев
    book_repo = BookRepository(db)
    reader_repo = ReaderRepository(db)
    loan_repo = LoanRepository(db)

    # 3. Инициализация сервисного слоя (Бизнес-логика)
    service = LibraryService(book_repo, reader_repo, loan_repo)

    # 4. Запуск GUI (Presentation Layer)
    app = LibraryApp(service)
    app.mainloop()


if __name__ == "__main__":
    main()
