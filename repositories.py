import sqlite3
from datetime import date
from database import Database
from models import Book, Reader, Loan


class BookRepository:
    def __init__(self, db: Database):
        self.db = db

    def add(self, book: Book) -> int:
        conn = self.db.get_conn()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO books(title, author, genre, inventory_number,
                                  total_count, available_count, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (book.title, book.author, book.genre, book.inventory_number,
                  book.total_count, book.available_count, book.status))
            conn.commit()
            return cur.lastrowid
        except sqlite3.IntegrityError as e:
            msg = str(e)
            if "books.inventory_number" in msg:
                raise ValueError("Книга с таким инвентарным номером уже существует")
            raise
        finally:
            conn.close()

    def update(self, book: Book):
        if book.id is None:
            raise ValueError("Book.id is None")
        conn = self.db.get_conn()
        cur = conn.cursor()
        try:
            cur.execute("""
                UPDATE books
                SET title=?, author=?, genre=?, inventory_number=?,
                    total_count=?, available_count=?, status=?
                WHERE id=?
            """, (book.title, book.author, book.genre, book.inventory_number,
                  book.total_count, book.available_count, book.status, book.id))
            conn.commit()
        except sqlite3.IntegrityError as e:
            msg = str(e)
            if "books.inventory_number" in msg:
                raise ValueError("Книга с таким инвентарным номером уже существует")
            raise
        finally:
            conn.close()

    def delete(self, book_id: int):
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM books WHERE id=?", (book_id,))
        conn.commit()
        conn.close()

    def get_all(self) -> list[Book]:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT id, title, author, genre, inventory_number, "
                    "total_count, available_count, status FROM books")
        rows = cur.fetchall()
        conn.close()
        return [Book(*row) for row in rows]

    def get_by_id(self, book_id: int) -> Book | None:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT id, title, author, genre, inventory_number, "
                    "total_count, available_count, status FROM books WHERE id=?",
                    (book_id,))
        row = cur.fetchone()
        conn.close()
        return Book(*row) if row else None

    def search(self, title: str = "", author: str = "") -> list[Book]:
        # Фильтрация на уровне Python для корректной работы с кириллицей в SQLite
        all_books = self.get_all()
        result = []
        for b in all_books:
            match_title = True
            match_author = True
            if title:
                if title.lower() not in b.title.lower():
                    match_title = False
            if author:
                if author.lower() not in b.author.lower():
                    match_author = False

            if match_title and match_author:
                result.append(b)
        return result


