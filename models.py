"""
Datenmodelle für die Buchverwaltung.
Verwendet dataclasses für klare Datenstrukturen.
"""
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Book:
    """
    Immutable Book-Datenklasse.
    frozen=True macht die Instanz unveränderlich (immutable value - A1F).
    """
    book_id: Optional[int]
    title: str
    author: str
    year: int
    genre: str
    pages: int
    rating: float  # 1.0 - 5.0


@dataclass
class User:
    """User-Datenklasse für Authentifizierung."""
    id: Optional[int]
    username: str
    email: str
    password: str
    
    def get_id(self):
        return str(self.id)
    
    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_active(self):
        return True
    
    @property
    def is_anonymous(self):
        return False
