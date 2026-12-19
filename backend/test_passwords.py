import asyncio
from app.database import async_session_maker
from app.models import Employee
from app.auth import authenticate_employee, verify_password, get_password_hash
from sqlalchemy import select

async def test():
    async with async_session_maker() as db:
        result = await db.execute(select(Employee).where(Employee.email == 'test@example.com'))
        emp = result.scalar_one_or_none()
        if emp:
            print(f'Employee found: id={emp.id}, email={emp.email}')
            print(f'hashed_password: {emp.hashed_password}')

            # Test with different passwords
            print(f'verify password123: {verify_password("password123", emp.hashed_password)}')
            print(f'verify testpassword123: {verify_password("testpassword123", emp.hashed_password)}')

            result = await authenticate_employee(db, 'test@example.com', 'testpassword123')
            print(f'authenticate_employee testpassword123: {result}')
            result = await authenticate_employee(db, 'test@example.com', 'password123')
            print(f'authenticate_employee password123: {result}')

asyncio.run(test())