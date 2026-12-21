from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .sql import DEFAULT_DB
from .sql import SQL as sql


class TaskCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    finished: bool = False


class TaskUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    finished: bool | None = None


def create_api(db_path: str = DEFAULT_DB) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        active_db = getattr(app.state, "db_path", db_path)
        app.state.db_path = active_db
        sql.create_db(active_db)
        yield

    app = FastAPI(title="Zim", version="0.3.0", lifespan=lifespan)
    app.state.db_path = db_path
    web_dir = Path(__file__).resolve().parents[1] / "web"

    app.mount("/static", StaticFiles(directory=web_dir), name="static")

    def _db_path(request: Request) -> str:
        return getattr(request.app.state, "db_path", db_path)

    def _db_lock(request: Request):
        return getattr(request.app.state, "db_lock", None)

    def _notify(request: Request) -> None:
        notify = getattr(request.app.state, "notify_display", None)
        if callable(notify):
            notify()

    @app.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(web_dir / "index.html")

    @app.get("/api/tasks/list")
    def get_tasks(request: Request, finished: bool | None = None):
        path = _db_path(request)
        lock = _db_lock(request)
        if lock:
            with lock:
                return sql.read_db(path, finished=finished)
        return sql.read_db(path, finished=finished)

    @app.get("/api/tasks/status")
    def get_status(request: Request):
        path = _db_path(request)
        lock = _db_lock(request)
        if lock:
            with lock:
                tasks = sql.read_db(path)
        else:
            tasks = sql.read_db(path)
        active = sum(1 for t in tasks if not t.get("finished"))
        return {"status": "ok", "total": len(tasks), "active": active}

    @app.post("/api/tasks/new", status_code=201)
    def new_tasks(task: TaskCreate, request: Request):
        path = _db_path(request)
        lock = _db_lock(request)
        if lock:
            with lock:
                created = sql.insert(
                    task.name.strip(), task.description.strip(), task.finished, path
                )
        else:
            created = sql.insert(
                task.name.strip(), task.description.strip(), task.finished, path
            )
        _notify(request)
        return created

    @app.get("/api/tasks/{task_id:int}")
    def get_task_by_id(task_id: int, request: Request):
        path = _db_path(request)
        lock = _db_lock(request)
        if lock:
            with lock:
                task = sql.get_by_id(task_id, path)
        else:
            task = sql.get_by_id(task_id, path)
        if task is None:
            raise HTTPException(status_code=404, detail="task not found")
        return task

    @app.patch("/api/tasks/update/{task_id:int}")
    def update_task(task_id: int, payload: TaskUpdate, request: Request):
        path = _db_path(request)
        lock = _db_lock(request)
        clean_name = payload.name.strip() if payload.name is not None else None
        clean_desc = (
            payload.description.strip() if payload.description is not None else None
        )
        if lock:
            with lock:
                task = sql.update(
                    task_id=task_id,
                    name=clean_name,
                    description=clean_desc,
                    finished=payload.finished,
                    db=path,
                )
        else:
            task = sql.update(
                task_id=task_id,
                name=clean_name,
                description=clean_desc,
                finished=payload.finished,
                db=path,
            )
        if task is None:
            raise HTTPException(status_code=404, detail="task not found")
        _notify(request)
        return task

    @app.delete("/api/tasks/{task_id:int}", status_code=204)
    def remove_task(task_id: int, request: Request):
        path = _db_path(request)
        lock = _db_lock(request)
        if lock:
            with lock:
                deleted = sql.delete(task_id, path)
        else:
            deleted = sql.delete(task_id, path)
        if not deleted:
            raise HTTPException(status_code=404, detail="task not found")
        _notify(request)

    return app
