import httpx
import asyncio

async def test_flow():
    async with httpx.AsyncClient(base_url="http://localhost:8001") as client:
        # Test health
        res = await client.get("/health")
        print("Health:", res.status_code, res.json())

        # Test register
        reg_data = {
            "email": "user@example.com",
            "full_name": "Test User",
            "department": "Engineering",
            "role": "Developer",
            "password": "password123"
        }
        res = await client.post("/auth/register", json=reg_data)
        print("Register:", res.status_code, res.json())

        # Test login
        login_data = {
            "email": "user@example.com",
            "password": "password123"
        }
        res = await client.post("/auth/login", json=login_data)
        print("Login:", res.status_code, res.json())
        if res.status_code == 200:
            token = res.json()["access_token"]
            # Test me
            res = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
            print("Me:", res.status_code, res.json())

asyncio.run(test_flow())
