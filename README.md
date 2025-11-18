# Service-to-Service Authentication Project

A learning project implementing OAuth 2.0 Client Credentials flow for service-to-service authentication.

## Project Structure

```
s2s-auth-project/
├── auth_server/         # OAuth 2.0 Authentication Server
├── resource_server/     # Protected API Server
├── client/              # Client Application
└── tests/               # Test Suite
```

## Components

### 1. Authentication Server (Port 5001)
- Client registration
- Token generation (JWT)
- Client credential validation

### 2. Resource Server (Port 5002)
- Protected API endpoints
- Token validation
- Scope-based authorization

### 3. Client Application
- Token acquisition
- Authenticated API calls

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
- Copy `.env.example` to `.env`
- Update configuration as needed

## Running the Project

```bash
# Terminal 1 - Start Authentication Server
python -m auth_server.app

# Terminal 2 - Start Resource Server
python -m resource_server.app

# Terminal 3 - Run Client
python -m client.api_client
```

## Learning Path

- ✅ Step 1: Environment Setup
- ⏳ Step 2: Client Registration
- ⏳ Step 3: Token Generation
- ⏳ Step 4: Protected APIs
- ⏳ Step 5: Client Implementation

## Technologies

- **Framework**: Flask
- **Authentication**: OAuth 2.0 Client Credentials
- **Tokens**: JWT (JSON Web Tokens)
- **Python**: 3.8+