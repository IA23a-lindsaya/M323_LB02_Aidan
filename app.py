"""
Hauptanwendung der Buchverwaltung.

Flask-Applikation die funktionale Programmierkonzepte demonstriert:
- Pure Functions
- Immutable Values
- Higher-Order Functions
- Closures
- Lambda-Ausdrücke
- Map, Filter, Reduce
- Rekursion
- Blueprints für modulare Struktur
- RESTful API
- Authentifizierung mit Flask-Login
"""
from flask import Flask, jsonify
from flask_login import LoginManager
from dao import BookDao, UserDao
from book_routes import book_bp, init_book_dao
from auth_routes import auth_bp, init_user_dao
from models import Book

# Flask-App erstellen
app = Flask(__name__)
app.secret_key = 'super-secret-key-for-development-only'

# Flask-Login konfigurieren
login_manager = LoginManager()
login_manager.init_app(app)


# ============================================================
# Datenbank und DAOs initialisieren
# ============================================================

DB_FILE = 'books.db'

book_dao = BookDao(DB_FILE)
book_dao.create_table()

user_dao = UserDao(DB_FILE)
user_dao.create_table()

# DAOs an Blueprints übergeben
init_book_dao(book_dao)
init_user_dao(user_dao)


# ============================================================
# Flask-Login User Loader
# ============================================================

