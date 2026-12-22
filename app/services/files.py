import logging
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.models import Attachment
from app.services.tasks import Service

LIMIT = 5 * 1024 * 1024
TYPES = {
    ".txt": ("text/plain", b""),
    ".pdf": ("application/pdf", b"%PDF-"),
    ".png": ("image/png", b"\x89PNG\r\n\x1a\n"),
    ".jpg": ("image/jpeg", b"\xff\xd8\xff"),
}
logger = logging.getLogger("uvicorn.error")


def audit(key: int, uid: int):
    logger.info("Attachment %d uploaded by user %d", key, uid)


async def validate(file: UploadFile):
    name = file.filename or ""
    if (
        not name
        or len(name) > 150
        or any(c in name for c in "/\\:")
        or not name.isprintable()
    ):
        raise HTTPException(422, "Invalid filename")
    ext = Path(name).suffix.lower()
    if ext not in TYPES or file.content_type != TYPES[ext][0]:
        raise HTTPException(415, "Expected TXT, PDF, PNG or JPG")
    data = await file.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise HTTPException(413, "Maximum size is 5 MiB")
    if not data or not data.startswith(TYPES[ext][1]):
        raise HTTPException(415, "Invalid file content")
    if ext == ".txt":
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise HTTPException(415, "Expected UTF-8") from exc
    return data


async def upload(api: Service, key: int, file: UploadFile):
    await api.task(key)
    data = await validate(file)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    path = settings.upload_dir / uuid4().hex
    try:
        await run_in_threadpool(path.write_bytes, data)
        return await api.store.save(
            Attachment(
                filename=file.filename,
                file_path=path.name,
                size=len(data),
                content_type=file.content_type,
                user_id=api.user.id,
                task_id=key,
            )
        )
    except Exception:
        path.unlink(missing_ok=True)
        raise


async def attachment(api: Service, key: int, edit=False):
    row = await api.require(Attachment, key)
    await api.task(row.task_id, edit and row.user_id != api.user.id)
    return row, settings.upload_dir / row.file_path


async def delete_parent(api: Service, row):
    paths = await api.store.paths(row)
    await api.store.remove(row)
    for name in paths:
        (settings.upload_dir / name).unlink(missing_ok=True)


async def remove_attachment(api: Service, key: int):
    row, path = await attachment(api, key, True)
    await api.store.remove(row)
    path.unlink(missing_ok=True)
