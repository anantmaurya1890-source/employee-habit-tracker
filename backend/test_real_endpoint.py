import asyncio
from httpx import AsyncClient
from app.main import app

async def test_with_httpx():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/auth/login", json={"email": "test@example.com", "password": "password123"})
        print(f'Status: {response.status_code}')
        print(f'Response: {response.json()}')

asyncio.run(test_with_httpx())