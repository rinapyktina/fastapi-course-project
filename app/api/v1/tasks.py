from typing import Annotated

from fastapi import APIRouter, Depends

from app.db.session import AsyncSession, get_session
from app.schemas.task import TaskCreate, TaskRead
from app.services import tasks

DB = Annotated[AsyncSession, Depends(get_session)]
router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("")
async def list_tasks(db: DB) -> list[TaskRead]:
    return await tasks.all_tasks(db)


@router.get("/{task_id}")
async def get_task(db: DB, task_id: int) -> TaskRead:
    return await tasks.get(db, task_id)


@router.post("", status_code=201)
async def create_task(db: DB, task: TaskCreate) -> TaskRead:
    return await tasks.save(db, task)


@router.put("/{task_id}")
async def update_task(db: DB, task_id: int, task: TaskCreate) -> TaskRead:
    return await tasks.save(db, task, task_id)


@router.delete("/{task_id}", status_code=204)
async def delete_task(db: DB, task_id: int) -> None:
    await tasks.remove(db, task_id)
