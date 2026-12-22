"""Создать отсутствующие секреты один раз, не изменяя заданные значения."""

from pathlib import Path
from secrets import token_urlsafe

path = Path(".env")
lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
keys = {line.partition("=")[0].strip() for line in lines}
with path.open("a", encoding="utf-8") as file:
    for key in ("APP_SECRET_KEY", "POSTGRES_PASSWORD"):
        if key not in keys:
            file.write(f"\n{key}={token_urlsafe(48)}\n")
