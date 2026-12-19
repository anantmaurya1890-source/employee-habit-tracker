from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import date, datetime, timedelta
from app.database import get_db
from app.models import Habit, HabitLog, Employee
from app.schemas import HabitLogCreate, HabitLogUpdate, HabitLogResponse, HabitLogToggle
from app.auth import get_current_active_employee

router = APIRouter(prefix="/logs", tags=["logs"])


@router.post("/", response_model=HabitLogResponse, status_code=status.HTTP_201_CREATED)
async def create_log(
    log_data: HabitLogCreate,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    # Verify habit belongs to employee
    habit_result = await db.execute(
        select(Habit).where(
            and_(Habit.id == log_data.habit_id, Habit.employee_id == current_employee.id)
        )
    )
    habit = habit_result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")

    # Check if log already exists for this date
    existing_result = await db.execute(
        select(HabitLog).where(
            and_(
                HabitLog.habit_id == log_data.habit_id,
                HabitLog.log_date == log_data.log_date,
                HabitLog.employee_id == current_employee.id
            )
        )
    )
    existing_log = existing_result.scalar_one_or_none()
    if existing_log:
        raise HTTPException(status_code=400, detail="Log already exists for this date")

    log = HabitLog(
        **log_data.model_dump(),
        employee_id=current_employee.id
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


@router.get("/", response_model=List[HabitLogResponse])
async def get_logs(
    habit_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    query = select(HabitLog).where(HabitLog.employee_id == current_employee.id)

    if habit_id:
        # Verify habit belongs to employee
        habit_result = await db.execute(
            select(Habit).where(
                and_(Habit.id == habit_id, Habit.employee_id == current_employee.id)
            )
        )
        if not habit_result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Habit not found")
        query = query.where(HabitLog.habit_id == habit_id)

    if start_date:
        query = query.where(HabitLog.log_date >= start_date)
    if end_date:
        query = query.where(HabitLog.log_date <= end_date)

    query = query.order_by(HabitLog.log_date.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{log_id}", response_model=HabitLogResponse)
async def get_log(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    result = await db.execute(
        select(HabitLog).where(
            and_(HabitLog.id == log_id, HabitLog.employee_id == current_employee.id)
        )
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    return log


@router.put("/{log_id}", response_model=HabitLogResponse)
async def update_log(
    log_id: int,
    log_data: HabitLogUpdate,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    result = await db.execute(
        select(HabitLog).where(
            and_(HabitLog.id == log_id, HabitLog.employee_id == current_employee.id)
        )
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    update_data = log_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(log, field, value)

    await db.commit()
    await db.refresh(log)
    return log


@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_log(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    result = await db.execute(
        select(HabitLog).where(
            and_(HabitLog.id == log_id, HabitLog.employee_id == current_employee.id)
        )
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    await db.delete(log)
    await db.commit()


@router.post("/toggle", response_model=HabitLogResponse)
async def toggle_habit_log(
    toggle_data: HabitLogToggle,
    db: AsyncSession = Depends(get_db),
    current_employee: Employee = Depends(get_current_active_employee)
):
    """Toggle a habit log for a specific date (create if not exists, delete if exists)"""
    log_date = toggle_data.log_date or date.today()
    habit_id = toggle_data.habit_id

    # Verify habit belongs to employee
    habit_result = await db.execute(
        select(Habit).where(
            and_(Habit.id == habit_id, Habit.employee_id == current_employee.id)
        )
    )
    habit = habit_result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")

    # Check if log exists
    existing_result = await db.execute(
        select(HabitLog).where(
            and_(
                HabitLog.habit_id == habit_id,
                HabitLog.log_date == log_date,
                HabitLog.employee_id == current_employee.id
            )
        )
    )
    existing_log = existing_result.scalar_one_or_none()

    if existing_log:
        # Delete existing log (toggle off)
        await db.delete(existing_log)
        await db.commit()
        # Return a response indicating it was removed
        raise HTTPException(status_code=200, detail="Log removed")
    else:
        # Create new log (toggle on)
        log = HabitLog(
            habit_id=habit_id,
            employee_id=current_employee.id,
            log_date=log_date,
            count=1
        )
        db.add(log)
        await db.commit()
        await db.refresh(log)
        return log