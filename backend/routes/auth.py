from flask import Blueprint, request, jsonify, session
from ..database.models import db, User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """
    Register a new user.
    ⚠️ Users are created as non-admin by default.
    Admin status must be set in database.
    """
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 409

    user = User(username=username, is_admin=False)  # force regular user
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({'success': True, 'message': 'User created successfully'}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate user and create server-side session.
    ⚠️ SECURITY: Session stored server-side, not in browser localStorage
    """
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        # Store session server-side (cannot be tampered with by client)
        session['user_id'] = user.id
        session.permanent = True
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user_id': user.id
            # ⚠️ DO NOT return is_admin here - client cannot be trusted
        }), 200

    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Destroy server-side session."""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'}), 200


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """
    Get current user info from SERVER SESSION.
    ⚠️ This is the ONLY source of truth for user identity and permissions.
    """
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(user_id)
    if not user:
        session.clear()  # Clear invalid session
        return jsonify({'error': 'User not found'}), 401
    
    return jsonify({
        'user_id': user.id,
        'username': user.username,
        'is_admin': user.is_admin  # ✅ Only read from server session
    }), 200
