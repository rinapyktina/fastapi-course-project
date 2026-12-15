from typing import Annotated

from fastapi import Depends, Query

from app.db.session import AsyncSession, get_session
from app.models import User
from app.schemas.task import Paging
from app.services.store import Store
from app.services.tasks import Service

DB = Annotated[AsyncSession, Depends(get_session)]
Params = Annotated[Paging, Query()]


async def service(db: DB):
    store = Store(db)
    user = await store.get(User, 1)
    if user is None:
        user = await store.save(User(name="Demo", email="demo@example.com"))
    return Service(store, user)


API = Annotated[Service, Depends(service)]
