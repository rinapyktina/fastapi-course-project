from fastapi import APIRouter

from app.api.deps import API, AuthAPI
from app.schemas.user import Login, Profile, Refresh, Register, Tokens, UserRead

router = APIRouter(tags=["Account"])


@router.post("/auth/register", status_code=201)
async def register(data: Register, auth: AuthAPI) -> UserRead:
    return await auth.register(data)


@router.post("/auth/login")
async def login(data: Login, auth: AuthAPI) -> Tokens:
    return await auth.login(data)


@router.post("/auth/refresh")
async def refresh(data: Refresh, auth: AuthAPI) -> Tokens:
    return auth.issue(await auth.identify(data.refresh_token, "refresh"))


@router.get("/users/me")
async def me(api: API) -> UserRead:
    return api.user


@router.put("/users/me")
async def profile(data: Profile, api: API) -> UserRead:
    api.user.name = data.name
    return await api.store.save(api.user)
