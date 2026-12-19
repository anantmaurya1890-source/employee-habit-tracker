from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import date, datetime, timedelta
from app.database import get_db
from app.models import Habit, HabitLog, Employee
from app.schemas import HabitCreate, HabitUpdate, HabitResponse, HabitWithStats
from app.auth import get_current_active_employee

router = APIRouter(prefix="/habits", tags=["habits"])


@router.post("/", response_model=HabitResponse, status_code=status.HTTP_201_CREATED)
async def create_habit(
    habit_data: HabitCreate,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    habit = Habit(
        **habit_data.model_dump(),
        employee_id=current_employee.id
    )
    db.add(habit)
    await db.commit()
    await db.refresh(habit)
    return habit


@router.get("/", response_model=List[HabitResponse])
async def get_habits(
    is_active: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    query = select(Habit).where(Habit.employee_id == current_employee.id)
    if is_active is not None:
        query = query.where(Habit.is_active == is_active)
    query = query.order_by(Habit.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/dashboard", response_model=List[HabitWithStats])
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    # Get all active habits with logs
    query = select(Habit).where(
        and_(Habit.employee_id == current_employee.id, Habit.is_active == True)
    ).options(selectinload(Habit.logs))
    result = await db.execute(query)
    habits = result.scalars().all()

    today = date.today()
    dashboard_habits = []

    for habit in habits:
        # Calculate stats
        logs = sorted(habit.logs, key=lambda x: x.log_date, reverse=True)

        # Current streak
        current_streak = 0
        check_date = today
        for log in logs:
            if log.log_date == check_date:
                current_streak += 1
                check_date -= timedelta(days=1)
            elif log.log_date < check_date:
                break

        # Longest streak
        longest_streak = 0
        temp_streak = 0
        prev_date = None
        for log in sorted(logs, key=lambda x: x.log_date):
            if prev_date is None or log.log_date == prev_date + timedelta(days=1):
                temp_streak += 1
            else:
                temp_streak = 1
            longest_streak = max(longest_streak, temp_streak)
            prev_date = log.log_date

        # Completion rate (last 30 days)
        thirty_days_ago = today - timedelta(days=30)
        recent_logs = [l for l in logs if l.log_date >= thirty_days_ago]
        expected_days = 30 if habit.frequency == "daily" else (30 // 7 * habit.target_count)
        completion_rate = (len(recent_logs) / expected_days * 100) if expected_days > 0 else 0

        # Today's completion
        today_log = next((l for l in logs if l.log_date == today), None)
        today_completed = today_log is not None
        today_count = today_log.count if today_log else 0

        dashboard_habits.append(HabitWithStats(
            **habit.__dict__,
            current_streak=current_streak,
            longest_streak=longest_streak,
            completion_rate=round(completion_rate, 1),
            today_completed=today_completed,
            today_count=today_count
        ))

    return dashboard_habits


@router.get("/{habit_id}", response_model=HabitResponse)
async def get_habit(
    habit_id: int,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    result = await db.execute(
        select(Habit).where(
            and_(Habit.id == habit_id, Habit.employee_id == current_employee.id)
        )
    )
    habit = result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    return habit


@router.put("/{habit_id}", response_model=HabitResponse)
async def update_habit(
    habit_id: int,
    habit_data: HabitUpdate,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    result = await db.execute(
        select(Habit).where(
            and_(Habit.id == habit_id, Habit.employee_id == current_employee.id)
        )
    )
    habit = result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")

    update_data = habit_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(habit, field, value)

    await db.commit()
    await db.refresh(habit)
    return habit


@router.delete("/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_habit(
    habit_id: int,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    result = await db.execute(
        select(Habit).where(
            and_(Habit.id == habit_id, Habit.employee_id == current_employee.id)
        )
    )
    habit = result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")

    await db.delete(habit)
    await db.commit()