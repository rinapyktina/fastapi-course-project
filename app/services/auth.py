from fastapi import HTTPException
from starlette.concurrency import run_in_threadpool

from app.core.security import decode, hasher, token, verify
from app.models import User
from app.schemas.user import Login, Register, Tokens
from app.services.store import Store


class Auth:
    def __init__(self, store: Store):
        self.store = store

    async def register(self, data: Register):
        if await self.store.by_email(data.email):
            raise HTTPException(409, "Email already registered")
        encoded = await run_in_threadpool(hasher.hash, data.password.get_secret_value())
        return await self.store.save(
            User(
                email=data.email.lower(), name=data.name.strip(), password_hash=encoded
            )
        )

    def issue(self, user: User) -> Tokens:
        return Tokens(
            access_token=token(user.id, "access"),
            refresh_token=token(user.id, "refresh"),
        )

    async def login(self, data: Login) -> Tokens:
        user = await self.store.by_email(data.email)
        if (
            not user
            or not user.password_hash
            or not await run_in_threadpool(
                verify, user.password_hash, data.password.get_secret_value()
            )
        ):
            raise HTTPException(401, "Invalid credentials")
        return self.issue(user)

    async def identify(self, value: str, kind: str) -> User:
        user = await self.store.get(User, decode(value, kind))
        if not user:
            raise HTTPException(401, "Unknown user")
        return user