class ReaderRepository:
    def __init__(self, db: Database):
        self.db = db

    def add(self, reader: Reader) -> int:
        conn = self.db.get_conn()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO readers(full_name, card_number, phone, email, is_blocked)
                VALUES (?, ?, ?, ?, ?)
            """, (reader.full_name, reader.card_number, reader.phone,
                  reader.email, int(reader.is_blocked)))
            conn.commit()
            return cur.lastrowid
        except sqlite3.IntegrityError as e:
            msg = str(e)
            if "readers.card_number" in msg:
                raise ValueError("Читатель с таким номером билета уже существует")
            raise
        finally:
            conn.close()

    def update(self, reader: Reader):
        if reader.id is None:
            raise ValueError("Reader.id is None")
        conn = self.db.get_conn()
        cur = conn.cursor()
        try:
            cur.execute("""
                UPDATE readers
                SET full_name=?, card_number=?, phone=?, email=?, is_blocked=?
                WHERE id=?
            """, (reader.full_name, reader.card_number, reader.phone,
                  reader.email, int(reader.is_blocked), reader.id))
            conn.commit()
        except sqlite3.IntegrityError as e:
            msg = str(e)
            if "readers.card_number" in msg:
                raise ValueError("Читатель с таким номером билета уже существует")
            raise
        finally:
            conn.close()

    def delete(self, reader_id: int):
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM readers WHERE id=?", (reader_id,))
        conn.commit()
        conn.close()

    def get_all(self) -> list[Reader]:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT id, full_name, card_number, phone, email, is_blocked FROM readers")
        rows = cur.fetchall()
        conn.close()
        return [
            Reader(id=row[0], full_name=row[1], card_number=row[2],
                   phone=row[3], email=row[4], is_blocked=bool(row[5]))
            for row in rows
        ]

    def get_by_id(self, reader_id: int) -> Reader | None:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT id, full_name, card_number, phone, email, is_blocked FROM readers WHERE id=?",
                    (reader_id,))
        row = cur.fetchone()
        conn.close()
        if row:
            return Reader(id=row[0], full_name=row[1], card_number=row[2],
                          phone=row[3], email=row[4], is_blocked=bool(row[5]))
        return None


class LoanRepository:
    def __init__(self, db: Database):
        self.db = db

    def add(self, loan: Loan) -> int:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO loans(book_id, reader_id, loan_date,
                              planned_return_date, actual_return_date)
            VALUES (?, ?, ?, ?, ?)
        """, (loan.book_id, loan.reader_id,
              loan.loan_date.isoformat(),
              loan.planned_return_date.isoformat(),
              loan.actual_return_date.isoformat() if loan.actual_return_date else None))
        conn.commit()
        loan_id = cur.lastrowid
        conn.close()
        return loan_id

    def update(self, loan: Loan):
        if loan.id is None:
            raise ValueError("Loan.id is None")
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("""
            UPDATE loans
            SET book_id=?, reader_id=?, loan_date=?, planned_return_date=?,
                actual_return_date=?
            WHERE id=?
        """, (loan.book_id, loan.reader_id,
              loan.loan_date.isoformat(),
              loan.planned_return_date.isoformat(),
              loan.actual_return_date.isoformat() if loan.actual_return_date else None,
              loan.id))
        conn.commit()
        conn.close()

    def get_active_loans(self) -> list[Loan]:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, book_id, reader_id, loan_date,
                   planned_return_date, actual_return_date
            FROM loans
            WHERE actual_return_date IS NULL
        """)
        rows = cur.fetchall()
        conn.close()
        return [
            Loan(
                id=row[0],
                book_id=row[1],
                reader_id=row[2],
                loan_date=date.fromisoformat(row[3]),
                planned_return_date=date.fromisoformat(row[4]),
                actual_return_date=None
            )
            for row in rows
        ]

    def get_all(self) -> list[Loan]:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, book_id, reader_id, loan_date,
                   planned_return_date, actual_return_date
            FROM loans
        """)
        rows = cur.fetchall()
        conn.close()
        res: list[Loan] = []
        for row in rows:
            actual = date.fromisoformat(row[5]) if row[5] else None
            res.append(
                Loan(
                    id=row[0],
                    book_id=row[1],
                    reader_id=row[2],
                    loan_date=date.fromisoformat(row[3]),
                    planned_return_date=date.fromisoformat(row[4]),
                    actual_return_date=actual
                )
            )
        return res

    def get_overdue_loans(self, today: date | None = None) -> list[Loan]:
        if today is None:
            today = date.today()
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, book_id, reader_id, loan_date,
                   planned_return_date, actual_return_date
            FROM loans
            WHERE actual_return_date IS NULL
              AND date(planned_return_date) < date(?)
        """, (today.isoformat(),))
        rows = cur.fetchall()
        conn.close()
        res: list[Loan] = []
        for row in rows:
            res.append(
                Loan(
                    id=row[0],
                    book_id=row[1],
                    reader_id=row[2],
                    loan_date=date.fromisoformat(row[3]),
                    planned_return_date=date.fromisoformat(row[4]),
                    actual_return_date=None
                )
            )
        return res

    def get_by_id(self, loan_id: int) -> Loan | None:
        conn = self.db.get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, book_id, reader_id, loan_date,
                   planned_return_date, actual_return_date
            FROM loans
            WHERE id=?
        """, (loan_id,))
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        actual = date.fromisoformat(row[5]) if row[5] else None
        return Loan(
            id=row[0],
            book_id=row[1],
            reader_id=row[2],
            loan_date=date.fromisoformat(row[3]),
            planned_return_date=date.fromisoformat(row[4]),
            actual_return_date=actual
        )
