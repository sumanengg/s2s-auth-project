"""
Utility for Authentication Server.
"""

import secrets, hashlib
import jwt
from datetime import datetime, timedelta
from auth_server.config import Config

def generate_client_id():
    """
    Generate a unique client_id.
    Format: client_<random_hex>
    """
    random_hex = secrets.token_hex(16)
    return f"client_{random_hex}"

def generate_client_secret():
    "Generate a secure client secret"
    return secrets.token_urlsafe(32)

def hash_secret(secret):
    "Hash the secret for storage purpose"
    secret_bytes = secret.encode('utf-8')
    hash_obj = hashlib.sha256(secret_bytes)
    return hash_obj.hexdigest()

def verify_secret(plain_secret, hashed_secret):
    """
    Verify a plain secret against a hashed secret
    """
    return hash_secret(plain_secret) == hashed_secret

def create_access_token(client_id, scopes):
    """
    Create a JWT access Token

    Args:
        client_id: The client identifier
        scopes: List of scopes granted to the client
    
    Returns:
        JWT token string
    """
    now = datetime.now()
    expiry = now + timedelta(minutes=Config.JWT_TOKEN_EXPIRY_MINUTES)

    payload = {
        'sub': client_id,
        'scopes': scopes if isinstance(scopes, list) else scopes.split(),
        'issued_at': now,
        'exp': expiry,
        'issued_by': 'auth-server',
        'type': 'access_token'
    }

    token = jwt.encode(
        payload,
        Config.JWT_SECRET_KEY,
        Config.JWT_ALGORITHM
    )
    return token

