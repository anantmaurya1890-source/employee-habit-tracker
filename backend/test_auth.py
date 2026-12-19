import asyncio
from app.auth import authenticate_employee, get_password_hash, verify_password
from app.database import async_session_maker as AsyncSessionLocal
from sqlalchemy import select
from app.models import Employee

async def test():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Employee).where(Employee.email == 'test@example.com'))
        employee = result.scalar_one_or_none()
        if employee:
            print(f'Employee found: {employee.email}')
            print(f'Hashed password: {employee.hashed_password}')
            print(f'Verify result: {verify_password("testpass123", employee.hashed_password)}')
        else:
            print('Employee not found')

asyncio.run(test())