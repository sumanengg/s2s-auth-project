"Configuartion file for authentication."

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    "Authentication server conf"
    HOST = os.getenv("AUTH_SERVER_HOST", "localhost")
    PORT = os.getenv("AUTH_SERVER_PORT", 5001)
    DEBUG = False

    # JWT Settings
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-secret-key-change-in-production')
    JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
    JWT_TOKEN_EXPIRY_MINUTES = int(os.getenv('JWT_TOKEN_EXPIRY_MINUTES', 60))
    
    # Client Secret Settings
    CLIENT_SECRET_KEY = os.getenv('CLIENT_SECRET_KEY', 'dev-client-secret-key')

    AVAILABLE_SCOPES = [
        'read:users',
        'write:users',
        'read:orders',
        'admin'
    ]

    @classmethod
    def validate_scopes(cls, scopes):
        "Validate if scopes are available"
        if not scopes:
            return False
        
        requested_scopes = scopes if isinstance(scopes, list) else scopes.split(',')
        return all(scope in cls.AVAILABLE_SCOPES for scope in requested_scopes)
    

    @classmethod
    def get_info(cls):
        """Get configuration info (for debugging)"""
        return {
            'host': cls.HOST,
            'port': cls.PORT,
            'debug': cls.DEBUG,
            'jwt_algorithm': cls.JWT_ALGORITHM,
            'token_expiry_minutes': cls.JWT_TOKEN_EXPIRY_MINUTES,
            'available_scopes': cls.AVAILABLE_SCOPES
        }