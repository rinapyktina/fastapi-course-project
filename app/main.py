from contextlib import asynccontextmanager
from importlib.resources import files

from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles

from app.api.deps import DB
from app.api.v1 import attachments, auth, projects
from app.api.v1.tasks import router
from app.core.errors import configure
from app.db.session import engine
from app.repositories.store import Store


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan, title="Task Manager API", docs_url=None)
configure(app)
app.include_router(router, prefix="/api/v1")
app.include_router(attachments.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(projects.router, prefix="/api/v1")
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


@app.get("/health", tags=["System"])
async def health(db: DB):
    return {"ok": await Store(db).ping() == 1}
