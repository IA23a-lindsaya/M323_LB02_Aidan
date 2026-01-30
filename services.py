"""
Services-Modul mit funktionalen Programmierkonzepten.

Dieses Modul demonstriert:
- Pure Functions (A1G)
- Immutable Values (A1F)
- Higher-Order Functions (B2F)
- Closures (B2E)
- Lambda-Ausdrücke (B3G, B3F, B3E)
- Map, Filter, Reduce (B4G, B4F, B4E)
- Rekursion (B1E)
- Algorithmen in funktionale Teilstücke (B1F)
"""
from functools import reduce
from models import Book
from typing import Callable


# ============================================================
# PURE FUNCTIONS (A1G) - Deterministische Funktionen ohne Seiteneffekte
# ============================================================

def calculate_average_rating(books: list[Book]) -> float:
    """
    Pure Function: Berechnet die Durchschnittsbewertung.
    - Deterministische Ausgabe basierend nur auf Eingabe
    - Keine Seiteneffekte
    """
    if not books:
        return 0.0
    total = sum(book.rating for book in books)
    return round(total / len(books), 2)


def calculate_total_pages(books: list[Book]) -> int:
    """
    Pure Function: Berechnet die Gesamtseitenzahl.
    """
    return sum(book.pages for book in books)


def create_updated_book(book: Book, **updates) -> Book:
    """
    Pure Function: Erstellt ein neues Book-Objekt mit Änderungen.
    Da Book frozen ist, wird ein neues Objekt zurückgegeben (immutable - A1F).
    """
    return Book(
        book_id=updates.get('book_id', book.book_id),
        title=updates.get('title', book.title),
        author=updates.get('author', book.author),
        year=updates.get('year', book.year),
        genre=updates.get('genre', book.genre),
        pages=updates.get('pages', book.pages),
        rating=updates.get('rating', book.rating)
    )


# ============================================================
# HIGHER-ORDER FUNCTIONS (B2F, B2G) - Funktionen als Argumente/Rückgabewerte
# ============================================================

def apply_to_books(books: list[Book], func: Callable[[Book], any]) -> list:
    """
    Higher-Order Function: Wendet eine Funktion auf alle Bücher an.
    Nimmt eine Funktion als Argument (B2F).
    """
    return [func(book) for book in books]


def create_book_filter(predicate: Callable[[Book], bool]) -> Callable[[list[Book]], list[Book]]:
    """
    Higher-Order Function: Gibt eine Filterfunktion zurück (B2G).
    Demonstriert Funktionen als Rückgabewerte.
    """
    def filter_books(books: list[Book]) -> list[Book]:
        return [book for book in books if predicate(book)]
    return filter_books


# ============================================================
# CLOSURES (B2E) - Funktionen mit gespeichertem Zustand
# ============================================================

def create_rating_validator(min_rating: float, max_rating: float) -> Callable[[float], bool]:
    """
    Closure: Erstellt einen Rating-Validator mit gespeicherten Grenzen.
    Die innere Funktion 'erinnert' sich an min_rating und max_rating.
    """
    def validate_rating(rating: float) -> bool:
        return min_rating <= rating <= max_rating
    return validate_rating


def create_genre_counter() -> Callable[[list[Book]], dict[str, int]]:
    """
    Closure: Factory für Genre-Zähler.
    """
    def count_genres(books: list[Book]) -> dict[str, int]:
        genre_counts = {}
        for book in books:
            genre_counts[book.genre] = genre_counts.get(book.genre, 0) + 1
        return genre_counts
    return count_genres


def create_page_threshold_filter(min_pages: int) -> Callable[[Book], bool]:
    """
    Closure: Erstellt einen Filter für Bücher mit Mindestseiten.
    Der min_pages-Wert wird im Closure gespeichert.
    """
    def has_minimum_pages(book: Book) -> bool:
        return book.pages >= min_pages
    return has_minimum_pages


# ============================================================
# LAMBDA-AUSDRÜCKE (B3G, B3F, B3E)
# ============================================================

# B3G: Einfache Lambda-Ausdrücke mit einer Operation
get_book_title = lambda book: book.title
get_book_rating = lambda book: book.rating
double_rating = lambda rating: rating * 2

# B3F: Lambda mit mehreren Argumenten
calculate_reading_time = lambda pages, pages_per_hour: pages / pages_per_hour
format_book_info = lambda title, author, year: f"{title} von {author} ({year})"


# ============================================================
# MAP, FILTER, REDUCE (B4G, B4F, B4E)
# ============================================================

def get_all_titles_map(books: list[Book]) -> list[str]:
    """
    B4G: Verwendet map() um alle Titel zu extrahieren.
    """
    return list(map(lambda book: book.title, books))


def get_all_authors_map(books: list[Book]) -> list[str]:
    """
    B4G: Verwendet map() um alle Autoren zu extrahieren.
    """
    return list(map(get_book_title, books))


