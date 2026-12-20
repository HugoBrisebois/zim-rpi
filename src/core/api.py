from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .sql import SQL as sql


class TaskCreate(BaseModel):
    name: str
    description: str
    finished: bool = False


def create_api() -> FastAPI:
    app = FastAPI(title="Zim", version="0.2.0")
    web_dir = Path(__file__).resolve().parents[1] / "web"

    # serve files such as app.js and style.css under /static/
    app.mount("/static", StaticFiles(directory=web_dir), name="static")

    # serve the page when the browser requests
    @app.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(web_dir / "index.html")

    @app.get("/api/tasks/list")
    def get_tasks():
        tasks = sql.read_db()
        return tasks

    @app.get("/api/tasks/status")
    def get_status():
        pass

    @app.post("/api/tasks/new", status_code=201)
    def new_tasks(task: TaskCreate, db: str = "tasks.db"):
        sql.insert(task.name, task.description, task.finished, db)
        return {"status": "created", **task.model_dump()}

    @app.patch("/api/tasks/update/{task_id:int}")
    def update_task(id):
        pass

    @app.delete("/api/tasks/remove/{task_id: int}")
    def remove_task(id):
        pass

    @app.get("/api/task/{task_id: int}")
    def get_task_id(id):
        pass

    return app
