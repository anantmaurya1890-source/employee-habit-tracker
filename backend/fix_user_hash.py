import asyncio
from app.database import async_session_maker
from app.models import Employee
from app.auth import get_password_hash
from sqlalchemy import select, delete

async def fix():
    async with async_session_maker() as db:
        # Delete existing test user
        await db.execute(delete(Employee).where(Employee.email == 'test@example.com'))
        await db.commit()

        # Create fresh user
        new_hash = get_password_hash("password123")
        emp = Employee(
            email="test@example.com",
            hashed_password=new_hash,
            full_name="Test User",
            department="Engineering",
            role="Developer",
            is_active=True,
            is_admin=False
        )
        db.add(emp)
        await db.commit()
        print(f'Created user with hash: {new_hash}')
        print(f'Verify: {new_hash}')

asyncio.run(fix())