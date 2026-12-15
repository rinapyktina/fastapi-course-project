from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    status: Literal["todo", "in_progress", "done", "archived"] = "todo"
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=3000)


class TaskRead(TaskCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
