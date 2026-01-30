"""
Blueprint für Authentifizierung.
Verwendet Flask-Login für Session-Management.
"""
from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from models import User
from dao import UserDao

# Blueprint erstellen
auth_bp = Blueprint('auth_bp', __name__)

# DAO wird in app.py initialisiert
user_dao = None


def init_user_dao(dao: UserDao):
    """Initialisiert das DAO für diesen Blueprint."""
    global user_dao
    user_dao = dao


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    POST /api/auth/register - Registriert einen neuen Benutzer.
    
    Body: { "username": "...", "email": "...", "password": "..." }
    """
    data = request.get_json()
    
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username und Passwort erforderlich'}), 400
    
    new_user = User(
        id=None,
        username=data['username'],
        email=data.get('email', ''),
        password=data['password']
    )
    
    if user_dao.add_user(new_user):
        return jsonify({'message': 'Benutzer erfolgreich registriert'}), 201
    
    return jsonify({'error': 'Benutzername bereits vergeben'}), 409


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    POST /api/auth/login - Meldet einen Benutzer an.
    
    Body: { "username": "...", "password": "..." }
    """
    data = request.get_json()
    
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username und Passwort erforderlich'}), 400
    
    user = user_dao.verify_password(data['username'], data['password'])
    
    if user:
        login_user(user)
        return jsonify({
            'message': 'Erfolgreich angemeldet',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 200
    
    return jsonify({'error': 'Ungültige Anmeldedaten'}), 401


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """POST /api/auth/logout - Meldet den Benutzer ab."""
    logout_user()
    return jsonify({'message': 'Erfolgreich abgemeldet'}), 200


@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    """GET /api/auth/me - Gibt den aktuellen Benutzer zurück."""
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email
    }), 200


@auth_bp.route('/status', methods=['GET'])
def auth_status():
    """GET /api/auth/status - Prüft ob Benutzer angemeldet ist."""
    if current_user.is_authenticated:
        return jsonify({
            'authenticated': True,
            'username': current_user.username
        }), 200
    return jsonify({'authenticated': False}), 200
