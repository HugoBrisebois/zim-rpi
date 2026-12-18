from pathlib import Path

import fastapi
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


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

    return app
