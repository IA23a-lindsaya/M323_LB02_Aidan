"""
Blueprint für die Bücher-API.
Demonstriert Blueprints in Flask und RESTful API-Design.
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import Book
from dao import BookDao
import services

# Blueprint erstellen
book_bp = Blueprint('book_bp', __name__)

# DAO wird in app.py initialisiert und hier referenziert
book_dao = None


def init_book_dao(dao: BookDao):
    """Initialisiert das DAO für diesen Blueprint."""
    global book_dao
    book_dao = dao


# ============================================================
# CRUD-Endpunkte für Bücher
# ============================================================

@book_bp.route('/books', methods=['GET'])
def get_books():
    """
    GET /api/books - Holt alle Bücher mit optionalen Filtern und Sortierung.
    
    Query-Parameter:
    - search: Suchbegriff für Titel/Autor
    - genre: Filter nach Genre
    - min_rating: Mindestbewertung
    - min_year: Frühestes Jahr
    - max_year: Spätestes Jahr
    - sort_by: Sortierfeld (title, author, year, rating, pages, genre)
    - desc: Absteigende Sortierung (true/false)
    """
    books = book_dao.get_all_books()
    
    # Filter- und Sortierparameter aus Query-String
    search = request.args.get('search')
    genre = request.args.get('genre')
    min_rating = request.args.get('min_rating', type=float)
    min_year = request.args.get('min_year', type=int)
    max_year = request.args.get('max_year', type=int)
    sort_by = request.args.get('sort_by', 'title')
    descending = request.args.get('desc', 'false').lower() == 'true'
    
    # Verwende die Pipeline-Funktion aus services (B1F)
    filtered_books = services.search_and_filter_pipeline(
        books=books,
        search_term=search,
        genre=genre,
        min_rating=min_rating,
        min_year=min_year,
        max_year=max_year,
        sort_by=sort_by,
        descending=descending
    )
    
    # Konvertiere zu Dictionary-Liste
    result = [
        {
            'book_id': b.book_id,
            'title': b.title,
            'author': b.author,
            'year': b.year,
            'genre': b.genre,
            'pages': b.pages,
            'rating': b.rating
        }
        for b in filtered_books
    ]
    
    return jsonify(result), 200


@book_bp.route('/books/<int:book_id>', methods=['GET'])
def get_book(book_id: int):
    """GET /api/books/<id> - Holt ein einzelnes Buch."""
    book = book_dao.get_book(book_id)
    if book:
        return jsonify({
            'book_id': book.book_id,
            'title': book.title,
            'author': book.author,
            'year': book.year,
            'genre': book.genre,
            'pages': book.pages,
            'rating': book.rating
        }), 200
    return jsonify({'error': 'Buch nicht gefunden'}), 404


@book_bp.route('/books', methods=['POST'])
@login_required
def add_book():
    """POST /api/books - Fügt ein neues Buch hinzu (erfordert Login)."""
    data = request.get_json()
    
    # Validierung mit Closure (B2E)
    rating_validator = services.create_rating_validator(1.0, 5.0)
    
    if not rating_validator(data.get('rating', 0)):
        return jsonify({'error': 'Rating muss zwischen 1.0 und 5.0 sein'}), 400
    
    try:
        new_book = Book(
            book_id=None,
            title=data['title'],
            author=data['author'],
            year=data.get('year', 2024),
            genre=data.get('genre', 'Unbekannt'),
            pages=data.get('pages', 0),
            rating=data.get('rating', 3.0)
        )
        
        saved_book = book_dao.add_book(new_book)
        
        return jsonify({
            'message': 'Buch erfolgreich hinzugefügt',
            'book': {
                'book_id': saved_book.book_id,
                'title': saved_book.title,
                'author': saved_book.author,
                'year': saved_book.year,
                'genre': saved_book.genre,
                'pages': saved_book.pages,
                'rating': saved_book.rating
            }
        }), 201
    except KeyError as e:
        return jsonify({'error': f'Fehlendes Feld: {e}'}), 400


@book_bp.route('/books/<int:book_id>', methods=['PUT'])
@login_required
def update_book(book_id: int):
    """PUT /api/books/<id> - Aktualisiert ein Buch (erfordert Login)."""
    existing_book = book_dao.get_book(book_id)
    if not existing_book:
        return jsonify({'error': 'Buch nicht gefunden'}), 404
    
    data = request.get_json()
    
    # Verwende Pure Function create_updated_book (A1F - immutable)
    updated_book = services.create_updated_book(
        existing_book,
        title=data.get('title', existing_book.title),
        author=data.get('author', existing_book.author),
        year=data.get('year', existing_book.year),
        genre=data.get('genre', existing_book.genre),
        pages=data.get('pages', existing_book.pages),
        rating=data.get('rating', existing_book.rating)
    )
    
    if book_dao.update_book(updated_book):
        return jsonify({
            'message': 'Buch erfolgreich aktualisiert',
            'book': {
                'book_id': updated_book.book_id,
                'title': updated_book.title,
                'author': updated_book.author,
                'year': updated_book.year,
                'genre': updated_book.genre,
                'pages': updated_book.pages,
                'rating': updated_book.rating
            }
        }), 200
    
    return jsonify({'error': 'Aktualisierung fehlgeschlagen'}), 500


@book_bp.route('/books/<int:book_id>', methods=['DELETE'])
@login_required
def delete_book(book_id: int):
    """DELETE /api/books/<id> - Löscht ein Buch (erfordert Login)."""
    if book_dao.delete_book(book_id):
        return jsonify({'message': 'Buch erfolgreich gelöscht'}), 200
    return jsonify({'error': 'Buch nicht gefunden'}), 404


# ============================================================
# Statistik-Endpunkte (demonstrieren Map/Filter/Reduce)
# ============================================================

@book_bp.route('/books/statistics', methods=['GET'])
def get_statistics():
    """
    GET /api/books/statistics - Liefert Statistiken über alle Bücher.
    Verwendet Map, Filter, Reduce aus services.py (B4E).
    """
    books = book_dao.get_all_books()
    stats = services.get_statistics(books)
    
    # Konvertiere Book-Objekte zu Dictionaries für JSON
    result = {
        'total_books': stats['total_books'],
        'total_pages': stats['total_pages'],
        'average_rating': stats['average_rating'],
        'average_pages': stats['average_pages'],
        'genres': stats['genres'],
        'authors': stats['authors'],
        'best_rated': None,
        'longest_book': None
    }
    
    if stats['best_rated']:
        result['best_rated'] = {
            'title': stats['best_rated'].title,
            'author': stats['best_rated'].author,
            'rating': stats['best_rated'].rating
        }
    
    if stats['longest_book']:
        result['longest_book'] = {
            'title': stats['longest_book'].title,
            'author': stats['longest_book'].author,
            'pages': stats['longest_book'].pages
        }
    
    return jsonify(result), 200


@book_bp.route('/books/top-rated', methods=['GET'])
def get_top_rated():
    """
    GET /api/books/top-rated - Liefert die bestbewerteten Bücher.
    Optional mit Genre-Filter.
    """
    books = book_dao.get_all_books()
    genre = request.args.get('genre')
    limit = request.args.get('limit', 10, type=int)
    
    if genre:
        # Verwende Higher-Order Function (B4F)
        top_books = services.get_top_rated_by_genre(books, genre, limit)
    else:
        # Verwende sorted mit Lambda (B3E)
        top_books = services.sort_books_by_rating(books, descending=True)[:limit]
    
    result = [
        {
            'book_id': b.book_id,
            'title': b.title,
            'author': b.author,
            'rating': b.rating,
            'genre': b.genre
        }
        for b in top_books
    ]
    
    return jsonify(result), 200


@book_bp.route('/books/search-recursive', methods=['GET'])
def search_recursive():
    """
    GET /api/books/search-recursive - Demonstriert rekursive Suche (B1E).
    """
    search_term = request.args.get('q', '')
    if not search_term:
        return jsonify({'error': 'Suchbegriff erforderlich (Parameter: q)'}), 400
    
    books = book_dao.get_all_books()
    
    # Verwende rekursive Suche (B1E)
    found_books = services.recursive_book_search(books, search_term)
    
    result = [
        {
            'book_id': b.book_id,
            'title': b.title,
            'author': b.author,
            'year': b.year,
            'genre': b.genre
        }
        for b in found_books
    ]
    
    return jsonify({
        'search_term': search_term,
        'count': len(result),
        'books': result
    }), 200


@book_bp.route('/books/genres', methods=['GET'])
def get_genres():
    """
    GET /api/books/genres - Liefert alle Genres mit Anzahl.
    Verwendet Closure für Genre-Zählung (B2E).
    """
    books = book_dao.get_all_books()
    
    # Verwende Closure (B2E)
    genre_counter = services.create_genre_counter()
    genre_counts = genre_counter(books)
    
    return jsonify(genre_counts), 200


@book_bp.route('/books/filter/<filter_name>', methods=['GET'])
def get_filtered(filter_name: str):
    """
    GET /api/books/filter/<name> - Wendet vordefinierte Filter an.
    Demonstriert First-Class Functions (B2G).
    
    Verfügbare Filter: highly_rated, long_books, recent, classic
    """
    books = book_dao.get_all_books()
    
    # Verwende gespeicherte Prädikate (B2G)
    filtered = services.apply_predicate_filter(books, filter_name)
    
    result = [
        {
            'book_id': b.book_id,
            'title': b.title,
            'author': b.author,
            'year': b.year,
            'genre': b.genre,
            'pages': b.pages,
            'rating': b.rating
        }
        for b in filtered
    ]
    
    return jsonify({
        'filter': filter_name,
        'count': len(result),
        'books': result
    }), 200


# ============================================================
# Error Handler für diesen Blueprint
# ============================================================

@book_bp.errorhandler(404)
def not_found_error(error):
    return jsonify({'error': 'Ressource nicht gefunden'}), 404


@book_bp.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Interner Serverfehler'}), 500
