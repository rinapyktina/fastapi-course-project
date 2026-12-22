"""Назначение роли оператором локальной базы."""

import argparse
import asyncio

from app.db.session import engine, sessions
from app.repositories.store import Store


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("email")
    parser.add_argument("role", choices=["admin", "manager", "user"])
    args = parser.parse_args()
    async with sessions() as db:
        store = Store(db)
        user = await store.by_email(args.email)
        if not user:
            parser.error("User not found")
        user.role = args.role
        await store.save(user)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
