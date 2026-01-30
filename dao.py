"""
DAO-Klassen (Data Access Objects) für die Buchverwaltung.
Kapselt alle Datenbankoperationen.
"""
import sqlite3
import bcrypt
from models import Book, User


class BookDao:
    """DAO-Klasse für CRUD-Operationen auf Bücher."""
    
    def __init__(self, db_file: str):
        self.conn = sqlite3.connect(db_file, check_same_thread=False)
        self.cursor = self.conn.cursor()
    
    def create_table(self):
        """Erstellt die books-Tabelle falls nicht vorhanden."""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                book_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER,
                genre TEXT,
                pages INTEGER,
                rating REAL
            )
        ''')
        self.conn.commit()
    
    def add_book(self, book: Book) -> Book:
        """Fügt ein neues Buch hinzu und gibt es mit ID zurück."""
        self.cursor.execute(
            "INSERT INTO books (title, author, year, genre, pages, rating) VALUES (?, ?, ?, ?, ?, ?)",
            (book.title, book.author, book.year, book.genre, book.pages, book.rating)
        )
        self.conn.commit()
        # Da Book frozen ist, erstellen wir ein neues Objekt mit der ID
        return Book(
            self.cursor.lastrowid,
            book.title,
            book.author,
            book.year,
            book.genre,
            book.pages,
            book.rating
        )
    
    def get_book(self, book_id: int) -> Book | None:
        """Holt ein einzelnes Buch anhand der ID."""
        self.cursor.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
        row = self.cursor.fetchone()
        if row:
            return Book(row[0], row[1], row[2], row[3], row[4], row[5], row[6])
        return None
    
    def get_all_books(self) -> list[Book]:
        """Holt alle Bücher aus der Datenbank."""
        self.cursor.execute("SELECT * FROM books")
        rows = self.cursor.fetchall()
        return [Book(row[0], row[1], row[2], row[3], row[4], row[5], row[6]) for row in rows]
    
    def update_book(self, book: Book) -> bool:
        """Aktualisiert ein bestehendes Buch."""
        self.cursor.execute(
            "UPDATE books SET title = ?, author = ?, year = ?, genre = ?, pages = ?, rating = ? WHERE book_id = ?",
            (book.title, book.author, book.year, book.genre, book.pages, book.rating, book.book_id)
        )
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return True
        return False
    
    def delete_book(self, book_id: int) -> bool:
        """Löscht ein Buch anhand der ID."""
        self.cursor.execute("DELETE FROM books WHERE book_id = ?", (book_id,))
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return True
        return False
    
    def close(self):
        """Schliesst die Datenbankverbindung."""
        self.conn.close()


class UserDao:
    """DAO-Klasse für User-Operationen mit Passwort-Hashing."""
    
    def __init__(self, db_file: str):
        self.conn = sqlite3.connect(db_file, check_same_thread=False)
        self.cursor = self.conn.cursor()
    
    def create_table(self):
        """Erstellt die users-Tabelle falls nicht vorhanden."""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                email TEXT,
                password TEXT NOT NULL
            )
        ''')
        self.conn.commit()
    
    def add_user(self, user: User) -> bool:
        """Fügt einen neuen User mit gehashtem Passwort hinzu."""
        hashed_pw = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
        try:
            self.cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (user.username, user.email, hashed_pw)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_user_by_id(self, user_id: int) -> User | None:
        """Holt einen User anhand der ID."""
        self.cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = self.cursor.fetchone()
        if row:
            return User(row[0], row[1], row[2], row[3])
        return None
    
    def get_user_by_username(self, username: str) -> User | None:
        """Holt einen User anhand des Benutzernamens."""
        self.cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = self.cursor.fetchone()
        if row:
            return User(row[0], row[1], row[2], row[3])
        return None
    
    def verify_password(self, username: str, password: str) -> User | None:
        """Überprüft das Passwort und gibt den User zurück wenn korrekt."""
        user = self.get_user_by_username(username)
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password):
            return user
        return None
    
    def close(self):
        """Schliesst die Datenbankverbindung."""
        self.conn.close()
