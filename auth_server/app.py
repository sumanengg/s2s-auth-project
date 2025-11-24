"""
Authentication server - OAuth 2.0 Provider
Handle Client registration and token generation.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from auth_server.config import Config
from auth_server.models import client_store, Client
from auth_server.config import Config
from auth_server.utils import (
    generate_client_id,
    generate_client_secret,
    hash_secret,
    create_access_token)




app = Flask(__name__)
CORS(app)

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'service': 'Authentication Server',
        'status': 'running',
        'endpoints': {
            'register': '/register',
            'token': '/token',
            'clients': '/clients',
            'info': '/info'
        }
    })

@app.route('/info', methods=['GET'])
def info():
    """Get server configuration info"""
    return jsonify(Config.get_info())

@app.route('/register', methods=['POST'])
def register_client():
    """
    Register a new client
    
    Request Body:
    {
        "name": "my-service",
        "scopes": ["read:users", "write:users"]
    }
    
    
    Response:
    {
        "client_id": "client_abc123...",
        "client_secret": "secret_xyz789...",
        "scopes": ["read:users", "write:users"],
        "message": "Client registered successfully"
    }
    """
    try:
        data = request.get_json()
        name = data.get('name')
        scopes = data.get('scopes')

        if not name:
            return jsonify({'error': 'Client name is required'}), 400
        
        if not scopes:
            return jsonify({'error': 'At lease one scope is required'}), 400
        
        # check if the clinet is already registered
        if client_store.client_exists(name):
            return jsonify({'error': f'Client with name "{name}" already exists'}), 409
        
        # Verify scopes
        if not Config.validate_scopes(scopes=scopes):
            return jsonify({
                    'error': 'Invalid scopes provided',
                    'available_scopes': Config.AVAILABLE_SCOPES
                }), 400
        
        client_id = generate_client_id()
        client_secret = generate_client_secret()
        hashed_secret = hash_secret(client_secret)

        # Create and store the Client

        client = Client(
            client_id=client_id,
            name=name,
            hashed_secret=hashed_secret,
            scopes=scopes
        )

        client_store.add_client(client=client)

        # Return credentials (ONLY TIME WE RETURN PLAIN SECRET!)
        return jsonify({
            'message': 'Client registered successfully',
            'client_id': client_id,
            'client_secret': client_secret,  # Save this! Won't be shown again
            'name': name,
            'scopes': scopes,
            'warning': 'Store the client_secret securely. It will not be shown again!'
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    

@app.route('/token', methods=['POST'])
def create_token():
    """
    Generate access token (OAuth 2.0 Client Credentials Flow)
    
    Request Body:
    {
        "grant_type": "client_credentials",
        "client_id": "client_abc123...",
        "client_secret": "secret_xyz789...",
        "scope": "read:users write:users" (optional, space-separated)
    }
    
    Response:
    {
        "access_token": "eyJhbGc...",
        "token_type": "Bearer",
        "expires_in": 3600,
        "scope": "read:users write:users"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        grant_type = data.get('grant_type')
        client_id = data.get('client_id')
        client_secret = data.get('client_secret')
        requested_scope = data.get('scope')

        if grant_type != 'client_credentials':
            return jsonify({
                    'error': 'unsupported_grant_type',
                    'error_description': 'Only client_credentials grant type is supported'
                }), 400
        
        if not client_id or client_secret:
            return jsonify({
                    'error': 'invalid_request',
                    'error_description': 'client_id and client_secret are required'
                }), 400
        
        # Validate credentials:

        client = client_store.get_client(client_id)
        if not client:
            return jsonify({
                    'error': 'invalid_client',
                    'error_description': 'Client not found'
                }), 401
        
        # Verify secret
        if not client.verify_secret(client_secret):
            return jsonify({
                'error': 'invalid_client',
                'error_description': 'Invalid client credentials'
            }), 401
        
        # Check if client is active
        if not client.is_active:
            return jsonify({
                'error': 'invalid_client',
                'error_description': 'Client is inactive'
            }), 401
        
        # Determine scopes
        if requested_scope:
            requested_scopes = requested_scope.split()
            # Validate requested scopes are subset of client scopes
            if not all(scope in client.scopes for scope in requested_scopes):
                return jsonify({
                    'error': 'invalid_scope',
                    'error_description': 'Requested scope exceeds client permissions',
                    'client_scopes': client.scopes
                }), 400
            granted_scopes = requested_scopes
        else:
            # Grant all client scopes
            granted_scopes = client.scopes
        
        # Generate access token
        access_token = create_access_token(client_id, granted_scopes)
        
        # Return token response (OAuth 2.0 standard format)
        return jsonify({
            'access_token': access_token,
            'token_type': 'Bearer',
            'expires_in': Config.JWT_TOKEN_EXPIRY_MINUTES * 60,  # in seconds
            'scope': ' '.join(granted_scopes)
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': 'server_error',
            'error_description': str(e)
        }), 500


@app.route('/clients', methods=['GET'])
def list_clients():
    """
    List all registered clients (for admin/debugging)
    In production, this should be protected with admin authentication
    """
    clients = client_store.list_all_clients()
    return jsonify({
        'count': len(clients),
        'clients': clients
    })

if __name__ == "__main__":
    print("AUthentication server is starting...")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
    
    

