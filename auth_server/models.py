"""
Data models for Authentication Server
For learning purposes, using in-memory storage
In production, use a proper database
"""
from datetime import datetime
from auth_server.utils import hash_secret, verify_secret


class ClientStore:
    """
    In-memory storage for registered clients
    In production, replace with database (PostgreSQL, MySQL, etc.)
    """
    
    def __init__(self):
        self.clients = {}  # client_id -> Client object
        self.client_names = {}  # client_name -> client_id (for lookups)
    
    def add_client(self, client):
        """Add a new client to the store"""
        self.clients[client.client_id] = client
        self.client_names[client.name] = client.client_id
    
    def get_client(self, client_id):
        """Get client by client_id"""
        return self.clients.get(client_id)
    
    def get_client_by_name(self, name):
        """Get client by name"""
        client_id = self.client_names.get(name)
        if client_id:
            return self.clients.get(client_id)
        return None
    
    def client_exists(self, name):
        """Check if a client with given name exists"""
        return name in self.client_names
    
    def list_all_clients(self):
        """List all registered clients (for admin purposes)"""
        return [
            {
                'client_id': client.client_id,
                'name': client.name,
                'scopes': client.scopes,
                'created_at': client.created_at.isoformat()
            }
            for client in self.clients.values()
        ]


class Client:
    """
    Represents a registered OAuth client
    """
    
    def __init__(self, client_id, name, hashed_secret, scopes):
        self.client_id = client_id
        self.name = name
        self.hashed_secret = hashed_secret
        self.scopes = scopes if isinstance(scopes, list) else scopes.split()
        self.created_at = datetime.utcnow()
        self.is_active = True
    
    def verify_secret(self, plain_secret):
        """Verify the client secret"""
        return verify_secret(plain_secret, self.hashed_secret)
    
    def has_scope(self, scope):
        """Check if client has a specific scope"""
        return scope in self.scopes
    
    def to_dict(self, include_secret=False):
        """Convert client to dictionary"""
        data = {
            'client_id': self.client_id,
            'name': self.name,
            'scopes': self.scopes,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }
        if include_secret:
            # Only include in registration response
            data['hashed_secret'] = self.hashed_secret
        return data


# Global client store instance
client_store = ClientStore()