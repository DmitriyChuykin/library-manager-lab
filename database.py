import sqlite3

DB_FILE = "library.db"

class Database:
    def __init__(self, db_file: str = DB_FILE):
        self.db_file = db_file
        self._init_db()

    def get_conn(self):
        return sqlite3.connect(self.db_file)

    def _init_db(self):
        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            genre TEXT,
            inventory_number TEXT NOT NULL UNIQUE,
            total_count INTEGER NOT NULL,
            available_count INTEGER NOT NULL,
            status TEXT NOT NULL
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS readers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            card_number TEXT NOT NULL UNIQUE,
            phone TEXT,
            email TEXT,
            is_blocked INTEGER NOT NULL
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            reader_id INTEGER NOT NULL,
            loan_date TEXT NOT NULL,
            planned_return_date TEXT NOT NULL,
            actual_return_date TEXT,
            FOREIGN KEY(book_id) REFERENCES books(id),
            FOREIGN KEY(reader_id) REFERENCES readers(id)
        )
        """)
        conn.commit()
        conn.close()
