from fastapi import HTTPException

from app.models import Comment, Project, Task, User
from app.repositories.store import Store
from app.schemas.task import CommentCreate, ProjectCreate, TaskCreate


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
        row = await self.require(Project, key)
        if (
            self.user.role != "admin"
            and row.owner_id != self.user.id
            and (edit or self.user not in row.members)
        ):
            raise HTTPException(403, "Project access denied")
        return row

    async def add_member(self, key: int, uid: int):
        project = await self.project(key, True)
        member = await self.require(User, uid)
        if member not in project.members:
            project.members.append(member)
            await self.store.save(project)

    async def task(self, key: int, edit=False):
        row = await self.require(Task, key)
        if self.user.role == "admin":
            return row
        if row.project_id is None:
            raise HTTPException(403, "Legacy task requires admin")
        project = await self.project(row.project_id)
        if (
            edit
            and self.user.role != "manager"
            and self.user.id not in (row.owner_id, project.owner_id)
        ):
            raise HTTPException(403, "Task access denied")
        return row

    async def save_project(self, data: ProjectCreate, key: int | None = None):
        row = (
            Project(owner_id=self.user.id) if key is None else await self.project(key, True)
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

    async def list_tasks(self, params):
        return await self.store.tasks(params, self.user)

    async def list_projects(self, params):
        return await self.store.projects(params, self.user)

    async def list_comments(self, key: int, params):
        await self.task(key)
        return await self.store.comments(key, params)

    async def list_attachments(self, key: int, params):
        await self.task(key)
        return await self.store.attachments(key, params)

    async def update_profile(self, name: str):
        self.user.name = name
        return await self.store.save(self.user)
