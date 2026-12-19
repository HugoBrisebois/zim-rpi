from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sql import SQL as sql


# TODO add an API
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
        tasks = sql.read_db("tasks.db")
        return tasks

    @app.get("/api/tasks/status")
    def get_status():
        pass

    @app.post("/ai/tasks/new")
    def new_tasks(name: str, description: str, finished: bool, db: str = "tasks.db"):
        sql.insert(name, description, finished, db)

    @app.patch(f"/api/tasks/update/{id}")
    def update_task():
        pass

    @app.delete(f"/tasks/remove/{id}")
    def remove_task(id):
        pass

    @app.get(f"/api/task/{id}")
    def get_task_id(id):
        pass

    return app
