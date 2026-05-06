"""
Authentication decorators and utilities for server-side authorization.
This ensures all permission checks happen on the server, not the client.
"""
from functools import wraps
from flask import request, jsonify, session
from ..database.models import User

def login_required(f):
    """Decorator: Ensure user is logged in via session."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': 'Unauthorized - Please login'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """
    Decorator: Ensure user is logged in AND is an admin.
    ⚠️ CRITICAL: This is SERVER-SIDE validation. Browser localStorage cannot bypass this.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        
        # Check if user is logged in
        if not user_id:
            return jsonify({'error': 'Unauthorized - Please login'}), 401
        
        # Fetch user from database to verify admin status
        user = User.query.get(user_id)
        
        # Check if user exists and is admin
        if not user or not user.is_admin:
            return jsonify({
                'error': 'Forbidden - Admin access required',
                'message': 'You do not have permission to access this resource'
            }), 403
        
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get the currently logged-in user from session."""
    user_id = session.get('user_id')
    if user_id:
        return User.query.get(user_id)
    return None

def get_current_user_id():
    """Get the currently logged-in user ID from session."""
    return session.get('user_id')
