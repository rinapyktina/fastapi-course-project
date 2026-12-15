from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task
from app.schemas.task import TaskCreate


async def all_tasks(db: AsyncSession):
    return (await db.scalars(select(Task).order_by(Task.id))).all()


async def get(db: AsyncSession, task_id: int) -> Task:
    row = await db.get(Task, task_id)
    if row is None:
        raise HTTPException(404, "Task not found")
    return row


async def save(db: AsyncSession, task: TaskCreate, task_id: int | None = None) -> Task:
    row = Task() if task_id is None else await get(db, task_id)
    for key, value in task.model_dump().items():
        setattr(row, key, value)
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return row


async def remove(db: AsyncSession, task_id: int) -> None:
    await db.delete(await get(db, task_id))
    await db.commit()
