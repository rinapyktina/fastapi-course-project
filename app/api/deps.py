from typing import Annotated

from fastapi import Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db.session import AsyncSession, get_session
from app.models import User
from app.schemas.task import Paging
from app.services.auth import Auth
from app.services.store import Store
from app.services.tasks import Service

DB = Annotated[AsyncSession, Depends(get_session)]
Params = Annotated[Paging, Query()]


def auth(db: DB):
    return Auth(Store(db))


AuthAPI = Annotated[Auth, Depends(auth)]
bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    auth: AuthAPI,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> User:
    if credentials is None:
        raise HTTPException(
            401, "Login required", headers={"WWW-Authenticate": "Bearer"}
        )
    return await auth.identify(credentials.credentials, "access")


def service(db: DB, user: Annotated[User, Depends(get_current_user)]):
    return Service(Store(db), user)


API = Annotated[Service, Depends(service)]
