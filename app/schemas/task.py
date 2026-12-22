from datetime import datetime
from typing import Annotated, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator

Status = Literal["todo", "in_progress", "done", "archived"]
Title = Annotated[str, Field(min_length=1, max_length=150)]
TagName = Annotated[str, Field(min_length=1, max_length=40)]


class Schema(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, from_attributes=True
    )


class ProjectCreate(Schema):
    name: Title


class ProjectRead(ProjectCreate):
    id: int
    owner_id: int
    created_at: datetime


class TaskCreate(Schema):
    title: Title
    description: str | None = Field(default=None, max_length=3000)
    status: Status = "todo"
    tags: list[TagName] = Field(default_factory=list, max_length=20)


class TaskRead(TaskCreate):
    id: int
    owner_id: int | None
    project_id: int | None
    created_at: datetime

    @field_validator("tags", mode="before")
    @classmethod
    def names(cls, values):
        return [getattr(t, "name", t) for t in values]


class CommentCreate(Schema):
    text: str = Field(min_length=1, max_length=2000)


class CommentRead(CommentCreate):
    id: int
    task_id: int
    user_id: int
    created_at: datetime


class Paging(Schema):
    page: int = Field(default=1, ge=1, le=1000000)
    size: int = Field(default=10, ge=1, le=100)
    sort_by: Literal["created_at", "id"] = "created_at"
    order: Literal["asc", "desc"] = "desc"


class TaskFilter(Paging):
    status: Status | None = None
    project_id: int | None = None
    tag: TagName | None = None


T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int


class AttachmentRead(Schema):
    id: int
    filename: str
    content_type: str
    size: int
    task_id: int
    user_id: int
    created_at: datetime
