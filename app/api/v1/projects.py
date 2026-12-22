from fastapi import APIRouter

from app.api.deps import API, Params
from app.schemas.task import Page, ProjectCreate, ProjectRead
from app.services.files import delete_parent

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", status_code=201)
async def create_project(data: ProjectCreate, api: API) -> ProjectRead:
    return await api.save_project(data)


@router.get("")
async def projects(p: Params, api: API) -> Page[ProjectRead]:
    return await api.store.projects(p, api.user)


@router.get("/{project_id}")
async def project(project_id: int, api: API) -> ProjectRead:
    return await api.project(project_id)


@router.put("/{project_id}")
async def update_project(project_id: int, data: ProjectCreate, api: API) -> ProjectRead:
    return await api.save_project(data, project_id)


@router.delete("/{project_id}", status_code=204)
async def delete_project(project_id: int, api: API) -> None:
    await delete_parent(api, await api.project(project_id, True))


@router.put("/{project_id}/members/{user_id}", status_code=204)
async def add_member(project_id: int, user_id: int, api: API) -> None:
    await api.add_member(project_id, user_id)
