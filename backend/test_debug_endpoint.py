import asyncio
from app.main import app
from app.auth import authenticate_employee, verify_password, get_password_hash
from app.database import async_session_maker as AsyncSessionLocal
from app.models import Employee
from sqlalchemy import select

# Let's trace through what happens in the login endpoint
async def test_endpoint_directly():
    async with AsyncSessionLocal() as db:
        # Simulate exactly what the endpoint does
        from app.schemas import LoginRequest
        from app.auth import settings
        from datetime import timedelta

        login_data = LoginRequest(email="test@example.com", password="password123")
        print(f'Login data: email={login_data.email}, password={login_data.password}')

        employee = await authenticate_employee(db, login_data.email, login_data.password)
        print(f'Authenticate result: {employee}')

        if employee:
            from app.auth import create_access_token
            access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            access_token = create_access_token(
                data={"sub": str(employee.id)}, expires_delta=access_token_expires
            )
            print(f'Token created: {access_token[:20]}...')

asyncio.run(test_endpoint_directly())