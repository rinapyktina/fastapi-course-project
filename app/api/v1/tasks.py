from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import API, Params
from app.schemas.task import (
    CommentCreate,
    CommentRead,
    Page,
    TaskCreate,
    TaskFilter,
    TaskRead,
)
from app.services.files import delete_parent

router = APIRouter(tags=["Tasks"])


@router.post("/projects/{project_id}/tasks", status_code=201)
async def create_task(project_id: int, data: TaskCreate, api: API) -> TaskRead:
    return await api.save_task(data, project_id)


@router.get("/tasks")
async def list_tasks(api: API, p: Annotated[TaskFilter, Query()]) -> Page[TaskRead]:
    return await api.store.tasks(p, api.user)


@router.get("/tasks/{task_id}")
async def get_task(task_id: int, api: API) -> TaskRead:
    return await api.task(task_id)


@router.put("/tasks/{task_id}")
async def update_task(task_id: int, data: TaskCreate, api: API) -> TaskRead:
    return await api.save_task(data, key=task_id)


@router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: int, api: API) -> None:
    await delete_parent(api, await api.task(task_id, True))


@router.post("/tasks/{task_id}/comments", status_code=201)
async def add_comment(task_id: int, data: CommentCreate, api: API) -> CommentRead:
    return await api.comment(task_id, data)


@router.get("/tasks/{task_id}/comments")
async def comments(task_id: int, p: Params, api: API) -> Page[CommentRead]:
    await api.task(task_id)
    return await api.store.comments(task_id, p)
