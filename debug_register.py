# debug_register.py
# Script to POST two identical registrations using the Flask test client

from auth_server import app as auth_app
import json

client = auth_app.app.test_client()

payload = {
    "name": "my-api-client",
    "scopes": ["read:users"]
}

resp1 = client.post('/register', data=json.dumps(payload), content_type='application/json')
resp2 = client.post('/register', data=json.dumps(payload), content_type='application/json')

print('First response status:', resp1.status_code)
print('First response json:', resp1.get_json())
print('Second response status:', resp2.status_code)
print('Second response json:', resp2.get_json())
