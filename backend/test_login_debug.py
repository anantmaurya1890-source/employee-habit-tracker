import asyncio
import json
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from app.models import Employee
from app.config import settings
from app.auth import authenticate_employee, verify_password, get_password_hash

async def debug_login():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session_maker() as db:
        # Check the user in DB
        result = await db.execute(select(Employee).where(Employee.email == 'test@example.com'))
        employee = result.scalar_one_or_none()
        if employee:
            print(f'User: {employee.email}')
            print(f'Hash in DB: {employee.hashed_password}')
            print(f'Hash length: {len(employee.hashed_password)}')

            # Test verification directly
            print(f'Direct verify: {verify_password("password123", employee.hashed_password)}')

            # Test through authenticate_employee
            emp = await authenticate_employee(db, 'test@example.com', 'password123')
            print(f'Authenticate result: {emp}')

asyncio.run(debug_login())