@login_manager.user_loader
def load_user(user_id):
    """Lädt einen User anhand der ID für Flask-Login."""
    return user_dao.get_user_by_id(int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    """Handler für nicht autorisierte Anfragen."""
    return jsonify({'error': 'Anmeldung erforderlich'}), 401


# ============================================================
# Blueprints registrieren
# ============================================================

app.register_blueprint(book_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api/auth')


# ============================================================
# Root-Endpunkte
# ============================================================

@app.route('/')
def index():
    """Willkommensseite mit API-Übersicht."""
    return jsonify({
        'message': 'Willkommen zur Buchverwaltung API',
        'version': '1.0',
        'endpoints': {
            'bücher': {
                'GET /api/books': 'Alle Bücher abrufen (mit Filter/Sortierung)',
                'GET /api/books/<id>': 'Ein Buch abrufen',
                'POST /api/books': 'Neues Buch hinzufügen (Login erforderlich)',
                'PUT /api/books/<id>': 'Buch aktualisieren (Login erforderlich)',
                'DELETE /api/books/<id>': 'Buch löschen (Login erforderlich)',
                'GET /api/books/statistics': 'Statistiken abrufen',
                'GET /api/books/top-rated': 'Bestbewertete Bücher',
                'GET /api/books/genres': 'Alle Genres mit Anzahl',
                'GET /api/books/search-recursive': 'Rekursive Suche',
                'GET /api/books/filter/<name>': 'Vordefinierte Filter'
            },
            'authentifizierung': {
                'POST /api/auth/register': 'Registrierung',
                'POST /api/auth/login': 'Anmeldung',
                'POST /api/auth/logout': 'Abmeldung',
                'GET /api/auth/me': 'Aktueller Benutzer',
                'GET /api/auth/status': 'Authentifizierungsstatus'
            }
        },
        'filter_parameter': {
            'search': 'Suchbegriff für Titel/Autor',
            'genre': 'Genre-Filter',
            'min_rating': 'Mindestbewertung (1.0-5.0)',
            'min_year': 'Frühestes Erscheinungsjahr',
            'max_year': 'Spätestes Erscheinungsjahr',
            'sort_by': 'Sortierfeld (title, author, year, rating, pages, genre)',
            'desc': 'Absteigende Sortierung (true/false)'
        },
        'vordefinierte_filter': {
            'highly_rated': 'Bücher mit Rating >= 4.0',
            'long_books': 'Bücher mit >= 400 Seiten',
            'recent': 'Bücher ab Jahr 2000',
            'classic': 'Bücher vor 1970'
        }
    }), 200


@app.route('/api/health')
def health_check():
    """Health-Check Endpunkt."""
    return jsonify({'status': 'ok'}), 200


# ============================================================
# Beispieldaten einfügen
# ============================================================

def insert_sample_data():
    """Fügt Beispieldaten ein wenn die Datenbank leer ist."""
    existing_books = book_dao.get_all_books()
    if len(existing_books) > 0:
        return
    
    sample_books = [
        Book(None, "Der Herr der Ringe", "J.R.R. Tolkien", 1954, "Fantasy", 1178, 4.8),
        Book(None, "1984", "George Orwell", 1949, "Dystopie", 328, 4.7),
        Book(None, "Der kleine Prinz", "Antoine de Saint-Exupéry", 1943, "Klassiker", 96, 4.6),
        Book(None, "Harry Potter und der Stein der Weisen", "J.K. Rowling", 1997, "Fantasy", 336, 4.5),
        Book(None, "Die Verwandlung", "Franz Kafka", 1915, "Klassiker", 96, 4.3),
        Book(None, "Der Prozess", "Franz Kafka", 1925, "Klassiker", 304, 4.2),
        Book(None, "Stolz und Vorurteil", "Jane Austen", 1813, "Roman", 432, 4.6),
        Book(None, "Der grosse Gatsby", "F. Scott Fitzgerald", 1925, "Roman", 180, 4.4),
        Book(None, "Moby Dick", "Herman Melville", 1851, "Abenteuer", 704, 4.1),
        Book(None, "Don Quijote", "Miguel de Cervantes", 1605, "Klassiker", 1056, 4.3),
        Book(None, "Krieg und Frieden", "Leo Tolstoi", 1869, "Roman", 1225, 4.5),
        Book(None, "Anna Karenina", "Leo Tolstoi", 1877, "Roman", 864, 4.4),
        Book(None, "Die Brüder Karamasow", "Fjodor Dostojewski", 1880, "Roman", 796, 4.6),
        Book(None, "Verbrechen und Strafe", "Fjodor Dostojewski", 1866, "Roman", 671, 4.5),
        Book(None, "Der Name der Rose", "Umberto Eco", 1980, "Krimi", 632, 4.4),
        Book(None, "Das Parfum", "Patrick Süskind", 1985, "Roman", 320, 4.3),
        Book(None, "Der Schwarm", "Frank Schätzing", 2004, "Thriller", 1000, 4.2),
        Book(None, "Die Säulen der Erde", "Ken Follett", 1989, "Historisch", 1074, 4.5),
        Book(None, "Der Medicus", "Noah Gordon", 1986, "Historisch", 720, 4.4),
        Book(None, "Die unendliche Geschichte", "Michael Ende", 1979, "Fantasy", 428, 4.6),
        Book(None, "Momo", "Michael Ende", 1973, "Fantasy", 272, 4.5),
        Book(None, "Der Alchimist", "Paulo Coelho", 1988, "Roman", 198, 4.2),
        Book(None, "Sophies Welt", "Jostein Gaarder", 1991, "Philosophie", 624, 4.3),
        Book(None, "Per Anhalter durch die Galaxis", "Douglas Adams", 1979, "Science-Fiction", 224, 4.6),
        Book(None, "Dune", "Frank Herbert", 1965, "Science-Fiction", 896, 4.7),
        Book(None, "Neuromancer", "William Gibson", 1984, "Science-Fiction", 288, 4.4),
        Book(None, "Fahrenheit 451", "Ray Bradbury", 1953, "Dystopie", 256, 4.5),
        Book(None, "Schöne neue Welt", "Aldous Huxley", 1932, "Dystopie", 288, 4.4),
        Book(None, "Der Steppenwolf", "Hermann Hesse", 1927, "Roman", 277, 4.3),
        Book(None, "Siddhartha", "Hermann Hesse", 1922, "Philosophie", 152, 4.5),
    ]
    
    for book in sample_books:
        book_dao.add_book(book)
    
    print(f"✓ {len(sample_books)} Beispielbücher eingefügt")


# ============================================================
# Anwendung starten
# ============================================================

if __name__ == '__main__':
    insert_sample_data()
    print("\n Buchverwaltung API gestartet!")
    print("   Öffne http://127.0.0.1:5000 für die API-Übersicht")
    print("\n   Beispiel-Anfragen:")
    print("   - GET  http://127.0.0.1:5000/api/books")
    print("   - GET  http://127.0.0.1:5000/api/books?genre=Fantasy&sort_by=rating&desc=true")
    print("   - GET  http://127.0.0.1:5000/api/books/statistics")
    print("   - GET  http://127.0.0.1:5000/api/books/top-rated?limit=5")
    print("   - GET  http://127.0.0.1:5000/api/books/filter/highly_rated")
    print("   - GET  http://127.0.0.1:5000/api/books/search-recursive?q=Tolkien")
    print("")
    app.run(debug=True)
