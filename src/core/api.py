

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StatisFiles
from pydantic import BaseModel, Field


# TODO add an API