def filter_by_genre(books: list[Book], genre: str) -> list[Book]:
    """
    B4G: Verwendet filter() um nach Genre zu filtern.
    """
    return list(filter(lambda book: book.genre.lower() == genre.lower(), books))


def filter_highly_rated(books: list[Book], min_rating: float = 4.0) -> list[Book]:
    """
    B4G: Verwendet filter() um hoch bewertete Bücher zu finden.
    """
    return list(filter(lambda book: book.rating >= min_rating, books))


def filter_by_year_range(books: list[Book], start_year: int, end_year: int) -> list[Book]:
    """
    B4F: Kombiniert filter mit komplexerer Bedingung.
    """
    return list(filter(
        lambda book: start_year <= book.year <= end_year,
        books
    ))


def sum_pages_reduce(books: list[Book]) -> int:
    """
    B4G: Verwendet reduce() um Gesamtseiten zu berechnen.
    """
    return reduce(lambda acc, book: acc + book.pages, books, 0)


def calculate_weighted_rating(books: list[Book]) -> float:
    """
    B4E: Kombiniert map, filter und reduce für gewichtete Bewertung.
    Gewichtung nach Seitenzahl - längere Bücher zählen mehr.
    """
    if not books:
        return 0.0
    
    # Map: Berechne gewichtete Ratings (Rating * Seiten)
    weighted_ratings = list(map(lambda b: b.rating * b.pages, books))
    
    # Reduce: Summiere gewichtete Ratings
    total_weighted = reduce(lambda acc, wr: acc + wr, weighted_ratings, 0)
    
    # Reduce: Summiere alle Seiten
    total_pages = reduce(lambda acc, b: acc + b.pages, books, 0)
    
    return round(total_weighted / total_pages, 2) if total_pages > 0 else 0.0


def get_top_rated_by_genre(books: list[Book], genre: str, top_n: int = 5) -> list[Book]:
    """
    B4F: Kombiniert filter mit sorted für Top-Bücher eines Genres.
    """
    # Filter nach Genre
    genre_books = list(filter(lambda b: b.genre.lower() == genre.lower(), books))
    
    # Sortiere nach Rating (absteigend) mit Lambda
    sorted_books = sorted(genre_books, key=lambda b: b.rating, reverse=True)
    
    return sorted_books[:top_n]


def get_statistics(books: list[Book]) -> dict:
    """
    B4E: Komplexe Datenverarbeitung mit Map, Filter, Reduce.
    Aggregiert verschiedene Statistiken.
    """
    if not books:
        return {
            'total_books': 0,
            'total_pages': 0,
            'average_rating': 0.0,
            'average_pages': 0,
            'genres': {},
            'authors': {},
            'best_rated': None,
            'longest_book': None
        }
    
    # Map: Extrahiere Genres und Autoren
    genres = list(map(lambda b: b.genre, books))
    authors = list(map(lambda b: b.author, books))
    
    # Reduce: Zähle Genres
    genre_counts = reduce(
        lambda acc, g: {**acc, g: acc.get(g, 0) + 1},
        genres,
        {}
    )
    
    # Reduce: Zähle Autoren
    author_counts = reduce(
        lambda acc, a: {**acc, a: acc.get(a, 0) + 1},
        authors,
        {}
    )
    
    # Reduce: Finde best bewertetes Buch
    best_rated = reduce(
        lambda best, book: book if book.rating > best.rating else best,
        books
    )
    
    # Reduce: Finde längstes Buch
    longest = reduce(
        lambda longest, book: book if book.pages > longest.pages else longest,
        books
    )
    
    # Reduce: Summen
    total_pages = reduce(lambda acc, b: acc + b.pages, books, 0)
    total_rating = reduce(lambda acc, b: acc + b.rating, books, 0.0)
    
    return {
        'total_books': len(books),
        'total_pages': total_pages,
        'average_rating': round(total_rating / len(books), 2),
        'average_pages': total_pages // len(books),
        'genres': genre_counts,
        'authors': author_counts,
        'best_rated': best_rated,
        'longest_book': longest
    }


# ============================================================
# SORTED MIT LAMBDA (B3E)
# ============================================================

def sort_books_by_rating(books: list[Book], descending: bool = True) -> list[Book]:
    """
    B3E: Sortiert Bücher nach Rating mit Lambda.
    """
    return sorted(books, key=lambda b: b.rating, reverse=descending)


def sort_books_by_year(books: list[Book], descending: bool = False) -> list[Book]:
    """
    B3E: Sortiert Bücher nach Jahr mit Lambda.
    """
    return sorted(books, key=lambda b: b.year, reverse=descending)


def sort_books_by_multiple(books: list[Book]) -> list[Book]:
    """
    B3E: Sortiert nach mehreren Kriterien (Genre, dann Rating).
    """
    return sorted(books, key=lambda b: (b.genre, -b.rating))


def sort_books_by_pages(books: list[Book], descending: bool = False) -> list[Book]:
    """
    B3E: Sortiert Bücher nach Seitenzahl.
    """
    return sorted(books, key=lambda b: b.pages, reverse=descending)


