import asyncio
from app.database import async_session_maker
from app.models import Employee
from app.auth import verify_password
from sqlalchemy import select

async def test():
    async with async_session_maker() as db:
        result = await db.execute(select(Employee).where(Employee.email == 'test@example.com'))
        emp = result.scalar_one_or_none()
        if emp:
            print(f'Employee found: id={emp.id}, email={emp.email}')
            print(f'hashed_password: {emp.hashed_password}')
            print(f'verify result: {verify_password("password123", emp.hashed_password)}')
        else:
            print('Employee NOT found')

asyncio.run(test())