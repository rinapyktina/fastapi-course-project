from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Attachment, Comment, Project, Tag, Task, User
from app.schemas.task import Paging, TaskFilter


class Store:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, model, key: int):
        return await self.db.get(model, key)

    async def save(self, row):
        self.db.add(row)
        await self.db.commit()
        await self.db.refresh(row)
        return row

    async def remove(self, row):
        await self.db.delete(row)
        await self.db.commit()

    async def page(self, model, query, p: Paging):
        total = await self.db.scalar(select(func.count()).select_from(query.subquery()))
        col = getattr(model, p.sort_by)
        order = (col.desc(), model.id.desc()) if p.order == "desc" else (col, model.id)
        rows = await self.db.scalars(
            query.order_by(*order).offset((p.page - 1) * p.size).limit(p.size)
        )
        return {
            "items": rows.all(),
            "total": total,
            "page": p.page,
            "size": p.size,
            "pages": (total + p.size - 1) // p.size,
        }

    async def by_email(self, email: str):
        return await self.db.scalar(select(User).where(User.email == email.lower()))

    def visible(self, user):
        q = select(Project)
        if user.role != "admin":
            q = q.where(
                (Project.owner_id == user.id) | Project.members.any(User.id == user.id)
            )
        return q

    async def projects(self, p: Paging, user):
        return await self.page(Project, self.visible(user), p)

    async def tasks(self, p: TaskFilter, user):
        q = select(Task)
        if user.role != "admin":
            q = q.where(
                Task.project_id.in_(self.visible(user).with_only_columns(Project.id))
            )
        if p.status:
            q = q.where(Task.status == p.status)
        if p.project_id is not None:
            q = q.where(Task.project_id == p.project_id)
        if p.tag:
            q = q.where(Task.tags.any(Tag.name == p.tag))
        return await self.page(Task, q, p)

    async def comments(self, key: int, p: Paging):
        return await self.page(Comment, select(Comment).where(Comment.task_id == key), p)

    async def tags(self, names: list[str]):
        rows = await self.db.scalars(select(Tag).where(Tag.name.in_(names)))
        existing = {t.name: t for t in rows}
        return [existing.get(name) or Tag(name=name) for name in sorted(set(names))]

    async def attachments(self, key: int, p: Paging):
        return await self.page(
            Attachment, select(Attachment).where(Attachment.task_id == key), p
        )

    async def paths(self, row):
        q = select(Attachment.file_path)
        if isinstance(row, Project):
            q = q.join(Task).where(Task.project_id == row.id)
        else:
            q = q.where(Attachment.task_id == row.id)
        return (await self.db.scalars(q)).all()

    async def ping(self):
        return await self.db.scalar(select(1))
