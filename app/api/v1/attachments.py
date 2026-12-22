from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.api.deps import API, Params
from app.schemas.task import AttachmentRead, Page
from app.services import files

router = APIRouter(tags=["Attachments"])


@router.post("/tasks/{task_id}/attachments", status_code=201)
async def upload(
    task_id: int, file: UploadFile, background: BackgroundTasks, api: API
) -> AttachmentRead:
    row = await files.upload(api, task_id, file)
    background.add_task(files.audit, row.id, api.user.id)
    return row


@router.get("/tasks/{task_id}/attachments")
async def attachments(task_id: int, p: Params, api: API) -> Page[AttachmentRead]:
    await api.task(task_id)
    return await api.store.attachments(task_id, p)


@router.get("/attachments/{attachment_id}", response_class=FileResponse)
async def download(attachment_id: int, api: API):
    row, path = await files.attachment(api, attachment_id)
    if not path.is_file():
        raise HTTPException(404, "Missing file")
    return FileResponse(
        path,
        filename=row.filename,
        media_type=row.content_type,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.delete("/attachments/{attachment_id}", status_code=204)
async def delete_attachment(attachment_id: int, api: API) -> None:
    row, path = await files.attachment(api, attachment_id, True)
    await api.store.remove(row)
    path.unlink(missing_ok=True)