# ============================================================
# REKURSION (B1E) - Rekursive Algorithmen
# ============================================================

def recursive_book_search(books: list[Book], search_term: str, index: int = 0) -> list[Book]:
    """
    B1E: Rekursive Suche nach Büchern.
    Durchsucht Titel und Autor rekursiv.
    """
    # Basisfall: Ende der Liste erreicht
    if index >= len(books):
        return []
    
    current_book = books[index]
    search_lower = search_term.lower()
    
    # Rekursiver Fall
    remaining_matches = recursive_book_search(books, search_term, index + 1)
    
    # Prüfe ob aktuelles Buch passt
    if search_lower in current_book.title.lower() or search_lower in current_book.author.lower():
        return [current_book] + remaining_matches
    
    return remaining_matches


def recursive_sum_pages(books: list[Book], index: int = 0) -> int:
    """
    B1E: Rekursive Berechnung der Gesamtseiten.
    """
    # Basisfall
    if index >= len(books):
        return 0
    
    # Rekursiver Fall
    return books[index].pages + recursive_sum_pages(books, index + 1)


def recursive_count_by_genre(books: list[Book], genre: str, index: int = 0) -> int:
    """
    B1E: Rekursives Zählen von Büchern eines Genres.
    """
    # Basisfall
    if index >= len(books):
        return 0
    
    # Rekursiver Fall
    count = 1 if books[index].genre.lower() == genre.lower() else 0
    return count + recursive_count_by_genre(books, genre, index + 1)


def recursive_find_max_rating(books: list[Book], index: int = 0, current_max: float = 0.0) -> float:
    """
    B1E: Rekursives Finden des höchsten Ratings.
    """
    # Basisfall
    if index >= len(books):
        return current_max
    
    # Rekursiver Fall
    new_max = max(current_max, books[index].rating)
    return recursive_find_max_rating(books, index + 1, new_max)


# ============================================================
# ALGORITHMUS IN FUNKTIONALE TEILSTÜCKE (B1F, B1G)
# ============================================================

def search_and_filter_pipeline(
    books: list[Book],
    search_term: str = None,
    genre: str = None,
    min_rating: float = None,
    min_year: int = None,
    max_year: int = None,
    sort_by: str = 'title',
    descending: bool = False
) -> list[Book]:
    """
    B1F: Algorithmus aufgeteilt in funktionale Teilstücke.
    Pipeline aus mehreren Pure Functions.
    """
    result = books
    
    # Teilfunktion 1: Textsuche
    if search_term:
        result = list(filter(
            lambda b: search_term.lower() in b.title.lower() or 
                     search_term.lower() in b.author.lower(),
            result
        ))
    
    # Teilfunktion 2: Genre-Filter
    if genre:
        result = list(filter(lambda b: b.genre.lower() == genre.lower(), result))
    
    # Teilfunktion 3: Rating-Filter
    if min_rating is not None:
        result = list(filter(lambda b: b.rating >= min_rating, result))
    
    # Teilfunktion 4: Jahr-Filter
    if min_year is not None:
        result = list(filter(lambda b: b.year >= min_year, result))
    if max_year is not None:
        result = list(filter(lambda b: b.year <= max_year, result))
    
    # Teilfunktion 5: Sortierung
    sort_keys = {
        'title': lambda b: b.title.lower(),
        'author': lambda b: b.author.lower(),
        'year': lambda b: b.year,
        'rating': lambda b: b.rating,
        'pages': lambda b: b.pages,
        'genre': lambda b: b.genre.lower()
    }
    
    if sort_by in sort_keys:
        result = sorted(result, key=sort_keys[sort_by], reverse=descending)
    
    return result


# ============================================================
# FIRST-CLASS FUNCTIONS (B2G) - Funktionen in Variablen speichern
# ============================================================

# Funktionen als Objekte in Variablen gespeichert
SORT_FUNCTIONS = {
    'rating': sort_books_by_rating,
    'year': sort_books_by_year,
    'pages': sort_books_by_pages
}

FILTER_PREDICATES = {
    'highly_rated': lambda b: b.rating >= 4.0,
    'long_books': lambda b: b.pages >= 400,
    'recent': lambda b: b.year >= 2000,
    'classic': lambda b: b.year < 1970
}


def get_sort_function(sort_type: str) -> Callable:
    """
    B2G: Gibt eine Sortierfunktion basierend auf dem Typ zurück.
    Demonstriert Funktionen als Rückgabewerte.
    """
    return SORT_FUNCTIONS.get(sort_type, sort_books_by_rating)


def apply_predicate_filter(books: list[Book], predicate_name: str) -> list[Book]:
    """
    B2G: Wendet einen gespeicherten Filter an.
    """
    predicate = FILTER_PREDICATES.get(predicate_name)
    if predicate:
        return list(filter(predicate, books))
    return books
