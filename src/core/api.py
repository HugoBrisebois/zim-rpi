from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .sql import SQL as sql


class TaskCreate(BaseModel):
    name: str
    description: str
    finished: bool = False


class TaskUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    finished: bool | None = None


def create_api() -> FastAPI:
    app = FastAPI(title="Zim", version="0.2.0")
    web_dir = Path(__file__).resolve().parents[1] / "web"

    # serve files such as app.js and style.css under /static/
    app.mount("/static", StaticFiles(directory=web_dir), name="static")

    def _db_path(request: Request) -> None:
        return getattr(request.app.state, "db_path", "tasks.db")

    def _notify(request: Request) -> None:
        notify = getattr(request.app.state, "notify_display", None)
        if callable(notify):
            notify()

    # serve the page when the browser requests
    @app.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(web_dir / "index.html")

    @app.get("/api/tasks/list")
    def get_tasks(request: Request):
        lock = getattr(request.app.state, "db_lock", None)
        db_path = _db_path(request)
        if lock:
            with lock:
                return sql.read_db(db_path)
        return sql.read_db(db_path)

    @app.post("/api/tasks/new", status_code=201)
    def new_tasks(task: TaskCreate, request: Request):
       lock = getattr(request.app.state, "db_lock", None)
       db_path = _db_path(request)
       if lock:
           with lock:
               sql.insert(task.name, task.description, task.finished, db_path)
       else:
           sql.insert(task.name, task.description, task.finished, db_path)

        _notify(request)
        return {"status": "created", **task.model_dump()}

    @app.get("/api/tasks/status")
    def get_status():
        pass


    @app.patch("/api/tasks/update/{task_id:int}")
    def update_task(task_id: int, payload: TaskUpdate, db: str = "tasks.db"):
        task = sql.update(
            task_id=task_id,
            name=payload.name,
            description=payload.description,
            finished=payload.finished,
            db=db,
        )
        if task is None:
            raise HTTPException(status_code=404, detail="task not found")
        return task

    @app.get("/api/task/{task_id:int}")
    def get_task_by_id(task_id: int, db: str = "tasks.db"):
        task = sql.get_by_id(task_id, db)
        if task is None:
            raise HTTPException(status_code=404, detail="task not found")
        return task

    @app.delete("/api/tasks/{task_id:int}", status_code=204)
    def remove_task(task_id: int, db: str = "tasks.db"):
        deleted = sql.delete(task_id, db)
        if not deleted:
            raise HTTPException(status_code=404, detail="task not found")

    return app
