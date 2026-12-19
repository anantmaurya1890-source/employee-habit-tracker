import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from app.models import Employee
from app.config import settings
from app.auth import authenticate_employee

async def test_auth():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session_maker() as db:
        employee = await authenticate_employee(db, 'test@example.com', 'password123')
        if employee:
            print(f'Success: {employee.email}, ID: {employee.id}')
        else:
            print('Failed to authenticate')

asyncio.run(test_auth())