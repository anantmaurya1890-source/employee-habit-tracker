import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, delete
from app.models import Employee
from app.config import settings
from app.auth import get_password_hash

async def fix_user():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session_maker() as db:
        # Delete old user
        await db.execute(delete(Employee).where(Employee.email == 'test@example.com'))
        await db.commit()

        # Create new user with fresh hash
        hashed_password = get_password_hash('password123')
        print(f'New hash: {hashed_password}')

        employee = Employee(
            email='test@example.com',
            full_name='Test User',
            department='Engineering',
            role='Developer',
            hashed_password=hashed_password,
        )
        db.add(employee)
        await db.commit()
        await db.refresh(employee)
        print(f'Created user with ID: {employee.id}')

asyncio.run(fix_user())