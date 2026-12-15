from fastapi import APIRouter

from app.schemas.task import TaskCreate, TaskRead
from app.services import tasks

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("")
async def list_tasks() -> list[TaskRead]:
    return list(tasks.tasks.values())


@router.get("/{task_id}")
async def get_task(task_id: int) -> TaskRead:
    return tasks.get(task_id)


@router.post("", status_code=201)
async def create_task(task: TaskCreate) -> TaskRead:
    return tasks.save(task)


@router.put("/{task_id}")
async def update_task(task_id: int, task: TaskCreate) -> TaskRead:
    return tasks.save(task, task_id)


@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: int) -> None:
    tasks.remove(task_id)
