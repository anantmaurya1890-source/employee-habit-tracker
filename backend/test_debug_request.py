import asyncio
from httpx import AsyncClient
from app.main import app

async def test_request_parsing():
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Test 1: Normal JSON request (like httpx does)
        response1 = await client.post("/auth/login", json={"email": "test@example.com", "password": "password123"})
        print(f'Test 1 (json param): {response1.status_code} - {response1.json()}')

        # Test 2: Raw body with content-type header
        response2 = await client.post(
            "/auth/login",
            content='{"email":"test@example.com","password":"password123"}',
            headers={"Content-Type": "application/json"}
        )
        print(f'Test 2 (raw body): {response2.status_code} - {response2.json()}')

        # Test 3: What if there's a trailing space or newline?
        response3 = await client.post(
            "/auth/login",
            content='{"email":"test@example.com","password":"password123"}\n',
            headers={"Content-Type": "application/json"}
        )
        print(f'Test 3 (with newline): {response3.status_code} - {response3.json()}')

asyncio.run(test_request_parsing())