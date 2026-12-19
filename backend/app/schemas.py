from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum


class Frequency(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


# Employee schemas
class EmployeeBase(BaseModel):
    email: EmailStr
    full_name: str
    department: Optional[str] = None
    role: Optional[str] = None


class EmployeeCreate(EmployeeBase):
    password: str = Field(..., min_length=8)


class EmployeeUpdate(BaseModel):
    full_name: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class EmployeeResponse(EmployeeBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    employee_id: Optional[int] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Habit schemas
class HabitBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    frequency: Frequency
    target_count: int = Field(default=1, ge=1)
    color: str = Field(default="#3B82F6", pattern=r"^#[0-9A-Fa-f]{6}$")


class HabitCreate(HabitBase):
    pass


class HabitUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    frequency: Optional[Frequency] = None
    target_count: Optional[int] = Field(None, ge=1)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    is_active: Optional[bool] = None


class HabitResponse(HabitBase):
    id: int
    employee_id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Habit Log schemas
class HabitLogBase(BaseModel):
    habit_id: int
    log_date: date
    count: int = Field(default=1, ge=1)
    notes: Optional[str] = None


class HabitLogCreate(HabitLogBase):
    pass


class HabitLogUpdate(BaseModel):
    count: Optional[int] = Field(None, ge=1)
    notes: Optional[str] = None


class HabitLogToggle(BaseModel):
    habit_id: int
    log_date: Optional[date] = None


class HabitLogResponse(HabitLogBase):
    id: int
    employee_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Dashboard / Stats schemas
class HabitWithStats(HabitResponse):
    current_streak: int = 0
    longest_streak: int = 0
    completion_rate: float = 0.0
    today_completed: bool = False
    today_count: int = 0


class EmployeeDashboard(BaseModel):
    employee: EmployeeResponse
    habits: List[HabitWithStats]
    total_habits: int
    active_habits: int
    today_completed: int
    weekly_completion_rate: float