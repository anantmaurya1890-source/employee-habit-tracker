from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import timedelta
from app.database import get_db
from app.models import Employee
from app.schemas import EmployeeCreate, EmployeeResponse, LoginRequest, Token
from app.auth import (
    authenticate_employee,
    create_access_token,
    get_password_hash,
    get_current_active_employee,
    settings
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def register(employee_data: EmployeeCreate, db: AsyncSession = Depends(get_db)):
    # Check if email already exists
    result = await db.execute(select(Employee).where(Employee.email == employee_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = get_password_hash(employee_data.password)
    employee = Employee(
        email=employee_data.email,
        full_name=employee_data.full_name,
        department=employee_data.department,
        role=employee_data.role,
        hashed_password=hashed_password,
    )
    db.add(employee)
    await db.commit()
    await db.refresh(employee)
    return employee


@router.post("/login", response_model=Token)
async def login(login_data: LoginRequest, db: AsyncSession = Depends(get_db)):
    print(f"DEBUG login: login_data type={type(login_data)}, login_data={login_data}")
    print(f"DEBUG login: email={login_data.email}, password={login_data.password}")
    employee = await authenticate_employee(db, login_data.email, login_data.password)
    print(f"DEBUG login: authenticate_employee result={employee}")
    if not employee:
        print(f"DEBUG login: FAILED - raising 401")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    print(f"DEBUG login: SUCCESS - creating token for employee {employee.id}")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(employee.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=EmployeeResponse)
async def get_me(current_employee: Employee = Depends(get_current_active_employee)):
    return current_employee