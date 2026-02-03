from functools import wraps
from flask import request, jsonify
from models.user import User

def token_required(f):
    """Decorator to protect routes with JWT"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({"error": "Token is missing"}), 401
        
        try:
            # Remove 'Bearer ' prefix if present
            if token.startswith('Bearer '):
                token = token[7:]
            
            payload = User.verify_token(token)
            if not payload:
                return jsonify({"error": "Invalid or expired token"}), 401
            
            # Add user info to request
            request.user = payload
            
        except Exception as e:
            return jsonify({"error": "Token verification failed"}), 401
        
        return f(*args, **kwargs)
    
    return decorated

def super_owner_required(f):
    """Decorator to restrict access to super_owner only"""
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        if request.user.get('role') != 'super_owner':
            return jsonify({"error": "Super Owner access required"}), 403
        return f(*args, **kwargs)
    
    return decorated

def admin_required(f):
    """Decorator to restrict access to admin or super_owner"""
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        if request.user.get('role') not in ['admin', 'super_owner']:
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    
    return decorated

def judge_or_admin_required(f):
    """Decorator to restrict access to judge, admin, or super_owner"""
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        if request.user.get('role') not in ['judge', 'admin', 'super_owner']:
            return jsonify({"error": "Judge or Admin access required"}), 403
        return f(*args, **kwargs)
    
    return decorated
