import asyncio
from app.database import async_session_maker
from app.models import Employee
from app.auth import authenticate_employee, verify_password, get_password_hash
from sqlalchemy import select

async def test():
    async with async_session_maker() as db:
        # Check the user exists
        result = await db.execute(select(Employee).where(Employee.email == 'test@example.com'))
        emp = result.scalar_one_or_none()
        if emp:
            print(f'Employee found: id={emp.id}, email={emp.email}')
            print(f'hashed_password: {emp.hashed_password}')

            # Test verify directly
            print(f'Direct verify: {verify_password("password123", emp.hashed_password)}')

            # Test authenticate_employee
            result = await authenticate_employee(db, 'test@example.com', 'password123')
            print(f'authenticate_employee result: {result}')
            if result:
                print(f'  -> id: {result.id}, email: {result.email}')
            else:
                print('  -> None (auth failed)')
        else:
            print('Employee NOT found')

asyncio.run(test())