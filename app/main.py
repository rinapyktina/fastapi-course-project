import asyncio
from contextlib import asynccontextmanager
from importlib.resources import files
from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles

from app.api.v1.tasks import router
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    config.attributes["configure_logger"] = False
    try:
        # Alembic runs its own asyncio loop in migrations/env.py.
        await asyncio.to_thread(command.upgrade, config, "head")
        yield
    finally:
        await engine.dispose()


app = FastAPI(lifespan=lifespan, title="Task Manager API", docs_url=None)
app.include_router(router, prefix="/api/v1")
app.mount(
    "/static",
    StaticFiles(directory=str(files("swagger_ui").joinpath("static"))),
    name="static",
)


@app.get("/docs", include_in_schema=False)
def docs():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=app.title,
        swagger_js_url="/static/swagger-ui-bundle.js",
        swagger_css_url="/static/swagger-ui.css",
        swagger_favicon_url="/static/favicon-32x32.png",
    )
