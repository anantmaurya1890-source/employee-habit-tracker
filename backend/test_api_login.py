import asyncio
import json
import urllib.request
from app.auth import get_password_hash

# First, let's see what the request body looks like when sent from the frontend
# Let's also check if there's an issue with the API route by examining the request

async def test_with_manual_request():
    # Test using the exact same way the frontend sends it
    url = "http://localhost:8001/auth/login"
    data = json.dumps({"email": "test@example.com", "password": "password123"}).encode('utf-8')

    req = urllib.request.Request(url, data=data, headers={
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    })

    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f'Success: {result}')
    except urllib.error.HTTPError as e:
        result = json.loads(e.read().decode('utf-8'))
        print(f'Error {e.code}: {result}')

asyncio.run(test_with_manual_request())