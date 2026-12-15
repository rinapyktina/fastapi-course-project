from itertools import count

from fastapi import HTTPException

from app.schemas.task import TaskCreate, TaskRead

tasks: dict[int, TaskRead] = {}
ids = count(1)


def get(task_id: int) -> TaskRead:
    if task_id not in tasks:
        raise HTTPException(404, "Task not found")
    return tasks[task_id]


def save(task: TaskCreate, task_id: int | None = None) -> TaskRead:
    if task_id is None:
        task_id = next(ids)
    else:
        get(task_id)
    tasks[task_id] = TaskRead(id=task_id, **task.model_dump())
    return tasks[task_id]


def remove(task_id: int) -> None:
    get(task_id)
    del tasks[task_id]
