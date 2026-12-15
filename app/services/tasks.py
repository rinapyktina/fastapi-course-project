from fastapi import HTTPException

from app.models import Comment, Project, Task, User
from app.schemas.task import CommentCreate, ProjectCreate, TaskCreate
from app.services.store import Store


class Service:
    def __init__(self, store: Store, user: User):
        self.store = store
        self.user = user

    async def require(self, model, key: int):
        row = await self.store.get(model, key)
        if row is None:
            raise HTTPException(404, f"{model.__name__} not found")
        return row

    async def project(self, key: int, edit=False):
        return await self.require(Project, key)

    async def task(self, key: int, edit=False):
        return await self.require(Task, key)

    async def save_project(self, data: ProjectCreate, key: int | None = None):
        row = (
            Project(owner_id=self.user.id)
            if key is None
            else await self.project(key, True)
        )
        row.name = data.name
        return await self.store.save(row)

    async def save_task(
        self, data: TaskCreate, project_id: int | None = None, key: int | None = None
    ):
        if key is None:
            await self.project(project_id)
            row = Task(project_id=project_id, owner_id=self.user.id)
        else:
            row = await self.task(key, True)
        row.tags = await self.store.tags(data.tags)
        for field, value in data.model_dump(exclude={"tags"}).items():
            setattr(row, field, value)
        return await self.store.save(row)

    async def comment(self, key: int, data: CommentCreate):
        await self.task(key)
        return await self.store.save(
            Comment(user_id=self.user.id, task_id=key, text=data.text)
        )
