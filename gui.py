import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from services import LibraryService
from models import Book, Reader


def _create_tree_container(parent: ttk.Frame) -> ttk.Frame:
    container = ttk.Frame(parent)
    container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    return container


def _create_tree_with_scrollbars(parent: ttk.Frame, columns: tuple[str, ...]) -> ttk.Treeview:
    container = _create_tree_container(parent)

    tree = ttk.Treeview(container, columns=columns, show="headings")
    vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")

    container.rowconfigure(0, weight=1)
    container.columnconfigure(0, weight=1)

    return tree


def _autofit_tree_columns(tree: ttk.Treeview, rows: list[tuple], padding: int = 18, max_width: int = 380):
    def estimate_px(s: str) -> int:
        # приближённо: 8px на символ + padding
        s = "" if s is None else str(s)
        return min(max_width, max(60, len(s) * 8 + padding))

    cols = tree["columns"]
    for i, col in enumerate(cols):
        header = tree.heading(col, option="text") or col
        best = estimate_px(header)
        for r in rows:
            if i < len(r):
                best = max(best, estimate_px(r[i]))
        tree.column(col, width=best, stretch=False)


class BooksFrame(ttk.Frame):
    def __init__(self, parent, service: LibraryService):
        super().__init__(parent)
        self.service = service

        search_frame = ttk.Frame(self)
        search_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(search_frame, text="Название:").pack(side=tk.LEFT)
        self.search_title_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_title_var, width=20).pack(side=tk.LEFT, padx=5)

        ttk.Label(search_frame, text="Автор:").pack(side=tk.LEFT)
        self.search_author_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_author_var, width=20).pack(side=tk.LEFT, padx=5)

        ttk.Button(search_frame, text="Поиск", command=self.search_books).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Сброс", command=self.load_books).pack(side=tk.LEFT, padx=5)

        columns = ("id", "title", "author", "genre", "inventory_number", "total_count", "available_count", "status")
        self.tree = _create_tree_with_scrollbars(self, columns)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column("id", width=60, stretch=False)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(btn_frame, text="Добавить книгу", command=self.add_book).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Редактировать книгу", command=self.edit_book).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Удалить книгу", command=self.delete_book).pack(side=tk.LEFT, padx=5)

        self.load_books()

    def load_books(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        books = self.service.get_all_books()
        rows: list[tuple] = []
        for b in books:
            row = (b.id, b.title, b.author, b.genre,
                   b.inventory_number, b.total_count,
                   b.available_count, b.status)
            rows.append(row)
            self.tree.insert("", tk.END, values=row)
        _autofit_tree_columns(self.tree, rows)

    def search_books(self):
        title = self.search_title_var.get().strip()
        author = self.search_author_var.get().strip()
        for row in self.tree.get_children():
            self.tree.delete(row)
        books = self.service.search_books(title, author)
        rows: list[tuple] = []
        for b in books:
            row = (b.id, b.title, b.author, b.genre,
                   b.inventory_number, b.total_count,
                   b.available_count, b.status)
            rows.append(row)
            self.tree.insert("", tk.END, values=row)
        _autofit_tree_columns(self.tree, rows)

    def _get_selected_book_id(self) -> int | None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите книгу")
            return None
        item = self.tree.item(selected[0])
        return int(item["values"][0])

    def add_book(self):
        BookDialog(self, self.service)

    def edit_book(self):
        book_id = self._get_selected_book_id()
        if not book_id:
            return
        book = self.service.get_book_by_id(book_id)
        if book:
            BookDialog(self, self.service, book=book)

    def delete_book(self):
        book_id = self._get_selected_book_id()
        if not book_id:
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранную книгу?"):
            self.service.delete_book(book_id)
            self.load_books()


class BookDialog(tk.Toplevel):
    def __init__(self, parent: BooksFrame, service: LibraryService, book: Book | None = None):
        super().__init__(parent)
        self.parent = parent
        self.service = service
        self.book = book
        self.title("Книга")
        self.resizable(False, False)

        ttk.Label(self, text="Название:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(self, text="Автор:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(self, text="Жанр:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(self, text="Инв. номер:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(self, text="Общее кол-во:").grid(row=4, column=0, sticky="w", padx=5, pady=5)

        self.title_var = tk.StringVar(value=book.title if book else "")
        self.author_var = tk.StringVar(value=book.author if book else "")
        self.genre_var = tk.StringVar(value=book.genre if book else "")
        self.inv_var = tk.StringVar(value=book.inventory_number if book else "")
        self.total_var = tk.StringVar(value=str(book.total_count) if book else "")

        ttk.Entry(self, textvariable=self.title_var, width=40).grid(row=0, column=1, padx=5, pady=5)
        ttk.Entry(self, textvariable=self.author_var, width=40).grid(row=1, column=1, padx=5, pady=5)
        ttk.Entry(self, textvariable=self.genre_var, width=40).grid(row=2, column=1, padx=5, pady=5)
        ttk.Entry(self, textvariable=self.inv_var, width=40).grid(row=3, column=1, padx=5, pady=5)
        ttk.Entry(self, textvariable=self.total_var, width=40).grid(row=4, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def save(self):
        try:
            title = self.title_var.get().strip()
            author = self.author_var.get().strip()
            genre = self.genre_var.get().strip()
            inv = self.inv_var.get().strip()
            total = int(self.total_var.get().strip())

            if not title or not author or not inv:
                messagebox.showerror("Ошибка", "Название, автор и инв. номер обязательны")
                return

            if self.book is None:
                self.service.create_book(title, author, genre, inv, total)
            else:
                self.book.title = title
                self.book.author = author
                self.book.genre = genre
                self.book.inventory_number = inv
                if total < self.book.total_count and self.book.available_count > total:
                    messagebox.showerror("Ошибка", "Нельзя уменьшить общее кол-во ниже выданного")
                    return
                self.book.total_count = total
                if self.book.available_count > self.book.total_count:
                    self.book.available_count = self.book.total_count
                self.service.update_book(self.book)

            self.parent.load_books()
            self.destroy()
        except ValueError as e:
            # в т.ч. дубликат инв. номера
            messagebox.showwarning("Внимание", str(e))


class ReadersFrame(ttk.Frame):
    def __init__(self, parent, service: LibraryService):
        super().__init__(parent)
        self.service = service

        columns = ("id", "full_name", "card_number", "phone", "email", "is_blocked")
        self.tree = _create_tree_with_scrollbars(self, columns)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column("id", width=60, stretch=False)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Добавить", command=self.add_reader).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Редактировать", command=self.edit_reader).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Удалить", command=self.delete_reader).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Блокировать", command=self.block_reader).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Разблокировать", command=self.unblock_reader).pack(side=tk.LEFT, padx=5)
        self.load_readers()

    def load_readers(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        readers = self.service.get_all_readers()
        rows: list[tuple] = []
        for r in readers:
            row = (r.id, r.full_name, r.card_number,
                   r.phone, r.email,
                   "Да" if r.is_blocked else "Нет")
            rows.append(row)
            self.tree.insert("", tk.END, values=row)
        _autofit_tree_columns(self.tree, rows)

    def _get_selected_reader_id(self) -> int | None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите читателя")
            return None
        item = self.tree.item(selected[0])
        return int(item["values"][0])

    def add_reader(self):
        ReaderDialog(self, self.service)

    def edit_reader(self):
        reader_id = self._get_selected_reader_id()
        if not reader_id:
            return
        reader = self.service.get_reader_by_id(reader_id)
        if reader:
            ReaderDialog(self, self.service, reader=reader)

    def delete_reader(self):
        reader_id = self._get_selected_reader_id()
        if not reader_id:
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранного читателя?"):
            try:
                self.service.delete_reader(reader_id)
                self.load_readers()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def block_reader(self):
        reader_id = self._get_selected_reader_id()
        if reader_id:
            self.service.block_reader(reader_id)
            self.load_readers()

    def unblock_reader(self):
        reader_id = self._get_selected_reader_id()
        if reader_id:
            self.service.unblock_reader(reader_id)
            self.load_readers()


class ReaderDialog(tk.Toplevel):
    def __init__(self, parent: ReadersFrame, service: LibraryService, reader: Reader | None = None):
        super().__init__(parent)
        self.parent = parent
        self.service = service
        self.reader = reader
        self.title("Читатель")
        self.resizable(False, False)

        ttk.Label(self, text="ФИО:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(self, text="№ билета:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(self, text="Телефон:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        ttk.Label(self, text="Email:").grid(row=3, column=0, sticky="w", padx=5, pady=5)

        self.name_var = tk.StringVar(value=reader.full_name if reader else "")
        self.card_var = tk.StringVar(value=reader.card_number if reader else "")
        self.phone_var = tk.StringVar(value=reader.phone if reader else "")
        self.email_var = tk.StringVar(value=reader.email if reader else "")

        ttk.Entry(self, textvariable=self.name_var, width=40).grid(row=0, column=1, padx=5, pady=5)
        ttk.Entry(self, textvariable=self.card_var, width=40).grid(row=1, column=1, padx=5, pady=5)
        ttk.Entry(self, textvariable=self.phone_var, width=40).grid(row=2, column=1, padx=5, pady=5)
        ttk.Entry(self, textvariable=self.email_var, width=40).grid(row=3, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def save(self):
        try:
            name = self.name_var.get().strip()
            card = self.card_var.get().strip()
            phone = self.phone_var.get().strip()
            email = self.email_var.get().strip()
            if not name or not card:
                messagebox.showerror("Ошибка", "ФИО и № билета обязательны")
                return
            if self.reader is None:
                self.service.create_reader(name, card, phone, email)
            else:
                self.reader.full_name = name
                self.reader.card_number = card
                self.reader.phone = phone
                self.reader.email = email
                self.service.update_reader(self.reader)
            self.parent.load_readers()
            self.destroy()
        except ValueError as e:
            # в т.ч. дубликат номера билета
            messagebox.showwarning("Внимание", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


class LoansFrame(ttk.Frame):
    def __init__(self, parent, service: LibraryService):
        super().__init__(parent)
        self.service = service

        columns = ("id", "book_id", "reader_id", "loan_date", "planned_return_date")
        self.tree = _create_tree_with_scrollbars(self, columns)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column("id", width=60, stretch=False)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Оформить выдачу", command=self.issue_book).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Оформить возврат", command=self.return_book).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Обновить", command=self.load_loans).pack(side=tk.LEFT, padx=5)

        self.load_loans()

    def load_loans(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        loans = self.service.get_active_loans()
        rows: list[tuple] = []
        for l in loans:
            row = (l.id, l.book_id, l.reader_id,
                   l.loan_date.isoformat(),
                   l.planned_return_date.isoformat())
            rows.append(row)
            self.tree.insert("", tk.END, values=row)
        _autofit_tree_columns(self.tree, rows)

    def _get_selected_loan_id(self) -> int | None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись о выдаче")
            return None
        return int(self.tree.item(selected[0])["values"][0])

    def issue_book(self):
        IssueDialog(self, self.service)

    def return_book(self):
        loan_id = self._get_selected_loan_id()
        if not loan_id:
            return
        try:
            self.service.return_book(loan_id)
            messagebox.showinfo("Успех", "Книга возвращена")
            self.load_loans()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


class IssueDialog(tk.Toplevel):
    def __init__(self, parent: LoansFrame, service: LibraryService):
        super().__init__(parent)
        self.parent = parent
        self.service = service
        self.title("Оформление выдачи")
        self.resizable(False, False)

        ttk.Label(self, text="Читатель (id - ФИО):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.reader_var = tk.StringVar()
        self.reader_combo = ttk.Combobox(self, textvariable=self.reader_var, width=40, state="readonly")
        self.reader_items = self.service.get_all_readers()
        self.reader_combo["values"] = [f"{r.id} - {r.full_name}" for r in self.reader_items]
        self.reader_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Книга (id - Название):").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.book_var = tk.StringVar()
        self.book_combo = ttk.Combobox(self, textvariable=self.book_var, width=40, state="readonly")
        self.book_items = [b for b in self.service.get_all_books() if b.available_count > 0 and b.status == "available"]
        self.book_combo["values"] = [f"{b.id} - {b.title}" for b in self.book_items]
        self.book_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self, text="Дата возврата (YYYY-MM-DD):").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.date_var = tk.StringVar(value=(date.today().fromordinal(date.today().toordinal() + 14)).isoformat())
        ttk.Entry(self, textvariable=self.date_var, width=20).grid(row=2, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Выдать", command=self.issue).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def issue(self):
        try:
            reader_idx, book_idx = self.reader_combo.current(), self.book_combo.current()
            if reader_idx == -1 or book_idx == -1:
                messagebox.showerror("Ошибка", "Выберите читателя и книгу")
                return
            self.service.issue_book(
                self.book_items[book_idx].id,
                self.reader_items[reader_idx].id,
                date.fromisoformat(self.date_var.get().strip())
            )
            messagebox.showinfo("Успех", "Выдача оформлена")
            self.parent.load_loans()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


class ReportsFrame(ttk.Frame):
    def __init__(self, parent, service: LibraryService):
        super().__init__(parent)
        self.service = service

        columns = ("loan_id", "book_title", "reader_name", "loan_date", "planned_return_date")
        self.tree = _create_tree_with_scrollbars(self, columns)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column("loan_id", width=80, stretch=False)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Книги на руках", command=self.show_active_loans).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Просроченные книги", command=self.show_overdue).pack(side=tk.LEFT, padx=5)

    def _clear_tree(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

    def _fill_tree(self, loans):
        self._clear_tree()
        rows: list[tuple] = []
        for l in loans:
            book = self.service.get_book_by_id(l.book_id)
            reader = self.service.get_reader_by_id(l.reader_id)
            row = (
                l.id,
                book.title if book else f"#{l.book_id}",
                reader.full_name if reader else f"#{l.reader_id}",
                l.loan_date.isoformat(),
                l.planned_return_date.isoformat()
            )
            rows.append(row)
            self.tree.insert("", tk.END, values=row)
        _autofit_tree_columns(self.tree, rows)

    def show_active_loans(self):
        self._fill_tree(self.service.get_active_loans())

    def show_overdue(self):
        self._fill_tree(self.service.get_overdue_loans())


class LibraryApp(tk.Tk):
    def __init__(self, service: LibraryService):
        super().__init__()
        self.title("Library Manager")
        self.geometry("900x600")
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        self.notebook.add(BooksFrame(self.notebook, service), text="Книги")
        self.notebook.add(ReadersFrame(self.notebook, service), text="Читатели")
        self.notebook.add(LoansFrame(self.notebook, service), text="Выдача / Возврат")
        self.notebook.add(ReportsFrame(self.notebook, service), text="Отчёты")
