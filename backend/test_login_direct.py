import asyncio
import json
import urllib.request

async def test_login():
    url = "http://localhost:8001/auth/login"
    data = json.dumps({"email": "test@example.com", "password": "password123"}).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f'Success: {result}')
    except urllib.error.HTTPError as e:
        result = json.loads(e.read().decode('utf-8'))
        print(f'Error {e.code}: {result}')

asyncio.run(test_login())