from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.config import settings
from app.database import get_db
from app.models import Employee
from app.schemas import TokenData

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    # bcrypt has a 72-byte limit, truncate if necessary
    if len(password.encode('utf-8')) > 72:
        password = password[:72]
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_employee(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> Employee:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        employee_id = payload.get("sub")
        if employee_id is None:
            raise credentials_exception
        try:
            employee_id = int(employee_id)
        except (TypeError, ValueError):
            raise credentials_exception
        token_data = TokenData(employee_id=employee_id)
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(Employee).where(Employee.id == token_data.employee_id))
    employee = result.scalar_one_or_none()
    if employee is None:
        raise credentials_exception
    return employee


async def get_current_active_employee(
    current_employee: Employee = Depends(get_current_employee)
) -> Employee:
    if not current_employee.is_active:
        raise HTTPException(status_code=400, detail="Inactive employee")
    return current_employee


async def authenticate_employee(db: AsyncSession, email: str, password: str) -> Optional[Employee]:
    print(f"DEBUG auth.py authenticate_employee: email={email}, password={password}")
    result = await db.execute(select(Employee).where(Employee.email == email))
    employee = result.scalar_one_or_none()
    print(f"DEBUG auth.py authenticate_employee: employee={employee}")
    if not employee:
        return None
    verified = verify_password(password, employee.hashed_password)
    print(f"DEBUG auth.py authenticate_employee: verify_password={verified}")
    if not verified:
        return None
    return employee